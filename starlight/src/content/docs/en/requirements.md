---
title: "Security Requirements Document (SRD)"
description: "Comprehensive specifications for boot chain, kernel, TEE, integrity measurement, HSM, and communication security"
---

> **Document ID**: `SRD-HSEC-2026-V1`  
> **Target Platform**: NVIDIA Jetson Humanoid Platform (QEMU aarch64 virt verification & L4T 6.x)  
> **Status**: Approved / Baseline

---

## 1. Overview

- **Document Purpose**: System Security Requirements Document (SRD) defining comprehensive security controls for humanoid robot controllers.
- **Scope**: Lifecycle coverage from hardware Root of Trust (RoT) to OS hardening, runtime verification, key management, and cloud mTLS.

### Requirement Identifier (ID) Conventions
- `SRD-BOOT-xxx`: Boot chain and Chain of Trust requirements
- `SRD-KERN-xxx`: Kernel hardening and isolation requirements
- `SRD-TEE-xxx`: ARM TrustZone, OP-TEE, and fTPM requirements
- `SRD-STOR-xxx`: Storage integrity and immutable filesystem requirements
- `SRD-MEAS-xxx`: Runtime measurement (IMA) and Remote Attestation requirements
- `SRD-HSM-xxx`: Key hierarchy, HSM (SoftHSMv2), and Zero-Plaintext requirements
- `SRD-COMM-xxx`: Secure World client mTLS communication requirements
- `SRD-PQC-xxx`: Post-Quantum Cryptography (PQC) & hybrid key exchange / dual signing requirements
- `SRD-SAFE-xxx`: Functional safety & Secure World fail-safe emergency brake (Kill-Switch) requirements
- `SRD-OTA-xxx`: Secure A/B dual-slot OTA & eMMC RPMB anti-rollback requirements
- `SRD-HIL-xxx`: Physical Hardware HIL (Hardware-in-the-Loop) Automated Testing & Relay Control requirements
- `SRD-RED-xxx`: Red Team Exploitable Misconfiguration Lab & Security Regression Detection requirements
- `SRD-MEM-xxx`: C/C++ Memory Safety Vulnerabilities (Heap UAF, Stack Overflow, Double Free) Defense requirements
- `SRD-CRYP-xxx`: Cryptographic Misuse (ECB Mode, Nonce Reuse, Timing Attacks) Detection & Defense requirements
- `SRD-ENV-xxx`: DevContainer and CI/CD reproducible environment requirements

---

## 2. Detailed Security Requirements

### 2.1. Boot Chain & Secure Boot (`SRD-BOOT`)

| ID | Title | Priority | Specification | Acceptance Criteria | Test Target |
| :---: | :--- | :---: | :--- | :--- | :---: |
| **SRD-BOOT-001** | Root of Trust Verification Chain | **MUST** | Sequential cryptographic signature validation from immutable BootROM to TF-A, OP-TEE, and Linux kernel. | Boot instantly halts upon unverified or tampered binary load. | `tests/test_boot_optee.py`, `tests/test_secureboot_chain.py` |
| **SRD-BOOT-002** | Secure World / Normal World Isolation | **MUST** | Hardware memory and register isolation via ARM TrustZone (EL3, S-EL1 vs NS-EL1). | Direct access from Normal World into TrustZone DRAM triggers SError/Abort. | `tests/test_boot_optee.py` |
| **SRD-BOOT-003** | Anti-Rollback Protection | **SHOULD** | Monotonic counters or security versions verify firmware to prevent downgrade attacks. | Flashing lower security version is rejected at loader stage. | Simulation test |
| **SRD-BOOT-004** | NVIDIA Tegra PKC Secure Boot Container Verification | **MUST** | Validates SoC on-chip fuses (`PKC_HASH`) and 512-byte `NVD1` authenticated container header. Verifies SoftHSM RSA-3072 signature and fuse hash match. | 1-byte payload modification or mismatched fuse immediately terminates boot (`SECURE_BOOT_VIOLATION`). | `tests/test_secureboot_chain.py` |
| **SRD-BOOT-005** | TrustZone Cold Boot Integrated Sequence | **MUST** | Sequential cold boot coordination: PFLASH0 (`flash0.bin`) -> TF-A BL1/BL2/BL31 -> OP-TEE OS (Early fTPM TA) -> Linux Kernel (PSCI v1.1). | Confirmed UART1 OP-TEE fTPM initialization and UART0 Linux `/dev/tee0`, `/dev/tpmrm0` device bindings. | `tests/test_secureboot_chain.py` |

