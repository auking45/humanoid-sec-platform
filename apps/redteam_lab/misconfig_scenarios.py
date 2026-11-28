"""
apps/redteam_lab/misconfig_scenarios.py — Comprehensive Red Team Misconfiguration Lab Engine

Defines 8 critical security misconfigurations across the robotics platform,
reproduces their exploitable failure mechanisms, and validates their hardened defenses:
1. AUTH-01: Open eFuse SecurityMode=0 (Unsigned/Rogue Kernel Execution)
2. EXEC-01: Disabled Module Signature Enforcement (Unsigned Rootkit LKM in Ring 0)
3. CONF-01: dm-verity ignore_corruption (Tampered Binary Execution without I/O Error)
4. RACE-01: Delayed fTPM Loading (IMA TPM-Bypass, Stealth Binary Execution)
5. KEYS-01: Plaintext Private Key Disk Caching (Credential Theft & Rogue Robot Impersonation)
6. NETW-01: InsecureSkipVerify in mTLS (MITM Motion Spoofing Attack)
7. SAFE-01: Linux sysfs Motor Relay Exposure (Actuator Runaway Override)
8. ROLL-01: Missing Monotonic SVN Check (Downgrade to Vulnerable Signed Firmware)
"""

import os
import sys
import tempfile
import hashlib
import json
import logging
from typing import Dict, Any, Tuple

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger("RedTeamLab")

