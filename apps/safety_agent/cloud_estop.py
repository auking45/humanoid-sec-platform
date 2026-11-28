#!/usr/bin/env python3
"""
apps/safety_agent/cloud_estop.py — Fleet Command Emergency Stop Dispatcher

Generates and signs cryptographic Emergency Stop (E-Stop) tokens with
anti-replay nonces for physical Safe Torque-Off execution on humanoid robots.
"""

import argparse
import hashlib
import hmac
import json
import os
import sys
import uuid
from typing import Any, Dict

REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "../.."))
sys.path.insert(0, REPO_ROOT)

from apps.safety_agent.safety_killswitch import SafetyKillSwitchTA


class CloudEStopDispatcher:
    """Dispatches cryptographically authenticated emergency stop frames."""

    def __init__(self, authority_secret: bytes):
        self.authority_secret = authority_secret

    def create_estop_bundle(self, command: str = "EMERGENCY_STOP_ALL_JOINTS") -> Dict[str, Any]:
        """Generates signed E-Stop bundle with fresh nonce."""
        nonce = str(uuid.uuid4())
        sig = hmac.new(
            self.authority_secret,
            f"{command}:{nonce}".encode("utf-8"),
            hashlib.sha256
        ).hexdigest()

        return {
            "command": command,
            "nonce": nonce,
            "signature": sig,
            "algorithm": "HMAC-SHA256-EMERGENCY",
            "issuer": "HumanoidFleetSafetyCenter"
        }


def main():
    parser = argparse.ArgumentParser(description="Humanoid Cloud E-Stop Dispatcher")
    parser.add_argument("--test-trip", action="store_true", help="Simulate E-Stop trip on local TA")
    args = parser.parse_args()

    shared_secret = b"FleetEmergencyAuthorityKey2026!!"
    dispatcher = CloudEStopDispatcher(shared_secret)
    bundle = dispatcher.create_estop_bundle()

    print("[*] Generated Cryptographic E-Stop Bundle:")
    print(json.dumps(bundle, indent=2))

    if args.test_trip:
        ta = SafetyKillSwitchTA(ca_secret=shared_secret)
        print(f"[*] Initial Actuator Power State: {'POWERED_ON' if ta.is_motor_powered() else 'STO'}")
        ok, msg = ta.execute_cloud_estop(bundle)
        print(f"[*] Dispatch Result: {ok} -> {msg}")
        print(f"[*] Final Actuator Power State: {'POWERED_ON' if ta.is_motor_powered() else 'SAFE_TORQUE_OFF'}")


if __name__ == "__main__":
    main()