---

### 2.2. Kernel Hardening (`SRD-KERN`)

| ID | Title | Priority | Specification | Acceptance Criteria | Test Target |
| :---: | :--- | :---: | :--- | :--- | :---: |
| **SRD-KERN-001** | KSPP Defense Baseline | **MUST** | Enforces KASLR, stack protection (`CONFIG_STACKPROTECTOR_STRONG`), and strict W^X executable memory. | Kernel `.config` validated and runtime `/sys/kernel/security` checked. | `tests/test_boot_optee.py` |
| **SRD-KERN-002** | Mandatory Kernel Module Signing | **MUST** | All dynamically loaded `.ko` modules must be cryptographically signed (`CONFIG_MODULE_SIG_FORCE=y`). | Loading unsigned module fails with `-EKEYREJECTED`. | `tests/test_boot_optee.py` |
| **SRD-KERN-003** | Dual-Target Compatibility | **MUST** | Shared base security baseline (`security_hardening.config`) between physical Jetson and QEMU. | `merge_config.sh` produces identical security policy for board and emulator. | Build check |

---

### 2.3. ARM TrustZone & OP-TEE / fTPM (`SRD-TEE`)

| ID | Title | Priority | Specification | Acceptance Criteria | Test Target |
| :---: | :--- | :---: | :--- | :--- | :---: |
| **SRD-TEE-001** | OP-TEE OS Integration | **MUST** | Executes OP-TEE in S-EL1, exposing standard TEE SMC interfaces to Linux. | `/dev/tee0` recognized and `tee-supplicant` daemon runs cleanly. | `tests/test_boot_optee.py` |
| **SRD-TEE-002** | fTPM 2.0 TA Implementation | **MUST** | Operates Microsoft Reference (`ms-tpm-20-ref`) fTPM TA, exposing `/dev/tpmrm0` to Linux. | `/dev/tpmrm0` created and `tpm2_getcap` query succeeds. | `tests/test_ftpm_ima.py` |
| **SRD-TEE-003** | Virtual RPMB Persistent Storage | **MUST** | Encrypted NVRAM and secure storage states persist across reboots via virtual eMMC RPMB partition. | fTPM NV indices and PCR values preserved across QEMU reboots. | `tests/test_ftpm_ima.py` |
| **SRD-TEE-004** | OP-TEE PKCS#11 TA Support | **MUST** | Integrates `CFG_PKCS11_TA=y` for hardware-isolated cryptographic operations and `libckteec.so` client. | `pkcs11-tool --module /usr/lib/libckteec.so -L` lists token slots. | `tests/test_boot_optee.py` |

---

### 2.4. Storage Integrity & Immutable Filesystem (`SRD-STOR`)

| ID | Title | Priority | Specification | Acceptance Criteria | Test Target |
| :---: | :--- | :---: | :--- | :--- | :---: |
| **SRD-STOR-001** | Read-Only EROFS Rootfs | **MUST** | Read-only compressed EROFS root filesystem prevents runtime file tampering. | Root partition mounted read-only; arbitrary write attempts denied. | `tests/test_ftpm_ima.py` |
| **SRD-STOR-002** | dm-verity Block Integrity | **MUST** | Cryptographic hash tree verifies 4KB block integrity on demand upon each read access. | Modifying single disk byte causes immediate kernel I/O error and block denial. | `tests/test_ftpm_ima.py` |
| **SRD-STOR-003** | Root Hash Cryptographic Signing | **MUST** | Merkle tree Root Hash signed offline; Initramfs verifies signature against built-in X.509 cert. | Invalid root hash or signature causes immediate kernel panic / boot halt. | `tests/test_ftpm_ima.py` |
| **SRD-STOR-004** | Dual-Profile Rootfs & OverlayFS Handoff | **MUST** | Supports both fast CI verification (`--minimal`) and official L4T Ubuntu 24.04 Rootfs + OverlayFS (`--ubuntu`, read-only dm-verity `lowerdir` + writable `upperdir` with `switch_root`). | Booting `--ubuntu` verifies dm-verity, mounts OverlayFS, and pivots into Ubuntu 24.04 userspace (`dpkg`/`bash`). | `tests/test_secureboot_chain.py` |

