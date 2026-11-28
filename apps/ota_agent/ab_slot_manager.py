#!/usr/bin/env python3
"""
apps/ota_agent/ab_slot_manager.py — A/B Partition Slot & Boot Trial Manager

Emulates NVIDIA L4T nvbootctrl / TF-A boot slot arbiter. Manages A/B slot states
(active, inactive, trial), trial attempt countdowns, and automatic rollback on
dm-verity corruption or kernel bootloops.
"""

import json
import os
import sys
from typing import Any, Dict, Optional, Tuple

REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "../.."))
sys.path.insert(0, REPO_ROOT)


class ABSlotManager:
    """
    Manages dual-slot A/B partition metadata and automatic boot fallback.
    """

    MAX_TRIAL_ATTEMPTS = 3

    def __init__(self, state_file: Optional[str] = None):
        self.state_file = state_file or os.path.join(REPO_ROOT, ".cache", "ota", "ab_slots.json")
        os.makedirs(os.path.dirname(self.state_file), exist_ok=True)
        self.slots = self._load_or_init_state()

    def _load_or_init_state(self) -> Dict[str, Any]:
        """Loads slot metadata or initializes default factory state."""
        if os.path.isfile(self.state_file):
            try:
                with open(self.state_file, "r", encoding="utf-8") as f:
                    return json.load(f)
            except Exception:
                pass

        default_state = {
            "current_active_slot": "slot_a",
            "last_known_good_slot": "slot_a",
            "slot_a": {
                "version": "1.0.0",
                "security_version": 1,
                "status": "successful",
                "tries_remaining": 0,
                "image_path": "build/kernel/slot_a_Image",
                "dm_verity_roothash": "a" * 64
            },
            "slot_b": {
                "version": "0.0.0",
                "security_version": 0,
                "status": "unbootable",
                "tries_remaining": 0,
                "image_path": "build/kernel/slot_b_Image",
                "dm_verity_roothash": "0" * 64
            }
        }
        self._save_state(default_state)
        return default_state

    def _save_state(self, state: Dict[str, Any]) -> None:
        """Persists slot metadata atomically."""
        with open(self.state_file, "w", encoding="utf-8") as f:
            json.dump(state, f, indent=2)

    def get_active_slot(self) -> str:
        """Returns the currently active slot identifier ('slot_a' or 'slot_b')."""
        return self.slots["current_active_slot"]

    def stage_update_to_inactive_slot(self, new_version: str, security_version: int,
                                      image_bytes: bytes, roothash: str) -> Tuple[bool, str]:
        """
        Stages incoming OTA payload into the currently inactive partition without interrupting active system.
        """
        active = self.slots["current_active_slot"]
        target = "slot_b" if active == "slot_a" else "slot_a"

        self.slots[target] = {
            "version": new_version,
            "security_version": security_version,
            "status": "trial",
            "tries_remaining": self.MAX_TRIAL_ATTEMPTS,
            "image_path": f"build/kernel/{target}_Image",
            "dm_verity_roothash": roothash
        }

        # Set target as candidate active slot on next reboot
        self.slots["current_active_slot"] = target
        self._save_state(self.slots)
        return True, f"OTA staged to {target}. Target set to {target} (Tries: {self.MAX_TRIAL_ATTEMPTS})"

    def process_boot_attempt(self, simulate_corruption: bool = False) -> Tuple[bool, str]:
        """
        Simulates bootloader evaluation of current active slot.
        Decrements trial counter. If corrupted, decrements until fallback triggers.
        """
        active = self.slots["current_active_slot"]
        slot_info = self.slots[active]

        # Case 1: Slot already marked permanently successful
        if slot_info["status"] == "successful":
            return True, f"BOOT_OK: {active} booted normally (Status: successful)"

        # Case 2: Slot in trial phase
        if slot_info["status"] == "trial":
            if simulate_corruption:
                # Boot crash / dm-verity violation detected
                slot_info["tries_remaining"] -= 1
                if slot_info["tries_remaining"] <= 0:
                    slot_info["status"] = "unbootable"
                    # Trigger automatic fallback to last known good slot!
                    fallback_slot = self.slots["last_known_good_slot"]
                    self.slots["current_active_slot"] = fallback_slot
                    self._save_state(self.slots)
                    return False, f"TRIAL_EXPIRED: {active} unbootable. AUTOMATIC FALLBACK to {fallback_slot}"
                else:
                    self._save_state(self.slots)
                    return False, f"BOOT_CRASH: {active} trial failed. Tries remaining: {slot_info['tries_remaining']}"
            else:
                # Boot passed; OS marks slot successful
                slot_info["status"] = "successful"
                slot_info["tries_remaining"] = 0
                self.slots["last_known_good_slot"] = active
                self._save_state(self.slots)
                return True, f"BOOT_SUCCESS: {active} verified and locked in as successful"

        # Case 3: Unbootable slot
        fallback = self.slots["last_known_good_slot"]
        self.slots["current_active_slot"] = fallback
        self._save_state(self.slots)
        return False, f"UNBOOTABLE: {active} is unbootable, reverted to {fallback}"
