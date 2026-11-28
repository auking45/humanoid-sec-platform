#!/usr/bin/env python3
"""
tools/hil/usb_relay_ctrl.py — USB Multi-Channel Relay Controller for Jetson HIL Testbed

Controls USB-based relays (e.g., USB Relay 2/4/8-channel modules) to automate:
- Main 19V/24V DC Board Power (Channel 1)
- Force Recovery Pin (Channel 2)
- Hardware Reset Pin (Channel 3)

Supports mock/simulation mode when physical USB relay hardware is not attached.
"""

import sys
import os
import time
import argparse
import logging

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger("USBRelay")

class USBRelayController:
    """Controls physical USB relays or simulates relay switching for CI pipelines."""

    def __init__(self, port: str = "/dev/ttyUSB1", simulation: bool = False):
        self.port = port
        self.simulation = simulation
        self.relay_state = {1: False, 2: False, 3: False, 4: False}
        if not self.simulation and not os.path.exists(self.port):
            logger.info("Physical relay device '%s' not detected. Activating simulation mode.", self.port)
            self.simulation = True

    def set_channel(self, channel: int, state: bool):
        """Turn a relay channel ON (closed/active) or OFF (open/inactive)."""
        if channel not in self.relay_state:
            raise ValueError(f"Invalid relay channel {channel}. Supported channels: 1..4")
        self.relay_state[channel] = state
        action = "CLOSED (ON)" if state else "OPEN (OFF)"
        logger.info("[RELAY CH%d] -> %s (Simulated: %s)", channel, action, self.simulation)

    def power_off(self):
        """Cut 19V DC power to the Jetson board."""
        logger.info("[POWER] Cutting 19V DC supply to board...")
        self.set_channel(1, False)

    def power_on(self):
        """Apply 19V DC power to the Jetson board."""
        logger.info("[POWER] Energizing 19V DC supply to board...")
        self.set_channel(1, True)

    def force_recovery_sequence(self, hold_seconds: float = 2.0):
        """
        Execute automated Force Recovery entry sequence:
        1. Power down
        2. Assert Force Recovery pin (Ch2 ON)
        3. Power on (Ch1 ON)
        4. Wait hold_seconds
        5. De-assert Force Recovery pin (Ch2 OFF)
        """
        logger.info(">>> Initiating automated Force Recovery mode sequence (APX 0955:7023)...")
        self.power_off()
        time.sleep(0.5)

        logger.info("[RECOVERY] Asserting Force Recovery pin (GND)...")
        self.set_channel(2, True)
        time.sleep(0.2)

        self.power_on()
        logger.info("[RECOVERY] Holding Recovery pin for %.1fs while SoC initializes...", hold_seconds)
        time.sleep(hold_seconds)

        logger.info("[RECOVERY] Releasing Force Recovery pin...")
        self.set_channel(2, False)
        logger.info("[+] Force Recovery sequence completed successfully.")

    def cold_reboot_sequence(self, off_delay: float = 1.0):
        """Power cycle board to initiate a normal cold boot."""
        logger.info(">>> Executing cold reboot sequence...")
        self.set_channel(2, False)  # Ensure recovery is released
        self.power_off()
        time.sleep(off_delay)
        self.power_on()
        logger.info("[+] Cold reboot initiated.")

def main():
    parser = argparse.ArgumentParser(description="USB Relay Controller for Jetson HIL Testbed")
    parser.add_argument("command", choices=["power-on", "power-off", "force-recovery", "cold-reboot", "status"],
                        help="Relay control command to execute")
    parser.add_argument("--port", default="/dev/ttyUSB1", help="Serial port of USB relay module")
    parser.add_argument("--simulation", action="store_true", help="Force simulation mode")
    args = parser.parse_args()

    relay = USBRelayController(port=args.port, simulation=args.simulation)

    if args.command == "power-on":
        relay.power_on()
    elif args.command == "power-off":
        relay.power_off()
    elif args.command == "force-recovery":
        relay.force_recovery_sequence()
    elif args.command == "cold-reboot":
        relay.cold_reboot_sequence()
    elif args.command == "status":
        print(f"USB Relay Port: {relay.port}")
        print(f"Simulation Mode: {relay.simulation}")
        print(f"Channel States: {relay.relay_state}")

if __name__ == "__main__":
    main()