---

### 2.5. Runtime Measurement & Remote Attestation (`SRD-MEAS`)

| ID | Title | Priority | Specification | Acceptance Criteria | Test Target |
| :---: | :--- | :---: | :--- | :--- | :---: |
| **SRD-MEAS-001** | Kernel IMA Subsystem | **MUST** | Measures executable binaries and dynamic libraries into fTPM PCR 10 upon execution. | Execution logs recorded in `/sys/kernel/security/ima/` and PCR 10 extends. | `tests/test_ftpm_ima.py` |
| **SRD-MEAS-002** | Remote Attestation Packaging | **MUST** | Collects fTPM AK quotes and IMA logs into signed reports for remote verifier validation. | Quote generated by `apps/attestation_agent` validates on remote verifier. | `tests/test_secure_mtls.py` |

---

### 2.6. Key Management & HSM (`SRD-HSM`)

| ID | Title | Priority | Specification | Acceptance Criteria | Test Target |
| :---: | :--- | :---: | :--- | :--- | :---: |
| **SRD-HSM-001** | Zero-Plaintext Key Policy | **MUST** | Strict prohibition of plaintext private keys (`.pem`, `.key`) in repository commits. | Git history checks and CI security audit passes. | CI pipeline |
| **SRD-HSM-002** | SoftHSMv2 PKCS#11 Build Pipeline | **MUST** | Build and release signing keys generated in SoftHSMv2 and accessed via RFC 7512 URIs. | Token key creation and `pkcs11:` URI signing verified. | `keys_hsm/setup_softhsm.sh` |
| **SRD-HSM-003** | Transparent Hardware HSM Migration | **SHOULD** | Follows PKCS#11 standard, enabling physical HSM migration via environment variables. | Replacing module path and URI preserves full signing toolchain compatibility. | Unit test |

---

### 2.7. Secure World Communication (`SRD-COMM`)

| ID | Title | Priority | Specification | Acceptance Criteria | Test Target |
| :---: | :--- | :---: | :--- | :--- | :---: |
| **SRD-COMM-001** | Isolated Client Private Key | **MUST** | Robot mTLS client private key never stored on Normal World disk; sealed in OP-TEE TA. | No client private key file present in Linux filesystem. | `tests/test_secure_mtls.py` |
| **SRD-COMM-002** | OpenSSL 3.x Provider Integration | **MUST** | mTLS client utilizes `pkcs11-provider` to delegate TLS handshake signatures to Secure World. | TLS 1.3 mTLS connection succeeds with Secure SRAM signing delegation. | `tests/test_secure_mtls.py` |

---

### 2.9. Post-Quantum Cryptography & Hybrid Security (`SRD-PQC`)

| ID | Title | Priority | Specification | Acceptance Criteria | Test Target |
| :---: | :--- | :---: | :--- | :--- | :---: |
| **SRD-PQC-001** | Hybrid Quantum-Safe TLS 1.3 Key Exchange | **MUST** | Robot-Cloud mTLS implements hybrid key encapsulation combining classical ECDH (X25519) and lattice-based KEM (ML-KEM-768 / Kyber768) to neutralize HNDL attacks. | Eavesdropped sessions cannot be decrypted even if classical ECDH private key is compromised. | `tests/test_attack_scenarios.py` (`ATK-11`), `tests/test_secure_mtls.py` |
| **SRD-PQC-002** | Dual-Verification Firmware & Storage Signing | **MUST** | dm-verity Roothash and kernel modules require dual cryptographic authorization: classical RSA-3072 + post-quantum ML-DSA-65 (Dilithium3). | Any corruption or omission of either classical or PQC signature causes immediate mount/insmod denial. | `tests/test_attack_scenarios.py`, `keys_hsm/sign_helper.sh` |
| **SRD-PQC-003** | Post-Quantum Runtime Attestation | **SHOULD** | Encapsulate fTPM PCR 10 logs and quote structures with post-quantum signature schemes for binding to cloud verifier. | Verifier validates PQC-signed attestation bundle successfully. | `tests/test_secure_mtls.py` |

