---
title: "Humanoid Robot Threat Model (STRIDE)"
description: "Robot-specific attack surfaces, STRIDE threat analysis matrix, and defense control mapping"
---

> **Methodology**: STRIDE (Spoofing, Tampering, Repudiation, Information Disclosure, Denial of Service, Elevation of Privilege)
> **Target System**: NVIDIA Jetson Humanoid Robot Autonomous Platform
> **Status**: Approved / Baseline

---

## 1. Threat Environment & Humanoid Safety Context

- **Physical Safety Hazards**: Humanoids operate autonomously within human work environments. Exploitation leads not only to data leaks, but to **physical damage, human injury, and hazardous actuator motion**.
- **Physical Access Surface**: Unlike datacenter servers, robots are physically accessible to attackers, requiring defense against direct memory dumping and hardware probing.

---

## 2. Attack Surface Analysis

[![STRIDE Threat Model](/humanoid-sec-platform/diagrams/threat_model_stride.svg)](/humanoid-sec-platform/diagrams/threat_model_stride.html)
> 💡 *Click to open the [Archify Interactive Diagram](/humanoid-sec-platform/diagrams/threat_model_stride.html) mapping attack surfaces to STRIDE threats and countermeasures.*

1. **Physical & Hardware Interface**:
   - Chip-off attacks on eMMC/UFS storage for offline rootfs tampering and key extraction.
   - Bootloader hijacking via debug headers (UART, JTAG).
   - Packet spoofing on internal CAN FD and Ethernet sensor/actuator buses.
2. **Network & Wireless Teleoperation**:
   - Man-in-the-Middle (MITM) attacks spoofing cloud fleet management servers.
   - Malicious firmware or poisoned AI model weights distributed via OTA.
3. **Software & Runtime Interfaces**:
   - Memory corruption vulnerabilities in ROS 2 / Isaac middleware nodes.
   - Privilege escalation and unauthorized rootkit installation via kernel modules.

---

## 3. STRIDE Threat Analysis Matrix & 10 Attack Scenarios

> 💡 *For comprehensive technical specifications and automated attack verification code, refer to the [Attack Scenarios & Defense-in-Depth Guide](/humanoid-sec-platform/en/attack-defense-guide/).*

| Threat Category (STRIDE) | Attack Scenario ID & Title | Risk | Impact | Implemented Security Control |
| :---: | :--- | :---: | :--- | :--- |
| **Spoofing** | **ATK-05**: Filesystem Key Exfiltration & Rogue Robot mTLS<br>**ATK-10**: Network MITM & Rogue Motion Command Injection | **Critical** | Unauthorized fleet access, device cloning, motion tampering | **Zero Plaintext Key Policy**, OP-TEE PKCS#11 TA isolation, **TLS 1.3 mTLS + PFS** |
| **Tampering** | **ATK-01**: Bootloader/Kernel Ciphertext Tamper & Rogue PKC<br>**ATK-03**: Offline Chip-off Flash Storage Tampering<br>**ATK-06**: Stage 2 UEFI db Signature Forgery & AuthVar Tamper<br>**ATK-09**: Runtime Executable Tampering & Stripped IMA xattr | **Critical** | Backdoor kernel launch, binary tampering, unauthorized processes | **Root of Trust Secure Boot (PKC + eFuse + SBKPKC)**, **EROFS + dm-verity**, **Stage 2 UEFI db RSA-3072**, **IMA Appraisal (`ima_policy=tcb`)** |
| **Repudiation** | **ATK-04**: Stealth Malware Execution & Quote Replay | **Medium** | Concealed compromise, falsified telemetry, denied forensics | **IMA Runtime Measurement -> fTPM PCR 10 Chaining**, Fresh Nonce Remote Attestation |
| **Information Disclosure** | **ATK-05**: Storage Dump Extracting Private Keys & AI Weights<br>**ATK-07**: Physical Memory (`/dev/mem`) Snooping | **Critical** | Intellectual property theft, credential compromise | **Zero Plaintext Key (`CKA_EXTRACTABLE=FALSE`)**, **KSPP Hardening (`CONFIG_STRICT_DEVMEM=y`)** |
| **Denial of Service** | DoS attack disrupting control loops causing stability loss and fall | **High** | Balance failure, human injury, robot damage | **Watchdog Fail-Safe**, Safe stop fallback upon cryptographic verification failure |
| **Elevation of Privilege** | **ATK-02**: Unsigned Rootkit Kernel Module (`.ko`) Injection<br>**ATK-07**: Kernel Runtime Exploitation (eBPF, Heap Corruption)<br>**ATK-08**: Normal World TrustZone Memory Intrusion & Storage Rollback | **Critical** | Ring 0 compromise, TrustZone TZDRAM intrusion, state rollback | **`CONFIG_MODULE_SIG_FORCE=y`**, **KSPP Kernel Hardening**, **ARM TrustZone Hardware Firewall**, **RPMB Write Counter Auth** |

