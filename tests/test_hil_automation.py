"""
tests/test_hil_automation.py — Unit & Integration Tests for Physical HIL Automation
"""

import unittest
import os
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT))

from tools.hil.usb_relay_ctrl import USBRelayController
from tools.hil.uart_checkpoint_checker import UARTCheckpointChecker, REQUIRED_CHECKPOINTS, MOCK_BOOT_STREAM
from scripts.hil_test_runner import run_hil_pipeline

class TestHILAutomation(unittest.TestCase):
    """Verifies HIL USB relay actuation, UART checkpoint parser, and end-to-end pipeline."""

    def test_01_usb_relay_controller_simulation(self):
        """Verify USB relay state machine transitions in simulation mode."""
        relay = USBRelayController(simulation=True)
        self.assertTrue(relay.simulation)

        relay.power_off()
        self.assertFalse(relay.relay_state[1])

        relay.power_on()
        self.assertTrue(relay.relay_state[1])

        relay.force_recovery_sequence(hold_seconds=0.1)
        self.assertTrue(relay.relay_state[1])   # Power restored
        self.assertFalse(relay.relay_state[2])  # Recovery released

        relay.cold_reboot_sequence(off_delay=0.1)
        self.assertTrue(relay.relay_state[1])

    def test_02_uart_checkpoint_checker_complete_stream(self):
        """Verify UART checker asserts all 5 required security checkpoints from valid boot stream."""
        checker = UARTCheckpointChecker()
        success = checker.verify_stream(MOCK_BOOT_STREAM)
        self.assertTrue(success, "All 5 security checkpoints must pass on standard hardened stream")

        summary = checker.get_summary()
        self.assertEqual(summary["status"], "PASS")
        self.assertEqual(summary["passed_checkpoints"], 5)
        self.assertEqual(summary["total_checkpoints"], 5)

    def test_03_uart_checkpoint_checker_missing_checkpoint_fails(self):
        """Verify UART checker fails if a critical checkpoint (e.g. dm-verity) is absent."""
        corrupted_stream = """
        [ 0.012000] [BootROM] PKC Signature Verification Passed
        [ 0.180000] OP-TEE: Early fTPM TA Initialized
        [ 0.890000] ima: using TPM 2.0 for integrity logging
        [ 2.800000] [mTLS] TLS 1.3 handshake verified via OP-TEE PKCS#11
        """
        checker = UARTCheckpointChecker()
        success = checker.verify_stream(corrupted_stream)
        self.assertFalse(success, "Missing dm-verity checkpoint must trigger failure")

        summary = checker.get_summary()
        self.assertEqual(summary["status"], "FAIL")
        self.assertEqual(summary["passed_checkpoints"], 4)
        self.assertFalse(checker.results["CP4_DM_VERITY"])

    def test_04_hil_pipeline_end_to_end(self):
        """Verify full end-to-end HIL pipeline execution."""
        success = run_hil_pipeline(board="jetson-agx-orin-devkit", simulation=True)
        self.assertTrue(success, "HIL pipeline must complete with 100% pass in simulation mode")

if __name__ == "__main__":
    unittest.main()