---

### 2.10. Functional Safety & Emergency Kill-Switch (`SRD-SAFE`)

| ID | Title | Priority | Specification | Acceptance Criteria | Test Target |
| :---: | :--- | :---: | :--- | :--- | :--- :|
| **SRD-SAFE-001** | Secure World Physical Motor Relay Isolation | **MUST** | Actuator power relay (GPIO / PWM enable) controlled strictly from OP-TEE Trusted Application (`safety_killswitch_ta`) over Secure GPIO/FIQ lines, isolated from Normal World Linux. | Normal World root user cannot restore motor power through `/dev/mem` or sysfs manipulation. | `tests/test_attack_scenarios.py` (`ATK-12`) |
| **SRD-SAFE-002** | Hardware Secure Watchdog Fail-Safe Trigger | **MUST** | If Normal World fails to refresh watchdog heartbeats due to fTPM faults, IMA mismatches, or rootkit kernel hangs, Secure Watchdog triggers immediate Safe Torque-Off. | Watchdog timeout (200ms) triggers Secure World FIQ interrupt and halts motor relay unconditionally. | `tests/test_attack_scenarios.py` (`ATK-12`) |
| **SRD-SAFE-003** | Cryptographically Signed Cloud E-Stop | **MUST** | Fleet management center can issue signed emergency stop commands verified inside OP-TEE using pinned CA and nonces, triggering physical motor cutoff and core freeze (PSCI). | Unsigned or tampered E-Stop commands rejected; valid E-Stop cuts actuator power within 50ms. | `tests/test_attack_scenarios.py` (`ATK-12`) |

---

### 2.11. Secure A/B Dual-Slot OTA & Anti-Rollback (`SRD-OTA`)

| ID | Title | Priority | Specification | Acceptance Criteria | Test Target |
| :---: | :--- | :---: | :--- | :--- | :--- :|
| **SRD-OTA-001** | Hitless A/B Partition Updating & Fallback | **MUST** | Partition storage into Slot A and Slot B; deploy new images to the inactive slot, and automatically fall back to the last-known-good slot upon boot failure (dm-verity error or bootloop). | 3 consecutive failed boot attempts on corrupted new slot trigger automatic rollback to prior slot. | `tests/test_attack_scenarios.py` (`ATK-13`) |
| **SRD-OTA-002** | eMMC RPMB Monotonic Anti-Rollback Enforcement | **MUST** | Validate Security Version Number (SVN) against monotonic counter in OP-TEE RPMB secure storage; reject installation of vulnerable firmware downgrades. | Lower SVN updates rejected immediately with `ROLLBACK_DETECTED` prior to flash writing. | `tests/test_attack_scenarios.py` (`ATK-13`) |
| **SRD-OTA-003** | Dual-Signed Cryptographic OTA Verification | **MUST** | OTA bundles must contain dual signatures (RSA-3072 + ML-DSA-65); verify package integrity and metadata via TEE helper prior to staging. | 1-byte alteration or omitted signature causes immediate verification failure and extraction rejection. | `tests/test_attack_scenarios.py` (`ATK-13`) |

---

### 2.12. Physical Hardware HIL Automated Testing & Relay Control (`SRD-HIL`)

