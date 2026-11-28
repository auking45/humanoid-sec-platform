---
title: "08. Secure A/B Dual-Slot OTA & eMMC RPMB Anti-Rollback: Zero-Bricking Resilience"
description: "Zero-bricking during power interruptions, A/B automated fallback state machine, and eMMC RPMB hardware monotonic SVN"
---

> **Purpose**: Explain the critical reliability and security challenges of wireless Over-The-Air (OTA) updates on autonomous humanoid robots—including mid-flash power-loss bricking, corrupted rootfs bootloops, and downgrade attacks—and introduce hitless A/B dual-slot staging, 3-strike trial boot fallbacks, and eMMC RPMB hardware monotonic security versioning (SVN).  
> **Target Audience**: Embedded firmware developers, robotics fleet infrastructure engineers, and systems security architects.  
> **Status**: Production Guide  

> [!TIP] 📽️ **Seminar Presentation Slides (Reveal.js)**
> An interactive full-screen seminar slide deck visualizing the core concepts of this guide is available:
> 👉 **[Open Interactive Slide Deck (`guide_08_secure_ab_ota_and_anti_rollback.html`)](/humanoid-sec-platform/presentations/guide_08_secure_ab_ota_and_anti_rollback.html)** (New Window Fullscreen) | [📊 Presentation Hub](/humanoid-sec-platform/presentations/index.html)  

---

## 1. The OTA Reliability Dilemma: "Who Fixes a Bricked Robot in the Field?"

Humanoid robots operating in warehouses, remote construction sites, and hazardous facilities have strictly limited physical access.  
Deploying wireless Over-The-Air (OTA) firmware or kernel updates under a single-partition model presents unacceptable operational hazards:

[![A/B Slot Fallback Sequence](/humanoid-sec-platform/diagrams/ota_ab_slot_fallback.svg)](/humanoid-sec-platform/diagrams/ota_ab_slot_fallback.html)
> 💡 *Click to open the [Archify Interactive Viewer](/humanoid-sec-platform/diagrams/ota_ab_slot_fallback.svg) for trial countdown decrementing and automatic fallback sequences.*

### 1.1. Single-Partition Update Hazards
1. **Mid-Flash Power Outages (Bricking)**: If battery exhaustion or wireless disconnect occurs while flashing raw flash sectors, the kernel is permanently corrupted, leaving the robot in an unbootable state.
2. **Corrupted Images & Bootloops**: Newly updated kernels with driver defects or dm-verity hash mismatches crash repeatedly on boot, severing wireless telemetry and precluding remote remediation.

---

## 2. Hitless A/B Dual-Slot Partitioning

To guarantee zero downtime and crash resilience, storage is partitioned symmetrically into `Slot A` and `Slot B`:

### 2.1. Background Inactive Slot Flashing
- While the robot executes tasks live from `Slot A`, the new update package (v1.1) is **streamed and written directly to the inactive `Slot B`**.
- Even if power is severed mid-write, `Slot A` remains completely untouched, completely eliminating bricking hazards.

### 2.2. 3-Strike Trial Boot & Automatic Fallback
1. Upon flashing, the bootloader metadata is configured: *"Next target is Slot B with 3 trial attempts remaining."*
2. As the robot boots into `Slot B`, the trial counter decrements (`3 -> 2 -> 1`).
3. If dm-verity or kernel integrity fails to report success (`mark_successful`) across 3 consecutive attempts:
   - **The bootloader automatically reverts the active slot to `Slot A`**.
   - The robot boots safely back to the last-known-good OS in under 30 seconds and transmits an *"Update Failed / Fallback Active"* incident report to the cloud fleet dashboard.

---

## 3. The Threat of Downgrade Attacks (Rollback Exploitation)

Cryptographic signature verification alone is insufficient to protect fleet robots. Adversaries exploit **"legitimately signed, vulnerable historical firmware"**:

[![eMMC RPMB Anti-Rollback Pipeline](/humanoid-sec-platform/diagrams/ota_rpmb_anti_rollback.svg)](/humanoid-sec-platform/diagrams/ota_rpmb_anti_rollback.html)
> 💡 *Click to open the [Archify Interactive Viewer](/humanoid-sec-platform/diagrams/ota_rpmb_anti_rollback.svg) for eMMC RPMB monotonic SVN validation pipelines.*

### 3.1. Mechanics of a Downgrade Attack
- Firmware v1.0 released a year ago had an unpatched kernel privilege escalation vulnerability.
- An attacker captures the official v1.0 binary and attempts to re-flash it onto a patched v2.0 robot.
- Because classical Secure Boot only verifies cryptographic signature validity, the loader accepts v1.0 as authentic.
- Result: The platform is forcibly reverted to an exploitable software state.

---

## 4. eMMC RPMB Monotonic Anti-Rollback Defense

The platform enforces version monotonicity using **isolated hardware storage (eMMC RPMB)**:

### 4.1. Replay-Protected Memory Block (RPMB)
- eMMC and UFS memory chips contain a dedicated RPMB partition accessible exclusively via HMAC-SHA256 authenticated read/write operations using keys provisioned during SoC manufacturing.
- Standard file system commands and full flash formatting cannot overwrite or roll back RPMB monotonic counters.

### 4.2. Monotonic SVN Enforcement Rules
- Every update bundle embeds a tamper-evident **Security Version Number (SVN)**.
- The OP-TEE S-EL0 Anti-Rollback Engine (`rpmb_rollback_engine.py`) enforces:
  - $\text{SVN}_{\text{candidate}} < \text{SVN}_{\text{RPMB}} \implies$ **Downgrade detected (`ROLLBACK_DETECTED`), flashing aborted immediately** (`ATK-13`).
  - $\text{SVN}_{\text{candidate}} \ge \text{SVN}_{\text{RPMB}} \implies$ Flashing authorized; monotonic counter advanced upon successful trial boot.

---

## 5. Hands-on: Testing A/B Fallback & RPMB Anti-Rollback

Verify slot fallback and downgrade prevention via the platform CLI:

### 5.1. Inspect A/B Slot Metadata and Hardware SVN
```bash
python3 apps/ota_agent/ota_package_verifier.py --status
```
- Inspect outputs: `Active Slot: slot_a`, `Hardware RPMB SVN: 2`, and per-slot trial attempt records.

### 5.2. Run ATK-13 Downgrade Attack and A/B Fallback Test
```bash
# Run ATK-13 unit test
python3 -m unittest tests.test_attack_scenarios.TestRedBlueAttackScenarios.test_atk13_firmware_downgrade_and_ab_fallback_defense -v

# Run full 13-attack test suite
./humanoid.sh attack
```
- Expected Result: `13 / 13 Attacks Blocked (100% Defense)`.