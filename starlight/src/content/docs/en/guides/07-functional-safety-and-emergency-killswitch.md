---
title: "07. Functional Safety & Secure World Emergency Kill-Switch: Joint Actuator Protection"
description: "Actuator hijacking threats, OP-TEE isolated Secure GPIO relays, Watchdog FIQs, and Safe Torque-Off"
---

> **Purpose**: Explain the physical safety risks of humanoid joint actuator runaway caused by kernel-level compromises, and demonstrate the hardware-isolated Safe Torque-Off (STO) architecture powered by ARM TrustZone, OP-TEE Secure World GPIO relays, Secure Watchdog FIQs, and cryptographically signed cloud E-Stops.  
> **Target Audience**: Robotics software engineers, embedded safety architects, and system security practitioners.  
> **Status**: Production Guide  

> [!TIP] 📽️ **Seminar Presentation Slides (Reveal.js)**
> An interactive full-screen seminar slide deck visualizing the core concepts of this guide is available:
> 👉 **[Open Interactive Slide Deck (`guide_07_functional_safety_and_emergency_killswitch.html`)](/humanoid-sec-platform/presentations/guide_07_functional_safety_and_emergency_killswitch.html)** (New Window Fullscreen) | [📊 Presentation Hub](/humanoid-sec-platform/presentations/index.html)  

---

## 1. Physical Hazard: "When Software Exploits Become Lethal Weapons"

When a standard server or personal computer is compromised, damage is generally confined to data loss or extortion.  
However, when a **100kg+ humanoid robot equipped with dozens of high-torque BLDC motors and kilowatt-hour batteries** is compromised, software vulnerabilities translate directly into kinetic hazards:

[![Safety Kill-Switch Architecture](/humanoid-sec-platform/diagrams/safety_killswitch_architecture.svg)](/humanoid-sec-platform/diagrams/safety_killswitch_architecture.html)
> 💡 *Click to open the [Archify Interactive Viewer](/humanoid-sec-platform/diagrams/safety_killswitch_architecture.html) for Normal World isolation and Secure GPIO power relay architectures.*

### 1.1. Kernel-Level Actuator Hijacking
1. **Zero-Day Exploitation**: An attacker breaches the Normal World Linux kernel (Ring 0) via driver vulnerabilities or corrupted memory.
2. **Motor Driver Override**: The adversary bypasses joint velocity and torque safety limits over `CAN` or `EtherCAT`, commanding high-velocity collisions toward human workers or factory infrastructure.
3. **Software Shutdown Failure**: User-space commands such as `sudo shutdown` or process termination are ignored because kernel syscall entry points are intercepted by rootkit hooks.

> **Core Principle**: An untrusted operating system cannot be trusted to police its own physical safety. **Hardware-isolated security enclaves (TrustZone) must intervene directly.**

---

## 2. Hardware Power Relay Isolation in Secure World

The platform strips Normal World Linux of any physical ability to toggle motor inverter main power:

### 2.1. Physical Bus and Memory Partitioning
- **Secure GPIO Lines**: Actuator main power relay gate controls are connected exclusively to SoC TrustZone-dedicated hardware pins.
- **Unmapped in Linux MMU**: Linux kernel page tables contain zero virtual-to-physical mappings for these GPIO control registers. Direct register tampering via `/dev/mem` is trapped and rejected by hardware memory bus firewalls.
- **S-EL0 Exclusive Control**: Only the OP-TEE Secure World Trusted Application (`safety_killswitch_ta`) possesses the cryptographic privilege to energize or de-energize the actuator relay.

---

## 3. Secure Hardware Watchdog & Safe Torque-Off (STO)

To defend against kernel freezes and silent hijacking, the system incorporates an autonomous **Secure Watchdog**:

[![Safety Emergency Brake Sequence](/humanoid-sec-platform/diagrams/safety_emergency_brake.svg)](/humanoid-sec-platform/diagrams/safety_emergency_brake.html)
> 💡 *Click to open the [Archify Interactive Viewer](/humanoid-sec-platform/diagrams/safety_emergency_brake.svg) for Watchdog timeout and cloud-signed E-Stop sequence workflows.*

### 3.1. Integrity Heartbeat Pulse (100ms)
1. The Linux safety daemon issues an SMC call to OP-TEE **every 100ms**.
2. It submits verifiable runtime proof, including fresh fTPM PCR 10 logs and signed kernel integrity tokens.
3. OP-TEE verifies the proof and resets the 200ms hardware watchdog expiration timer.

### 3.2. Watchdog Expiry & FIQ Safe Torque-Off (200ms)
- If the kernel is compromised, frozen, or fails verification for longer than 200ms:
  - An immutable **Fast Interrupt (FIQ)** triggers inside ARM TrustZone.
  - The S-EL0 TA immediately pulls the relay gate to `LOW`, physically cutting inverter DC power.
  - Actuators enter **Safe Torque-Off (STO)**, neutralizing all kinetic movement.
  - PSCI signals put compromised Normal World CPU cores into permanent hardware sleep.

---

## 4. Cryptographically Signed Cloud Emergency Stop (E-Stop)

Remote E-Stop frames sent across radio/5G networks are secured against spoofing and replay attacks:

### 4.1. Single-Use Nonces and Authority Signatures
- Fleet dispatch centers issue E-Stops signed with the private key of the Fleet Root Authority alongside a fresh UUID nonce.
- OP-TEE validates the signature directly against pinned authority certificates in S-EL0.
- Validated E-Stops de-energize motor relays in **less than 50 milliseconds**.
- Replayed packets with previously consumed nonces are discarded instantly.

---

## 5. Hands-on: Testing Emergency Kill-Switches and Attacks

Verify the fail-safe mechanisms using the platform CLI tools:

### 5.1. Simulate Cloud E-Stop Trip
```bash
python3 apps/safety_agent/cloud_estop.py --test-trip
```

### 5.2. Run ATK-12 Actuator Hijack Automated Test
```bash
# Execute ATK-12 unit test
python3 -m unittest tests.test_attack_scenarios.TestRedBlueAttackScenarios.test_atk12_actuator_hijack_and_tee_killswitch_defense -v

# Run complete 12-attack suite
./humanoid.sh attack
```
- Expected Result: `12 / 12 Attacks Blocked (100% Defense)`.