| ID | Title | Priority | Specification | Acceptance Criteria | Test Target |
| :---: | :--- | :---: | :--- | :--- | :--- :|
| **SRD-HIL-001** | USB Relay Automated Power & Force Recovery Sequencing | **MUST** | CI Self-hosted Runner controls multi-channel USB relays (Power, Recovery, Reset) to fully automate power cycling, Force Recovery entry, and rebooting without manual intervention. | HIL runner command automatically drives board into APX recovery mode (0955:7023/7223) and performs clean cold power transitions. | `tests/test_hil_automation.py` |
| **SRD-HIL-002** | UART Serial Console Streaming & Boot Checkpoint Assertion | **MUST** | Real-time stream capture over FTDI/CH340 serial UART (115200 bps) with regex assertions across BootROM, TF-A, OP-TEE, and kernel dmesg security stages. | CI fails immediately if required checkpoints (`Secure Boot: Enabled`, `fTPM 2.0 probed`, `dm-verity verified`) are absent within timeout. | `tests/test_hil_automation.py` |
| **SRD-HIL-003** | CI/CD QEMU Virtual & HIL Physical Test Matrix Partitioning | **MUST** | Matrix partitioning between QEMU virtual verification (`qemu-virtual`) and hardware testbed (`hil-physical-orin`) in GitHub Actions, ensuring deterministic pipeline pass regardless of board availability. | Self-hosted runner tag-based hardware detection with automated virtual simulation fallback. | `.github/workflows/ci_security_verify.yml` |

---

### 2.13. Red Team Exploitable Misconfiguration Lab (`SRD-RED`)

| ID | Title | Priority | Specification | Acceptance Criteria | Test Target |
| :---: | :--- | :---: | :--- | :--- | :--- :|
| **SRD-RED-001** | Open eFuse Security Mode Detection (AUTH-01) | **MUST** | Reproduce arbitrary unsigned/tampered kernel execution when `SecurityMode=0` (Open) is left unburned, and verify hardware hardening. | Tampered kernel boots under vulnerable mode; rejected with `SECURE_BOOT_VIOLATION` under hardened mode. | `tests/test_misconfigurations.py` |
| **SRD-RED-002** | Disabled Module Signature Enforcement (EXEC-01) | **MUST** | Reproduce Ring 0 rootkit injection when `CONFIG_MODULE_SIG_FORCE=n` or `module.sig_enforce=0` is set, and verify forced signing. | Unsigned `.ko` loads cleanly under vulnerable mode; rejected with `-EKEYREJECTED` under hardened mode. | `tests/test_misconfigurations.py` |
| **SRD-RED-003** | dm-verity Ignore Corruption Exploitation (CONF-01) | **MUST** | Reproduce backdoor execution without I/O error when `ignore_corruption` kernel parameter is active on tampered rootfs blocks. | Corrupted binary executes under vulnerable mode; triggers immediate `EIO` and kernel panic under hardened mode. | `tests/test_misconfigurations.py` |
| **SRD-RED-004** | fTPM Delayed Init & Measurement Bypass (RACE-01) | **MUST** | Reproduce `ima: No TPM chip found` bypass when fTPM registers late, allowing stealth binary execution without PCR 10 extension. | Unmeasured binary executes under vulnerable mode; real-time PCR 10 chaining enforced under hardened early init. | `tests/test_misconfigurations.py` |
| **SRD-RED-005** | Plaintext Key Disk Caching Leakage (KEYS-01) | **MUST** | Reproduce credential extraction and rogue fleet impersonation when `.key`/`.pem` files are cached in `/tmp` or `.env`. | Plaintext key exfiltrated under vulnerable mode; verified zero keys on disk under hardened PKCS#11 isolation. | `tests/test_misconfigurations.py` |
| **SRD-RED-006** | Disabled TLS Certificate Validation (NETW-01) | **MUST** | Reproduce MITM motion command injection when mTLS client enables `InsecureSkipVerify` to bypass CA validation errors. | Untrusted rogue proxy accepted under vulnerable mode; rejected with CA verification error under hardened mode. | `tests/test_misconfigurations.py` |
| **SRD-RED-007** | Linux sysfs Actuator Relay Exposure (SAFE-01) | **MUST** | Reproduce motor runaway override when actuator power relays are exposed in Linux `/sys/class/gpio` instead of Secure World. | Relay overridden to stay ON under vulnerable mode; immune to Linux manipulation under TrustZone Secure GPIO. | `tests/test_misconfigurations.py` |
| **SRD-RED-008** | OTA Security Version (SVN) Omission (ROLL-01) | **MUST** | Reproduce vulnerability downgrade when OTA updater only verifies vendor signature without validating hardware monotonic SVN. | Vulnerable v1.0 flash succeeds under vulnerable mode; rejected with `ROLLBACK_DETECTED` under eMMC RPMB SVN. | `tests/test_misconfigurations.py` |

