---
title: "09. Physical Hardware HIL Testbed & Continuous Security Verification (CI/CD)"
description: "Overcoming QEMU limits, multi-channel USB relay power automation, and UART real-time checkpoint assertions"
---

> **Audience**: Security Engineers, Robotics DevOps Engineers, Embedded Firmware Developers  
> **Key Topics**: Overcoming QEMU Virtual Limitations, Multi-Channel USB Relay Power Automation, UART Checkpoint Assertions, Continuous HIL Testbed Architecture

> [!TIP] 📽️ **Seminar Presentation Slides (Reveal.js)**
> An interactive full-screen seminar slide deck visualizing the core concepts of this guide is available:
> 👉 **[Open Interactive Slide Deck (`guide_09_hil_testbed_and_hardware_ci.html`)](/humanoid-sec-platform/presentations/guide_09_hil_testbed_and_hardware_ci.html)** (New Window Fullscreen) | [📊 Presentation Hub](/humanoid-sec-platform/presentations/index.html)

---

## 1. Beyond Virtual Emulation: Why Physical HIL Testing Is Indispensable

### 1.1. Strengths & Inherent Boundaries of QEMU Emulation
This security platform utilizes the QEMU `aarch64` (`virt,secure=on`) virtual machine to rigorously verify TF-A BL31, OP-TEE OS, Linux Kernel 6.8, fTPM 2.0, and dm-verity immutable root filesystems with 100% reproducibility in cloud environments.

However, physical deployment on production humanoid robots entails **silicon-specific hardware dynamics** that software emulation cannot recreate:
1. **Irreversible SoC On-Chip eFuse Burning**: Tegra hardware fuses (`0x209`, `PKC_HASH`) are physical One-Time Programmable (OTP) elements requiring empirical voltage and timing verification on live silicon.
2. **PCIe NVMe Storage Links & Bus Timing**: Hardware PCIe 4.0 link training, physical DMA read throughput for 4KB Merkle blocks under thermal stress, and actual flash endurance.
3. **OP-TEE eMMC RPMB Hardware Latency**: Actual hardware transmission of HMAC-SHA256 authenticated data frames between eMMC internal controllers and OP-TEE.
4. **Silent Boot Regressions**: Defective states where flashing succeeds but the board boots with Secure Boot unintentionally bypassed or fTPM drivers unprobed due to clock or power fluctuations.

[![HIL Testbed Architecture](/humanoid-sec-platform/diagrams/hil_testbed_architecture.svg)](/humanoid-sec-platform/diagrams/hil_testbed_architecture.html)
> 💡 *Click to inspect the interactive [Archify Architecture Diagram](/humanoid-sec-platform/diagrams/hil_testbed_architecture.html) showcasing USB relay wiring and security boundaries.*

---

## 2. Multi-Channel USB Relay Automated Recovery Sequencer

### 2.1. The Vulnerability of Manual Human Operation
Traditionally, flashing an NVIDIA Jetson board requires manual cable disconnection, holding down the `Force Recovery` button, pressing the `Power` button, and releasing recovery after exactly 2 seconds:
- Human timing errors lead to failed recovery entry and aborted builds.
- Lights-out 24/7 CI/CD automation is impossible when humans must physically press buttons.
- Pin shorts or voltage spikes during manual probing risk frying expensive development boards.

### 2.2. USB 4-Channel Relay Controller Mechanics
The HIL testbed automates all physical switching using a programmable **USB Multi-Channel Relay Module** ([`tools/hil/usb_relay_ctrl.py`](https://github.com/auking45/humanoid-sec-platform/blob/main/tools/hil/usb_relay_ctrl.py)):
- **Channel 1 (19V DC Main Power)**: Cold board power cutting and application.
- **Channel 2 (Force Recovery Pin)**: Asserting and releasing the SoC Recovery pin to ground.
- **Channel 3 (Reset Pin)**: Hardware reset pulsing.

[![HIL Automated Recovery Sequence](/humanoid-sec-platform/diagrams/hil_automated_recovery_sequence.svg)](/humanoid-sec-platform/diagrams/hil_automated_recovery_sequence.html)
> 💡 *Click to view the interactive [Archify Sequence Diagram](/humanoid-sec-platform/diagrams/hil_automated_recovery_sequence.html) animating the millisecond recovery sequence.*

```text
[HIL Runner CLI]                     [USB Relay Module]              [Jetson Physical Board]
       |                                  |                                  |
       |--- 1. Ch1 OPEN (Cut Power) ----->|=== 19V DC Line De-energized ====>| (Fully Discharged)
       |--- 2. Ch2 CLOSED (Hold Recov) -->|=== Recovery Pin Pulled to GND ==>|
       |--- 3. Ch1 CLOSED (Apply Power) ->|=== 19V DC Supply Energized =====>|
       |                                  |                                  | (SoC BootROM Init)
       |--- 4. Release Ch2 after 2.0s --->|=== Recovery Pin Released =======>|
       |                                  |                                  |
       |=== 5. USB Polling: Detect APX Recovery Device (0955:7023) 100% Deterministic ==>|
```

---

## 3. Real-Time UART Serial Security Checkpoint Assertion

As the physical board boots, the testbed monitors raw serial console logs over FTDI/CH340 (115200 bps 8N1) and asserts **5 Critical Security Checkpoints** in real time ([`tools/hil/uart_checkpoint_checker.py`](https://github.com/auking45/humanoid-sec-platform/blob/main/tools/hil/uart_checkpoint_checker.py)):

| Checkpoint ID | Boot Stage | Verification Pattern (Regex) | Security Guarantee |
| :--- | :--- | :--- | :--- |
| **CP1_SECURE_BOOT** | BootROM / TF-A | `Secure Boot: Enabled` \| `BCRT: container authenticated` | On-chip eFuse hash matches RSA-3072 container signature |
| **CP2_OPTEE_FTPM** | OP-TEE OS (S-EL1) | `Early fTPM TA Initialized` \| `fTPM 2.0 probed` | TrustZone fTPM TA loaded & bound to eMMC RPMB storage |
| **CP3_KERNEL_IMA** | Linux Kernel 6.8 | `ima: using TPM 2.0 for integrity logging` | KSPP hardening active & measurements chained to PCR 10 |
| **CP4_DM_VERITY** | Storage Integrity | `Root hash matched: 0 filesystem corruptions` | 4KB block Merkle tree validated on-the-fly with zero errors |
| **CP5_SECURE_MTLS** | Fleet Zero-Trust | `mTLS handshake verified via OP-TEE PKCS#11` | Mutual TLS 1.3 completed without exposing private keys |

If any checkpoint fails or times out, the HIL runner immediately fails the pipeline, preventing defective builds from reaching the field.

---

## 4. Master CLI & HIL Hands-on Workflow

### 4.1. Single-Command HIL Execution
Trigger the HIL pipeline via [`humanoid.sh`](https://github.com/auking45/humanoid-sec-platform/blob/main/humanoid.sh):

```bash
# Automated HIL run (defaults to simulation if no physical board connected)
./humanoid.sh hil

# Execute against physical hardware on connected self-hosted runner
./humanoid.sh hil --physical
```

---

## 5. Engineering Best Practices

1. **Dual-Matrix Testing**: Use cloud QEMU runners for rapid PR validation, and nightly physical HIL runs for full hardware certification.
2. **Zero Manual Touch**: Automate all pin actuations via multi-channel USB relays to eradicate human operational error.
3. **Strict Checkpoint Gates**: Require 100% assertion across all 5 cryptographic milestones before marking a build deployment-ready.