---

## 4. Security Controls Mapping Table

Technical countermeasure alignment with identified STRIDE threats and automated verification test cases:

```text
 STRIDE Threats               Technical Security Controls            Verification Tests (tests/)
 ─────────────────            ───────────────────────────            ───────────────────────────
 Device Cloning / Spoofing ──> OP-TEE PKCS#11 TA + fTPM ───────────> test_atk05, test_atk10
 Flash Storage Tampering   ──> EROFS + dm-verity Block Integrity ──> test_atk03
 Plaintext Key Leakage     ──> SoftHSMv2 PKCS#11 URI Pipeline ────> test_atk05
 Rootkit / Kernel Exploit  ──> KSPP Hardening + Forced Mod Sign ──> test_atk02, test_atk07
 Secure Boot Bypass        ──> NVIDIA PKC + Stage 2 UEFI db + EKB ─> test_atk01, test_atk06
 TrustZone / Rollback      ──> ARM TrustZone + RPMB Counter ───────> test_atk08
 Runtime Binary Tamper     ──> IMA Appraisal (imasig) ────────────> test_atk09
 Stale / Replayed Quote    ──> fTPM PCR 10 + Nonce Challenge ─────> test_atk04
```

---

## 5. Residual Risk & Production Guidelines

1. **Hardware Glitch & Fault Injection**:
   - This verification platform focuses on software and architecture security layers. Physical production boards must integrate electromagnetic shielding and power glitch detection.
2. **Transitioning to Enterprise Hardware HSM**:
   - SoftHSMv2 is utilized in development and CI environments. Production deployment requires switching `PKCS11_MODULE_PATH` to FIPS 140-2/3 Level 3 certified hardware HSMs.

---

## 6. Quantum Threat Modeling & Harvest-Now-Decrypt-Later (HNDL)

### 6.1. Cryptographic Threat Landscape from Quantum Computing
The advent of cryptanalytically relevant quantum computers (CRQC) invalidates classical public key infrastructure via Shor's and Grover's algorithms:

1. **Total Breakdown of Classical Asymmetric Cryptography (Shor's Algorithm)**:
   - Discrete logarithm and integer factorization problems underlying RSA (RSA-3072) and elliptic curves (ECDSA P-256, ECDH X25519) are solved in polynomial time.
   - Direct impact: Complete forgery of firmware / kernel module signatures and eavesdropping of TLS 1.3 session keys.
2. **HNDL (Harvest Now, Decrypt Later) Wiretap Attacks**:
   - Adversaries record encrypted wireless telemetry (LiDAR feeds, spatial maps, joint motor actuation vectors) today to decrypt them retroactively once quantum computers become accessible.
   - Compromises high-assurance robotics deployments whose operational confidentiality exceeds a 10–20 year horizon.
3. **Halving of Symmetric Margins (Grover's Algorithm)**:
   - AES-128 effective security margin drops to 64 bits (susceptible to quantum brute-force). SHA-256 collision resistance drops to 128 bits.
   - Mitigation: Mandatory upgrade to AES-256 and SHA-384+ primitives.

### 6.2. Hybrid Post-Quantum Defense Matrix
- **Hybrid KEM (X25519 + ML-KEM-768)**: Binds classical ECDH with NIST FIPS 203 lattice-based KEM; eavesdropped traffic remains secure as long as either algorithm holds.
- **Dual-Verification Signatures (RSA-3072 + ML-DSA-65)**: Enforces dual cryptographic sign-offs on immutable storage (`dm-verity`) and kernel modules, evaluated in `ATK-11`.

---

## 7. Functional Safety Threat Modeling: Actuator Hijack & Fail-Safe Kill-Switch

### 7.1. Threat Analysis: "Rogue Humanoid with Compromised Kernel"
Humanoid robots possess high-torque BLDC actuators and operate in close physical proximity to human personnel:
1. **Kernel-Level Actuator Hijack**:
   - An attacker exploiting a kernel vulnerability gains Ring 0 execution and overrides motion control limits (`CAN`/`EtherCAT`), commanding full-torque collisions toward personnel or critical infrastructure.
   - Standard user-space termination commands (`kill`, `shutdown`) are disregarded by the compromised kernel.
2. **Denial of Safe-Stop (Communication Loss / Process Freeze)**:
   - Adversaries sever network links or freeze telemetry reporting daemons to inhibit incoming emergency stop commands from fleet dispatchers.

### 7.2. TrustZone Hardware Fail-Safe Kill-Switch Defense Controls
- **Physical Relay Isolation in Secure World**:
  - Actuator inverter main power relays are wired to isolated Secure GPIO lines accessible exclusively by OP-TEE S-EL0 Trusted Applications (`safety_killswitch_ta`), completely shielded from Normal World memory or kernel space.
- **Hardware Secure Watchdog & Periodic Heartbeat Expiry**:
  - Normal World Linux must periodically ping the Secure World watchdog (every 200ms) with valid fTPM and kernel health proofs. Watchdog expiry triggers an immutable hardware Fast Interrupt (FIQ), disconnecting motor power immediately and halting CPU cores via PSCI (`ATK-12`).
- **Cryptographically Signed Cloud E-Stop**:
  - The fleet control station can issue signed emergency stop frames directly validated within OP-TEE using pinned authority certificates and nonces, cutting motor relay power within 50ms.

---

## 8. Over-The-Air (OTA) Firmware Downgrade & Rollback Threat Model

### 8.1. Threat Analysis: Downgrade Attacks & Bricking
1. **Malicious Downgrade to Vulnerable Signed Firmware**:
   - Adversaries inject older, legitimately signed firmware binaries containing previously patched high-severity kernel vulnerabilities.
   - Because classical Secure Boot only verifies signature validity, unversioned loaders accept the outdated image without detecting the intentional downgrade.
2. **Power Loss / Mid-Flash Bricking**:
   - Single-partition devices brick permanently if power or network fails mid-write, rendering physical field service mandatory.
3. **Post-Update Bootloop**:
   - Newly deployed rootfs images failing dm-verity or library dependencies trigger crash loops without network connectivity to recover.

### 8.2. A/B Dual-Slot Partitioning & RPMB Monotonic Defense Controls
- **eMMC RPMB Monotonic Security Version Counter (Anti-Rollback SVN)**:
  - Security Version Numbers (SVN) are verified inside OP-TEE eMMC RPMB; packages with SVN lower than the hardware monotonic counter are rejected before writing (`ATK-13`).
- **A/B Dual-Slot Partitioning & Automatic Boot Fallback**:
  - Updates are staged in the inactive partition (`Slot B`) while `Slot A` runs live.
  - If the new slot fails to boot and report success within 3 boot attempts, the bootloader automatically reverts to the previous working slot.
- **Dual-Signed OTA Bundle Validation**:
  - OTA packages enforce dual signature verification (RSA-3072 + ML-DSA-65) to neutralize package tampering across wireless transit.

---

## 9. Physical Hardware Flashing & HIL Testbed Threat Model

### 9.1. Threat Analysis: Deployment Hazards & Test Automation Failures
1. **Manual Operator Errors & Irreversible Hard-Bricking**:
   - Human button pressing mistakes, timing errors during Force Recovery, or incorrect fuse hash burning cause permanent compute board destruction.
2. **Silent Boot Failures & Unasserted Checkpoints**:
   - Flashing completes successfully, but the system boots with Secure Boot unintentionally disabled or fTPM drivers unprobed, resulting in silent security regressions.
3. **Virtual-to-Physical Environmental Divergence**:
   - Tests pass cleanly under QEMU virtual emulation but fail on physical Tegra SoC silicon due to hardware PCIe NVMe links, eMMC RPMB hardware timing, or UART baud errors.

### 9.2. HIL Automation & Multi-Channel Relay Defense Controls
- **Automated USB Relay Power & Recovery Sequencer**:
  - Programmable multi-channel USB relays actuate Power (DC 19V), Force Recovery, and Reset pins with millisecond precision, ensuring 100% reproducible cold power cycling and APX recovery mode entry without manual touch.
- **Real-Time UART Serial Checkpoint Assertion**:
  - Hardware FTDI/CH340 serial lines continuously capture boot output across BootROM, TF-A, OP-TEE, and Linux 6.8, asserting essential checkpoints (`Secure Boot: Enabled`, `fTPM 2.0 probed`, `dm-verity verified`). Any missing checkpoint triggers an immediate CI failure.
- **CI/CD Dual-Matrix Partitioning (Virtual QEMU & Physical HIL)**:
  - GitHub Actions matrix orchestrates `qemu-virtual` in cloud runners alongside `hil-physical-orin` on self-hosted runners, ensuring comprehensive coverage across both emulation and physical silicon.

---

## 10. Taxonomy of Robotics Security Misconfigurations & Vulnerability Categories

Vulnerabilities arising from development convenience, debugging remnants, C/C++ system programming errors, or cryptographic primitive misuse are categorized across 8 primary taxonomies:

```text
+-----------------------------------------------------------------------------------+
|               Robotics Platform Vulnerability Taxonomy Matrix                     |
+-----------------------------------------------------------------------------------+
| [1. AUTH: Authentication & Boot Integrity] -> Unburned eFuses, Verification Skips |
| [2. EXEC: Execution & Ring 0 Protection]   -> Disabled Module Signatures, /dev/mem|
| [3. CONF: Configuration & Storage Security]-> dm-verity ignore_corruption, r/w fs|
| [4. RACE: Initialization Sequence Races]   -> fTPM Delay triggering IMA TPM-Bypass|
| [5. KEYS: Key Lifecycle & Credential Leaks]-> Plaintext disk caching, extractable|
| [6. SAFE: Functional Safety & Actuator Cut]-> Linux sysfs exposure of motor relay |
| [7. MEM:  C/C++ Memory Safety Vulnerability]-> Heap UAF, Stack Overflow, Double Free|
| [8. CRYP: Cryptographic Misconfiguration]   -> AES-ECB Leaks, GCM Nonce Reuse, Timing|
+-----------------------------------------------------------------------------------+
```

1. **Authentication & Boot Integrity (AUTH)**:
   - Omitting permanent eFuse lock burning (`SecurityMode=1`) leaves devices in open test states, permitting adversaries to boot malicious kernels signed with arbitrary keys.
2. **Code Execution & Ring 0 Protection (EXEC)**:
   - Disabling module signature enforcement (`module.sig_enforce=0`) to test external sensors enables attackers to load unsigned rootkit kernel modules (`.ko`) upon privilege escalation.
3. **Configuration & Storage Integrity (CONF)**:
   - Configuring `ignore_corruption` on dm-verity blocks suppresses I/O errors during block tampering, allowing executed backdoors to run undetected.
4. **Initialization Order & Race Conditions (RACE)**:
   - Late fTPM probing causes IMA to fall back to TPM-bypass mode during early boot, silently omitting runtime malware execution hashes from PCR 10.
5. **Key Management & Credential Exposure (KEYS)**:
   - Caching plaintext `.pem`/`.key` files in `/tmp` or environment files allows rogue processes to exfiltrate private identity keys and clone fleet robots.
6. **Functional Safety & Actuator Cutoff (SAFE)**:
   - Routing motor cutoff relays into Normal World Linux `/sys/class/gpio` allows a compromised kernel to override emergency stop signals and perpetuate actuator runaway.
7. **C/C++ Memory Safety Vulnerabilities (MEM)**:
   - Real-time nodes (CAN, EtherCAT, LiDAR parsers) suffering from Heap Use-After-Free, Stack Buffer Overflow, or Double Free flaws, enabling control flow hijacking or DoS crashes.
8. **Cryptographic Misconfiguration & Misuse (CRYP)**:
   - Flawed cipher configurations including AES-ECB mode structural data leakage, AES-GCM static nonce reuse leading to authentication key recovery and packet forgery, and early-exit timing attacks on MAC comparisons.

---

## 11. Detailed Threat Analysis of Memory Safety & Cryptographic Flaws

In-depth technical analysis of memory safety vulnerabilities in C/C++ embedded drivers and cryptographic misuse patterns across robotics subsystems:

### 11.1. C/C++ Memory Safety Exploits

1. **Heap Use-After-Free (UAF)**:
   - **Threat Scenario**: Sensor buffer or joint trajectory structs deallocated via `free()` without zeroing the dangling pointer. Subsequent allocations reuse the same memory chunk, allowing an attacker to corrupt vtables or function pointers with controlled payload data.
   - **Defensive Controls**: Linux KSPP `CONFIG_INIT_ON_FREE_DEFAULT_ON=y`, zero-fill allocators, modern C++ smart pointers (`std::unique_ptr`, `std::shared_ptr`), and static analyzer enforcement.
2. **Stack Buffer Overflow & Canary Hijacking**:
   - **Threat Scenario**: Bounds-unchecked memory copies (`strcpy`, `sprintf`) in serial debug shells or telemetry parsers overwrite the saved stack frame return address (LR), redirecting execution to shellcode or ROP chains.
   - **Defensive Controls**: GCC/Clang `-fstack-protector-strong` canary insertion, halting execution immediately via `__stack_chk_fail` upon canary corruption before the function epilogue executes.
3. **Double Free & Heap Metadata Corruption**:
   - **Threat Scenario**: Erroneous error handling invoking `free()` twice on the same memory block, creating circular fastbin/tcache references that lead to arbitrary write primitives.
   - **Defensive Controls**: Defensive programming with `SAFE_FREE` (setting pointer to `NULL` immediately after release) and heap integrity validation checks.

### 11.2. Cryptographic Misuse & Side-Channel Flaws

1. **AES-ECB Structural Pattern Leakage**:
   - **Threat Scenario**: Encrypting LiDAR point clouds or video frames using Electronic Codebook (ECB) mode. Identical 16-byte plaintext blocks yield identical ciphertexts, exposing structural map contours and human obstacle outlines without decryption keys.
   - **Defensive Controls**: Strict ban on ECB mode; mandatory adoption of authenticated ciphers (AEAD) such as AES-GCM-256 or ChaCha20-Poly1305.
2. **AES-GCM Nonce Reuse Catastrophe**:
   - **Threat Scenario**: Reusing a 96-bit IV with the same 256-bit AES key across telemetry packets due to unseeded PRNGs or static initialization. Attackers XOR ciphertexts to recover plaintext deltas and solve Galois field $GF(2^{128})$ equations to reconstruct GHASH authentication key $H$, forging arbitrary control commands.
   - **Defensive Controls**: Cryptographically secure random number generators (`getrandom`, `/dev/urandom`) guaranteeing one-time nonces, combined with monotonic counter IV generation.
3. **MAC Verification Timing Attacks (Early-Exit Side-Channel)**:
   - **Threat Scenario**: Using standard `memcmp()` or byte-by-byte loops to verify HMAC signatures. Early termination on the first non-matching byte causes measurable timing variations, enabling linear-time byte brute-forcing.
   - **Defensive Controls**: Mandatory constant-time comparison algorithms (`CRYPTO_memcmp`, `hmac.compare_digest`).