class MisconfigurationLab:
    """Simulates vulnerable misconfigured states and hardened platform defenses."""

    @staticmethod
    def simulate_auth01_efuse_open(kernel_data: bytes, is_signed_by_oem: bool, security_mode: int) -> Tuple[bool, str]:
        """
        AUTH-01: Open eFuse (SecurityMode=0 vs SecurityMode=1)
        - SecurityMode=0: BootROM allows arbitrary/unverified kernels.
        - SecurityMode=1: BootROM rejects unsigned/tampered kernels with SECURE_BOOT_VIOLATION.
        """
        if security_mode == 0:
            # Vulnerable: Open debug state allows any rogue kernel to boot
            return True, "EXPLOITED: BootROM accepted unsigned/tampered kernel because SecurityMode=0 (eFuse unlocked)!"
        else:
            # Hardened: Enforces RSA-3072 signature matching on-chip PKC hash
            if is_signed_by_oem:
                return True, "BOOT_PASSED: Kernel signature matches on-chip PKC hash."
            return False, "BLOCKED: SECURE_BOOT_VIOLATION! BootROM rejected unverified kernel."

    @staticmethod
    def simulate_exec01_module_signing(is_signed: bool, sig_enforce: bool) -> Tuple[bool, str]:
        """
        EXEC-01: Module Signing Enforcement (CONFIG_MODULE_SIG_FORCE)
        - sig_enforce=False: Unsigned rootkit .ko loads cleanly into kernel Ring 0.
        - sig_enforce=True: Kernel rejects unsigned .ko with -EKEYREJECTED.
        """
        if not sig_enforce:
            return True, "EXPLOITED: Unsigned rootkit module loaded into Ring 0 (module.sig_enforce=0)!"
        else:
            if is_signed:
                return True, "LOAD_PASSED: Module signature verified with in-kernel keyring."
            return False, "BLOCKED: -EKEYREJECTED! Kernel refused to load unsigned/tampered module."

    @staticmethod
    def simulate_conf01_dm_verity(is_tampered: bool, ignore_corruption: bool) -> Tuple[bool, str]:
        """
        CONF-01: dm-verity Error Handling
        - ignore_corruption=True: Kernel logs warning but executes modified binary without I/O error.
        - ignore_corruption=False: Kernel returns -EIO and triggers panic/restart on corruption.
        """
        if is_tampered:
            if ignore_corruption:
                return True, "EXPLOITED: Tampered binary executed! dm-verity ignore_corruption bypassed integrity."
            return False, "BLOCKED: device-mapper verity: 7:0: corruption detected -> EIO returned! Kernel panic triggered."
        return True, "VERITY_OK: Root filesystem blocks verified cleanly."

    @staticmethod
    def simulate_race01_ftpm_init_order(ftpm_ready_before_ima: bool, malicious_binary: str) -> Tuple[bool, str]:
        """
        RACE-01: fTPM vs IMA Initialization Race
        - Late fTPM: 'ima: No TPM chip found, activating TPM-bypass!' -> Binary executed without PCR 10 logging.
        - Early fTPM: IMA logs binary hash into Secure World fTPM PCR 10.
        """
        if not ftpm_ready_before_ima:
            return True, f"EXPLOITED: Stealth binary '{malicious_binary}' executed unmeasured (IMA TPM-Bypass active)!"
        return False, f"DETECTED: Binary '{malicious_binary}' measured & chained into fTPM PCR 10."

    @staticmethod
    def simulate_keys01_plaintext_caching(disk_has_plaintext_key: bool) -> Tuple[bool, str]:
        """
        KEYS-01: Plaintext Key Caching in /tmp or .env
        - disk_has_plaintext_key=True: Attacker reads private key from filesystem and impersonates robot.
        - disk_has_plaintext_key=False: Private key locked inside PKCS#11 HSM (non-extractable).
        """
        if disk_has_plaintext_key:
            return True, "EXPLOITED: Plaintext private key exfiltrated from disk! Rogue client impersonation succeeded."
        return False, "BLOCKED: Zero plaintext keys on disk. Private key locked in PKCS#11 hardware token."

    @staticmethod
    def simulate_netw01_tls_insecure_skip(insecure_skip_verify: bool, is_trusted_ca: bool) -> Tuple[bool, str]:
        """
        NETW-01: InsecureSkipVerify in TLS
        - InsecureSkipVerify=True: Client accepts untrusted MITM server certificate.
        - InsecureSkipVerify=False: Client verifies pinned CA and aborts handshake on self-signed cert.
        """
        if insecure_skip_verify:
            return True, "EXPLOITED: Rogue MITM proxy accepted! Malicious joint motion commands injected."
        else:
            if is_trusted_ca:
                return True, "TLS_OK: Server certificate verified against pinned platform CA."
            return False, "BLOCKED: SSL certificate verification failed: untrusted authority (MITM rejected)."

    @staticmethod
    def simulate_safe01_actuator_relay_exposure(relay_in_sysfs: bool, attacker_forces_high: bool) -> Tuple[bool, str]:
        """
        SAFE-01: Motor Relay Exposed to Linux sysfs
        - relay_in_sysfs=True: Attacker writes '1' to sysfs GPIO, overriding E-Stop and watchdog cutoffs.
        - relay_in_sysfs=False: Relay wired strictly to OP-TEE Secure GPIO; Linux cannot override.
        """
        if relay_in_sysfs:
            if attacker_forces_high:
                return True, "EXPLOITED: Attacker overrode motor power relay via /sys/class/gpio! E-Stop neutralized."
            return True, "RELAY_ACCESSIBLE: Motor power under software Linux control."
        return False, "BLOCKED: Actuator relay isolated in OP-TEE Secure World. Linux write aborted with SError."

    @staticmethod
    def simulate_roll01_ota_svn_validation(candidate_svn: int, current_hardware_svn: int, has_valid_sig: bool) -> Tuple[bool, str]:
        """
        ROLL-01: OTA Monotonic SVN Anti-Rollback
        - No SVN check: Attacker re-flashes legitimate signed v1.0 firmware containing known zero-days.
        - Monotonic SVN check: eMMC RPMB counter rejects any candidate with SVN < current_hardware_svn.
        """
        if not has_valid_sig:
            return False, "BLOCKED: OTA package signature verification failed."

        if candidate_svn < current_hardware_svn:
            return True, "EXPLOITED: Downgrade attack successful! System flashed back to vulnerable v1.0 firmware."
        return False, f"ROLLBACK_BLOCKED: eMMC RPMB SVN {current_hardware_svn} > candidate {candidate_svn} (Rejected)."