---

### 2.14. C/C++ Memory Safety Defenses (`SRD-MEM`)

| ID | Title | Priority | Specification | Acceptance Criteria | Test Target |
| :---: | :--- | :---: | :--- | :--- | :--- :|
| **SRD-MEM-001** | Heap Use-After-Free (UAF) Defense | **MUST** | Block function pointer hijacking resulting from referencing deallocated telemetry and actuator packets. | KSPP heap poisoning (`init_on_free=1`), SLAB freelist randomization, and pointer checks neutralize control hijack. | `tests/test_memory_crypto_exploits.py` |
| **SRD-MEM-002** | Stack Buffer Overflow & ROP Defense | **MUST** | Detect and abort attempts to overwrite stack return addresses via oversized network/CAN packet payloads. | Compiler stack canaries (`-fstack-protector-strong`) and W^X memory trigger immediate `SIGABRT` crash termination. | `tests/test_memory_crypto_exploits.py` |
| **SRD-MEM-003** | Heap Double Free & Corruption Defense | **MUST** | Catch heap metadata corruption caused by redundant `free()` invocations on identical heap chunks. | Allocator integrity guards trap double free attempts with immediate `SIGSEGV`/Abort. | `tests/test_memory_crypto_exploits.py` |

---

### 2.15. Cryptographic Misuse & Flaw Detection (`SRD-CRYP`)

| ID | Title | Priority | Specification | Acceptance Criteria | Test Target |
| :---: | :--- | :---: | :--- | :--- | :--- :|
| **SRD-CRYP-001** | AES-ECB Pattern Leakage Detection | **MUST** | Strictly prohibit Electronic Codebook (ECB) cipher modes in camera/LiDAR telemetry where plaintext patterns leak into ciphertext. | Demonstrate ECB entropy flaws; enforce AES-256-GCM AEAD for unified confidentiality and authentication. | `tests/test_memory_crypto_exploits.py` |
| **SRD-CRYP-002** | AES-GCM Static Nonce Reuse Defense | **MUST** | Prevent Keystream recovery and GHASH authentication key forgery caused by repeated 96-bit IVs under identical keys. | Cryptographic engine rejects duplicate nonces (`NONCE_REUSED_ERROR`) and enforces hardware monotonic TRNG IVs. | `tests/test_memory_crypto_exploits.py` |
| **SRD-CRYP-003** | Constant-Time MAC Verification & Timing Defense | **MUST** | Prevent side-channel key exfiltration caused by short-circuiting byte comparisons (`memcmp`) on authentication tags. | Enforce constant-time comparison (`hmac.compare_digest` / `CRYPTO_memcmp`) to eliminate timing variance. | `tests/test_memory_crypto_exploits.py` |

---

### 2.16. Build & Verification Environment (`SRD-ENV`)

| ID | Title | Priority | Specification | Acceptance Criteria | Test Target |
| :---: | :--- | :---: | :--- | :--- | :---: |
| **SRD-ENV-001** | Unified DevContainer & CI | **MUST** | Shared Dockerfile and Compose setup between local development and CI pipelines. | 100% reproducible build results between local container and GitHub Actions. | DevContainer & CI |
| **SRD-ENV-002** | Persistent Volume Caching | **MUST** | Sources, downloads, ccache, and SoftHSM tokens preserved on host volumes. | Host volume mounts verified; 2nd-run builds show immediate cache hits. | Build check |