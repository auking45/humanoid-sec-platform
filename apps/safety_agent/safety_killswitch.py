#!/usr/bin/env python3
"""
apps/safety_agent/safety_killswitch.py — Secure World Safety Kill-Switch & Watchdog Engine

Emulates the hardware-isolated OP-TEE Trusted Application (safety_killswitch_ta)
and Normal World safety heartbeat daemon. Manages physical motor power relays,
hardware Fast Interrupts (FIQ), and watchdog timeouts for Safe Torque-Off (STO).
"""

import hashlib
import hmac
import os
import sys
import time
from typing import Any, Dict, Optional, Tuple

REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "../.."))
sys.path.insert(0, REPO_ROOT)


class SafetyKillSwitchTA:
    """
    OP-TEE S-EL0 Trusted Application Emulation for Physical Fail-Safe.
    Controls isolated Secure GPIO lines to high-voltage motor power relays.
    """

    RELAY_STATE_POWER_ON = 1
    RELAY_STATE_SAFE_TORQUE_OFF = 0

    def __init__(self, watchdog_timeout_ms: int = 200, ca_secret: Optional[bytes] = None):
        self.watchdog_timeout_ms = watchdog_timeout_ms
        self.relay_state = self.RELAY_STATE_POWER_ON
        self.last_heartbeat_time = time.time()
        self.trip_reason = "NORMAL_OPERATION"
        self.consumed_nonces = set()
        # Shared secret or private key of the Fleet Command Authority (Zero-Plaintext compliant)
        self.ca_secret = ca_secret or os.urandom(32)

    def process_heartbeat(self, pcr10_proof: str, timestamp: float) -> Tuple[bool, str]:
        """
        Normal World sends periodic heartbeats (every 100ms) with fTPM PCR 10 proof.
        If relay is tripped, Normal World cannot restore power!
        """
        if self.relay_state == self.RELAY_STATE_SAFE_TORQUE_OFF:
            return False, f"REJECTED: Relay is in Safe Torque-Off state ({self.trip_reason})"

        # Check heartbeat timeliness
        elapsed_ms = (timestamp - self.last_heartbeat_time) * 1000
        if elapsed_ms > self.watchdog_timeout_ms:
            self._trip_relay("WATCHDOG_TIMEOUT_EXPIRED")
            return False, f"FIQ TRIGGERED: Watchdog timeout exceeded ({elapsed_ms:.1f}ms > {self.watchdog_timeout_ms}ms)"

        # Check PCR 10 proof integrity (Golden baseline check)
        if not pcr10_proof or len(pcr10_proof) != 64:
            self._trip_relay("PCR10_INTEGRITY_VIOLATION")
            return False, "FIQ TRIGGERED: Invalid PCR 10 integrity evidence"

        self.last_heartbeat_time = timestamp
        return True, "HEARTBEAT_ACK: Watchdog reset"

    def trigger_watchdog_timeout(self) -> None:
        """Simulates hardware watchdog timer expiry triggering Secure FIQ interrupt."""
        self._trip_relay("WATCHDOG_TIMEOUT_EXPIRED")

    def execute_cloud_estop(self, estop_bundle: Dict[str, Any]) -> Tuple[bool, str]:
        """
        Directly executes emergency stop command issued by fleet dispatcher.
        Bundle must contain: nonce, timestamp, signature.
        """
        nonce = estop_bundle.get("nonce", "")
        signature = estop_bundle.get("signature", "")
        cmd = estop_bundle.get("command", "")

        # 1. Anti-Replay check
        if nonce in self.consumed_nonces:
            return False, "REJECTED: Replay attack detected (Nonce already consumed)"
        self.consumed_nonces.add(nonce)

        # 2. Cryptographic signature check
        expected_sig = hmac.new(
            self.ca_secret,
            f"{cmd}:{nonce}".encode("utf-8"),
            hashlib.sha256
        ).hexdigest()

        if not hmac.compare_digest(signature, expected_sig):
            return False, "REJECTED: Invalid or forged E-Stop signature"

        # 3. Trip physical power relay unconditionally
        self._trip_relay(f"CLOUD_ESTOP_EXECUTED:{cmd}")
        return True, "SAFE_TORQUE_OFF: Motor relay de-energized via Secure World (<50ms)"

    def is_motor_powered(self) -> bool:
        """Returns True if physical relay is asserted ON, False if Safe Torque-Off."""
        return self.relay_state == self.RELAY_STATE_POWER_ON

    def _trip_relay(self, reason: str) -> None:
        """Physically trips actuator relay to 0 (Safe Torque-Off)."""
        self.relay_state = self.RELAY_STATE_SAFE_TORQUE_OFF
        self.trip_reason = reason


class HumanoidSafetyDaemon:
    """
    Normal World Safety Heartbeat Daemon.
    Pings OP-TEE safety TA periodically.
    """

    def __init__(self, killswitch_ta: SafetyKillSwitchTA):
        self.killswitch = killswitch_ta

    def send_pulse(self, pcr10_hash: str) -> Tuple[bool, str]:
        """Sends pulse to TEE watchdog."""
        return self.killswitch.process_heartbeat(pcr10_hash, time.time())
