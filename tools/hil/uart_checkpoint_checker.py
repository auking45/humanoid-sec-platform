#!/usr/bin/env python3
"""
tools/hil/uart_checkpoint_checker.py — Serial UART Checkpoint Assertion for Jetson HIL Testbed

Listens to physical or virtual serial UART streams (115200 bps) and verifies
all 5 critical security boot checkpoints:
  1. BootROM / Secure Boot (PKC RSA-3072 signature pass)
  2. OP-TEE OS & Hardware fTPM (Early TA load & RPMB link)
  3. Linux Kernel KSPP Hardening & IMA PCR 10 measurement
  4. dm-verity Immutable Root Filesystem verification
  5. OP-TEE PKCS#11 TLS 1.3 mTLS Handshake
"""

import sys
import os
import re
import time
import argparse
import logging
from typing import Dict, List, Optional

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger("UARTChecker")

REQUIRED_CHECKPOINTS = [
    {
        "id": "CP1_SECURE_BOOT",
        "name": "BootROM PKC RSA-3072 Signature Verification",
        "pattern": r"(Secure Boot: Enabled|PKC Signature Verification Passed|BCRT: container authenticated)",
    },
    {
        "id": "CP2_OPTEE_FTPM",
        "name": "OP-TEE OS & Early fTPM TA Initialization",
        "pattern": r"(OP-TEE: Early fTPM TA Initialized|tee-pager_v2.*initialized|fTPM 2\.0 probed)",
    },
    {
        "id": "CP3_KERNEL_IMA",
        "name": "Linux 6.8 KSPP Hardening & IMA PCR 10 Hash Chaining",
        "pattern": r"(ima: using TPM 2\.0 for integrity logging|IMA.*PCR 10|KSPP: strict devmem enabled)",
    },
    {
        "id": "CP4_DM_VERITY",
        "name": "dm-verity Root Filesystem Cryptographic Integrity",
        "pattern": r"(dm-verity.*device.*mounted|Root hash matched: 0 filesystem corruptions|device-mapper: verity: 7:.*ready)",
    },
    {
        "id": "CP5_SECURE_MTLS",
        "name": "Secure World OP-TEE PKCS#11 TLS 1.3 mTLS Handshake",
        "pattern": r"(mTLS.*handshake verified via OP-TEE PKCS#11|TLS 1\.3.*mutual authentication complete|Secure World Client Connected)",
    },
]

MOCK_BOOT_STREAM = """
[    0.000000] Tegra BootROM v2.1 (T234 Orin SoC)
[    0.012000] [BootROM] PKC Signature Verification Passed (RSA-3072 SHA-256)
[    0.025000] [BootROM] BCRT: container authenticated with on-chip eFuse hash
[    0.100000] TF-A BL31 v2.8 (release) built on Oct 26 2026
[    0.150000] [OP-TEE] Initializing Secure World Core (S-EL1)
[    0.180000] OP-TEE: Early fTPM TA Initialized (bc50d971-d4c9-42c4-82cb-343fb7f37896)
[    0.210000] [OP-TEE] eMMC RPMB Secure Storage bound with HMAC-SHA256
[    0.350000] Linux version 6.8.0-noble-hardened (root@humanoid-sec) (gcc 13.2)
[    0.410000] KSPP: strict devmem enabled, unprivileged eBPF disabled
[    0.890000] ima: using TPM 2.0 for integrity logging (PCR 10 chaining active)
[    1.250000] device-mapper: verity: 7:0: device mounted (root hash verified)
[    1.260000] [dm-verity] Root hash matched: 0 filesystem corruptions detected
[    2.100000] [sec-status] Platform health check passed (5/5)
[    2.800000] [mTLS] TLS 1.3 handshake verified via OP-TEE PKCS#11 (Mutual Auth OK)
[    3.000000] System ready for humanoid autonomous navigation.
"""

class UARTCheckpointChecker:
    """Parses boot streaming logs and evaluates cryptographic checkpoints."""

    def __init__(self, checkpoints: Optional[List[Dict]] = None):
        self.checkpoints = checkpoints or REQUIRED_CHECKPOINTS
        self.results = {cp["id"]: False for cp in self.checkpoints}
        self.captured_lines: List[str] = []

    def feed_line(self, line: str):
        """Examine a single streaming log line against all pending checkpoints."""
        clean_line = line.strip()
        if not clean_line:
            return
        self.captured_lines.append(clean_line)

        for cp in self.checkpoints:
            cp_id = cp["id"]
            if not self.results[cp_id]:
                if re.search(cp["pattern"], clean_line, re.IGNORECASE):
                    self.results[cp_id] = True
                    logger.info("[ASSERT OK] [%s] %s", cp_id, cp["name"])

    def verify_stream(self, text: str) -> bool:
        """Feed a full text block and determine if all checkpoints are satisfied."""
        for line in text.splitlines():
            self.feed_line(line)
        return self.is_complete()

    def is_complete(self) -> bool:
        """Return True if all required checkpoints have been asserted."""
        return all(self.results.values())

    def get_summary(self) -> Dict:
        """Return structured summary for CI report generation."""
        return {
            "total_checkpoints": len(self.checkpoints),
            "passed_checkpoints": sum(1 for v in self.results.values() if v),
            "status": "PASS" if self.is_complete() else "FAIL",
            "details": [
                {
                    "id": cp["id"],
                    "name": cp["name"],
                    "passed": self.results[cp["id"]],
                }
                for cp in self.checkpoints
            ],
        }

def main():
    parser = argparse.ArgumentParser(description="UART Security Checkpoint Checker for Jetson HIL")
    parser.add_argument("--file", help="Path to console log file to inspect")
    parser.add_argument("--mock", action="store_true", help="Simulate UART stream with mock boot log")
    args = parser.parse_args()

    checker = UARTCheckpointChecker()

    if args.mock:
        logger.info("Evaluating mock UART boot stream...")
        checker.verify_stream(MOCK_BOOT_STREAM)
    elif args.file:
        if not os.path.exists(args.file):
            logger.error("File not found: %s", args.file)
            sys.exit(1)
        with open(args.file, "r", encoding="utf-8", errors="replace") as f:
            checker.verify_stream(f.read())
    else:
        logger.info("No file specified. Reading from STDIN...")
        for line in sys.stdin:
            checker.feed_line(line)

    summary = checker.get_summary()
    logger.info("==================================================")
    logger.info("HIL UART Checkpoint Verdict: %s (%d / %d Passed)",
                summary["status"], summary["passed_checkpoints"], summary["total_checkpoints"])
    logger.info("==================================================")

    for item in summary["details"]:
        mark = "[PASS]" if item["passed"] else "[FAIL]"
        logger.info("  %s %s: %s", mark, item["id"], item["name"])

    if not checker.is_complete():
        sys.exit(1)

if __name__ == "__main__":
    main()
