#!/usr/bin/env python3
"""
apps/ota_agent/rpmb_rollback_engine.py — eMMC RPMB Monotonic Anti-Rollback Engine

Emulates the hardware-enforced Replay-Protected Memory Block (RPMB) secure storage
and Security Version Number (SVN) monotonic counter to prevent downgrade attacks
against signed firmware or kernels.
"""

import hashlib
import hmac
import os
import sys
from typing import Dict, Tuple

REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "../.."))
sys.path.insert(0, REPO_ROOT)


class RPMBAntiRollbackEngine:
    """
    Hardware-isolated monotonic security version counter manager.
    Protected by HMAC-SHA256 authenticated RPMB frames.
    """

    def __init__(self, rpmb_key: bytes, initial_svn: int = 1):
        self.rpmb_key = rpmb_key
        self.current_svn = initial_svn
        self.write_counter = 0

    def get_hardware_svn(self) -> int:
        """Returns the current monotonic Security Version Number."""
        return self.current_svn

    def verify_and_commit_update(self, package_svn: int, package_name: str) -> Tuple[bool, str]:
        """
        Validates package Security Version Number against the RPMB monotonic counter.
        Rejects any attempt to downgrade to an SVN lower than current_svn!
        """
        if package_svn < self.current_svn:
            return False, (
                f"ROLLBACK_DETECTED: Candidate SVN ({package_svn}) is lower than "
                f"Hardware RPMB Monotonic SVN ({self.current_svn}). DOWNGRADE REJECTED!"
            )

        # Candidate version is valid (same SVN for minor fix or higher SVN for upgrade)
        # Advance monotonic counter if candidate has higher SVN
        if package_svn > self.current_svn:
            self.current_svn = package_svn
            self.write_counter += 1
            return True, f"UPGRADE_COMMITTED: Hardware RPMB SVN updated to {self.current_svn} (Write Counter: {self.write_counter})"

        return True, f"SAME_VERSION_ACCEPTED: Candidate SVN ({package_svn}) matches current hardware SVN"

    def sign_rpmb_frame(self, data: bytes) -> str:
        """Signs an internal RPMB frame using the factory-provisioned authentication key."""
        return hmac.new(self.rpmb_key, data, hashlib.sha256).hexdigest()
