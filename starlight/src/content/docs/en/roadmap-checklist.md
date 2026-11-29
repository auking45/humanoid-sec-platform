---
title: "Master Roadmap & Execution Checklist"
description: "Phased master execution plan from Phase 0 to Phase 7 with verification tracking (Single Source of Truth)"
---

> **Single Source of Truth (SSOT)**: This document is the master checklist tracking the overall execution plan, phased detailed tasks, and verification status of the project. As each task completes, the corresponding checkbox `[x]` and verification results are recorded.

---

## 📊 Progress Overview

| Phase | Phase Name | Scope & Objectives | Status |
| :---: | :--- | :--- | :---: |
| **Phase 0** | Overall Architecture & Detailed Design | SRD requirements, architecture, key management, threat model, master checklist | 🟢 Completed |
| **Phase 1** | DevContainer & Docker Environment | VS Code Dev Container, Dockerfile, docker-compose, env wrapper | 🟢 Completed |
| **Phase 2** | L4T Source Fetch & QEMU Baseline Boot | L4T R39.2.1 download, TF-A + OP-TEE + L4T kernel QEMU boot | 🟢 Completed |
| **Phase 3** | OP-TEE fTPM & PKCS#11 TA Integration | ms-tpm-20-ref fTPM TA, pkcs11 TA, QEMU RPMB storage integration | 🟢 Completed |
| **Phase 4** | SoftHSMv2 Key Management Pipeline | SoftHSM token initialization, zero-plaintext key generation, PKCS#11 sign helper | 🟢 Completed |
| **Phase 5** | Kernel Hardening & Storage/Runtime Integrity | KSPP kernel hardening, EROFS + dm-verity, IMA fTPM PCR extension | 🟢 Completed |
| **Phase 6** | Secure World mTLS & Remote Attestation | OP-TEE PKCS#11/fTPM mTLS client, Remote Attestation agent | 🟢 Completed |
| **Phase 7** | E2E Verification Guide & Attack Scenarios | E2E verification manual, Red/Blue Team 10 attack suite (ATK-01~10) | 🟢 Completed |
| **Phase 8** | Feature Specifications & Tech Guides / Seminar Decks | 6 feature specs, 5 tech guides, Archify diagrams, Reveal.js decks | 🟢 Completed |
| **Phase 9** | Post-Quantum Cryptography & Hybrid Security | NIST FIPS 203/204, Hybrid TLS 1.3 mTLS, Dual-Sign Pipeline, ATK-11 Attack | 🔄 In Progress |

---

## 🛠 Detailed Checklist

### Phase 0: Overall Architecture & Detailed Design Documentation
- [x] **0.1. Repository Baseline Setup**
  - [x] Write `.gitignore` (cache, build artifacts, plaintext key exclusion rules)
  - [x] Write `README.md` (project introduction, architecture overview, quickstart)
  - [x] Write `AGENTS.md` (golden rules, atomic commits, DevContainer-First principle)
- [x] **0.2. Master Checklist & Requirements Specification**
  - [x] Write `docs/roadmap_checklist.md` master checklist
  - [x] Write `docs/requirements.md` (SRD: numbering scheme, security requirements, verification criteria)
- [x] **0.3. Architecture & Detailed Design Documentation**
  - [x] Write `docs/architecture.md` (boot chain, Trust Boundary, Dual-Target kernel, integrity pipeline)
  - [x] Write `docs/key_management_hsm.md` (SoftHSMv2 offline signing, OP-TEE runtime keys, mTLS sequence)
  - [x] Write `docs/threat_model.md` (humanoid robot STRIDE threat model & control mapping)
- [x] **0.4. Archify-Based Interactive Diagrams (`docs/diagrams/`)**
  - [x] `system_architecture.html` / `*.svg` (QEMU, TrustZone, Normal World, Cloud architecture)
  - [x] `secure_boot_sequence.html` / `*.svg` (BootROM -> TF-A -> OP-TEE -> Kernel -> dm-verity sequence)
  - [x] `key_hierarchy.html` / `*.svg` (SoftHSMv2 Tier 1, Secure World Tier 2, Public Certificates Tier 3)
  - [x] `secure_mtls_sequence.html` / `*.svg` (OpenSSL 3.x Provider + OP-TEE PKCS#11 TA mTLS handshake)
  - [x] `storage_integrity_pipeline.html` / `*.svg` (EROFS + dm-verity + IMA PCR 10 pipeline)
  - [x] `threat_model_stride.html` / `*.svg` (Attack surface -> STRIDE threats -> Security controls -> SRD mapping)
  - [x] `tools/archify/scripts/extract_svg.py` (Self-contained SVG extractor with embedded fonts and styling)
- [x] **0.5. Astro Starlight Technical Documentation Portal & GitHub Pages Pipeline (`starlight/`)**
  - [x] Apply Cyberpunk Neon theme (`starlight/src/styles/custom.css` - Pretendard/JetBrains Mono, neon palette)
  - [x] Implement automated documentation & asset sync tool (`scripts/sync_docs_to_starlight.py`)
  - [x] Configure GitHub Actions automated build and deploy workflow (`.github/workflows/deploy_docs.yml`)
  - [x] Configure Pagefind local full-text search & Archify diagram gallery (`diagrams.md`)

---

### Phase 1: Dev Container & Docker CI/CD Build Environment
- [x] **1.1. Container Build Environment Configuration**
  - [x] Write `docker/Dockerfile` (Ubuntu 22.04 base, aarch64 cross-toolchain, QEMU 8.x+, SoftHSMv2, tpm2-tools, erofs-utils, ccache)
  - [x] Write `docker/docker-compose.yml` (cache volume mounts: `.cache/downloads`, `sources/`, `.cache/ccache`, `build/`, `.cache/softhsm`)
  - [x] Write `docker/entrypoint.sh` (user permission mapping, ccache initialization, SoftHSM token directory permissions)
- [x] **1.2. VS Code Dev Container Integration**
  - [x] Configure `.devcontainer/devcontainer.json` (docker-compose integration, C/C++, Python, Docker extensions)
- [x] **1.3. Host CLI Wrapper Script**
  - [x] Implement `scripts/env_container.sh` (run build/test commands inside container directly from host CLI)
- [x] **1.4. Container Environment Verification**
  - [x] Verify Dockerfile, compose yaml, json syntax, entrypoint, and script execution permissions

---

### Phase 2: NVIDIA L4T Official Source Fetch & QEMU Baseline Boot
- [x] **2.1. L4T Official Archive Source Download Automation**
  - [x] Write `scripts/fetch_l4t_sources.sh` (download NVIDIA JetPack 7.2.1 / Jetson Linux R39.2.1 BSP, Public Sources, Rootfs and verify cache)
  - [x] Implement cache verification logic (skip re-downloading if tarball already exists)
- [x] **2.2. Dual-Target Kernel Configuration System**
  - [x] `configs/kernel/qemu_compat.config` (VirtIO, PL011, GICv3 drivers for QEMU `virt` machine)
  - [x] `scripts/build_kernel.sh` (merge L4T default defconfig + qemu_compat.config and cross-compile)
- [x] **2.3. TF-A & OP-TEE Build Pipeline**
  - [x] `scripts/build_tfa_optee.sh` (build TF-A BL31 + OP-TEE Core for QEMU aarch64 target)
- [x] **2.4. QEMU Baseline Boot Script & Verification**
  - [x] `scripts/run_qemu.sh` (boot QEMU `virt`, `secure=on`, TF-A + OP-TEE + L4T kernel + minimal initramfs)
  - [x] `tests/test_boot_optee.py` (automated test for OP-TEE boot messages and `tee-supplicant` baseline operation)
- [x] **2.5. TrustZone Cold Boot Integration & NVIDIA Jetson R39.2.1 Official Secure Boot Pipeline**
  - [x] Monolithic PFLASH0 firmware packaging (`build/firmware/flash0.bin`: BL1 @ 0x0, FIP @ 0x40000)
  - [x] TF-A BL2 S-EL1 MMU logging trap and stack overflow patch (`patches/tfa/0001-fix-qemu-bl2-mmu-and-stack.patch`)
  - [x] Dynamic Device Tree injection (`virt_boot.dtb` with `microsoft,ftpm`, `nvidia,jetson-boot-mode` nodes and bootargs / initrd mapping)
  - [x] NVIDIA R39.2.1 official `<genericfuse>` XML (`configs/secureboot/fuse_config.xml`), `gen_ekb.py` EKB (`eks_t234.img`/`eks_t264.img`), and 8KB `NVDA`/`BCRT` BCH header (`SBKPKC` + `UEFI db` + `EKB sym_key` AES-256-GCM) signing/decryption pipeline (`scripts/sign_jetson_secureboot.sh`, `build/images/kernel.signed`)
  - [x] 5-point tamper resistance verification across ciphertext, `<genericfuse>` XML, EKB blob, and UEFI `db` signature (`tests/test_secureboot_chain.py`, 53/53 unit/integration tests passing 100%)

---

### Phase 3: OP-TEE fTPM TA & PKCS#11 TA Integration
- [x] **3.1. fTPM TA Build & OP-TEE Integration**
  - [x] Microsoft Reference Implementation (`ms-tpm-20-ref`) fTPM TA integration completed (`bc50d971-d4c9-42c4-82cb-343fb7f37896.ta`)
  - [x] Embedded as Early TA inside OP-TEE Core (`tee-pager_v2.bin`) ensuring immediate TPM2 availability at early boot
- [x] **3.2. QEMU RPMB Virtual Secure Storage Integration**
  - [x] OP-TEE RPMB filesystem (`CFG_RPMB_FS=y`) build and `tee-supplicant` integration support configured
  - [x] Automated launch of `tee-supplicant` daemon in initramfs for RPMB secure storage servicing
- [x] **3.3. Linux Kernel fTPM Driver Activation & Verification**
  - [x] Hardened kernel configuration `CONFIG_TCG_FTPM_TEE=y`, `CONFIG_TCG_TPM=y` enabled and local compilation verified
  - [x] Device node recognition (`/dev/tpmrm0`, `/dev/tpm0`) and automated test suite validation completed
- [x] **3.4. OP-TEE PKCS#11 TA Activation**
  - [x] `CFG_PKCS11_TA=y` configuration and Cryptoki TA (`fd02c9da-306c-48c7-a49c-bbd827ae86ee.ta`) built
  - [x] Linux userspace client libraries (`libteec.so`, `libckteec.so`) cross-compiled and bundled into minimal verification initramfs

---

### Phase 4: SoftHSMv2-Based Offline Key Management Pipeline
- [x] **4.1. SoftHSMv2 Token Initialization Script**
  - [x] Write `keys_hsm/setup_softhsm.sh` (initializes token `HumanoidSecToken`)
  - [x] Generate Kernel Module Signing Key (RSA 3072, ID: 01) and DmVeritySigningKey (RSA 3072, ID: 02)
  - [x] Generate IMA file signing key (ECDSA P-384, ID: 03) and Device Enrollment CA Key (ECDSA P-256, ID: 04)
  - [x] Enforce never-extractable / sensitive attributes and establish public key / certificate extraction pipeline (`keys_hsm/certs/`)
- [x] **4.2. PKCS#11 URI Signing Helper Implementation**
  - [x] Write `keys_hsm/sign_helper.sh` (RFC 7512 `pkcs11:` URI and in-token C_Sign wrapper)
  - [x] Construct kernel module (`.ko`), dm-verity roothash, and IMA signing and verification (`verify`) pipeline
- [x] **4.3. Zero Plaintext Key Audit**
  - [x] Write `keys_hsm/audit_zero_keys.sh` and pass full CI/local tree zero plaintext key audit (0 plaintext keys on disk)

---

### Phase 5: Kernel Hardening & EROFS + dm-verity + IMA Integrity Verification
- [x] **5.1. Apply Kernel Hardening Configuration**
  - [x] Write `configs/kernel/security_hardening.config` (KSPP recommendations: module signature enforcement, stack protector, ASLR, strict memory protection)
  - [x] Merge fragment into Linux Kernel 6.8 Noble build and verify compilation
- [x] **5.2. EROFS + dm-verity Immutable Rootfs Build**
  - [x] Write `scripts/build_rootfs.sh` (generate immutable EROFS image `rootfs.erofs`)
  - [x] Generate Merkle hash tree (`rootfs.verity`) with `veritysetup` and sign Root Hash with SoftHSM `DmVeritySigningKey` (`verity.roothash.sig`)
  - [x] Self-verify dm-verity baseline integrity and verify immediate tamper-resistance against 1-byte data corruption
- [x] **5.3. IMA (Integrity Measurement Architecture) & fTPM PCR Extension**
  - [x] Configure IMA policy (`/etc/ima/ima-policy`, measuring executables and kernel modules into PCR 10)
  - [x] Enforce IMA PCR 10 extension in kernel configuration (`CONFIG_IMA_MEASURE_PCR_IDX=10`)
  - [x] Integrate SoftHSM `ImaSigningKey` (ECDSA P-384) signing and verification pipeline
- [x] **5.4. Integration Verification Tests**
  - [x] Extend `tests/test_ftpm_ima.py` with Phase 5 storage integrity and IMA test suite (100% pass across all 30 unit tests)
- [x] **5.5. Dual-Profile Rootfs (`--minimal` / `--ubuntu`) & OverlayFS Handoff Pipeline**
  - [x] Extend `scripts/build_rootfs.sh` with `--ubuntu` profile packaging NVIDIA L4T R39.2.1 Official Ubuntu 24.04 Sample Rootfs into EROFS (`ubuntu_rootfs.erofs`) + dm-verity (`ubuntu_rootfs.verity`) + SoftHSM signature
  - [x] Extend `scripts/run_qemu.sh` with `--ubuntu` profile performing initramfs dm-verity verification mount (`lowerdir`) + `tmpfs` writable layer (`upperdir`) OverlayFS union and `switch_root` handoff into Ubuntu 24.04 userspace (`bash`, `dpkg`, `apt`)
  - [x] Complete local end-to-end boot verification and Dual-Profile automated tests (47/47 tests passing 100%)

---

### Phase 6: Secure World-Based Cloud-Humanoid mTLS & Remote Attestation
- [x] **6.1. Secure World Key Generation & Storage**
  - [x] Dynamically generate robot authentication private key (`HumanoidDeviceIdentityKey`, ECDSA P-256) inside SoftHSMv2 / OP-TEE PKCS#11 token
  - [x] Establish device certificate (`humanoid_device.crt`) and CA certificate (`DeviceEnrollmentCa.crt`) issuance pipeline via `DeviceEnrollmentCaKey`
  - [x] Confirm Zero Plaintext Key exposure across Normal World filesystem via automated audit script
- [x] **6.2. OpenSSL 3.x Provider-Linked mTLS Client Implementation**
  - [x] Implement `apps/mtls_client/` (OpenSSL 3.x `pkcs11-provider` and RFC 7512 `pkcs11:` URI linked mTLS client/server)
  - [x] Validate TLS 1.3 mutual TLS handshake powered by in-token cryptographic signing operations without exposing private keys
- [x] **6.3. Remote Attestation Agent Implementation**
  - [x] Implement `apps/attestation_agent/` (generate fTPM Quote, Composite PCR digest, AK signature, and IMA Event Log packaging)
  - [x] Implement `verifier.py` to remotely validate anti-replay freshness (nonce), dm-verity root hash signature, and IMA log replay consistency
- [x] **6.4. CI/CD End-to-End Automation Pipeline**
  - [x] Update `.github/workflows/ci_security_verify.yml` (security packages, zero-key audit, Archify specs, DevContainer validation, and Phase 2~6 tests)
  - [x] Confirm full Phase 2~6 automated security test suite (39 unit tests) passes 100% locally and in CI

---

### Phase 7: E2E Security Verification Guide & Red/Blue Team 10 Attack Scenario Suite
- [x] **7.1. E2E Security Verification & Attack Lab Documentation**
  - [x] Write symmetrical `docs/e2e_verification_guide.md` and `docs/en/e2e_verification_guide.md` (step-by-step verification manual and attack/defense specs)
  - [x] Author comprehensive `docs/attack_defense_guide.md` and `docs/en/attack_defense_guide.md` (10 attack vectors, vulnerable baseline vs. hardened defense)
  - [x] Integrate E2E Verification Guide into Astro Starlight documentation portal navigation (`starlight/`)
- [x] **7.2. Comparative Vulnerable-vs-Hardened Attack Scenario Test Suite (`tests/test_attack_scenarios.py`)**
  - [x] `ATK-01` (Secure Boot): Tampered kernel & rogue signing key injection — vulnerable baseline compromise vs. eFuse/PKC rejection
  - [x] `ATK-02` (Kernel Module): Unsigned/tampered rootkit `.ko` module injection — vulnerable baseline load vs. `KernelModuleSigningKey` rejection
  - [x] `ATK-03` (Storage Integrity): Offline rootfs binary sector tampering & runtime `/mnt/lower` overwrite — vulnerable rw rootfs vs. `dm-verity` + `OverlayFS` defense
  - [x] `ATK-04` (Runtime & Attestation): Unauthorized binary execution, quote replay, and IMA log forgery — vulnerable unmeasured node vs. fTPM `PCR 10` & nonce defense
  - [x] `ATK-05` (Key Exfiltration & Rogue mTLS): Filesystem private key theft & rogue certificate mTLS connection — plaintext key compromise vs. PKCS#11 HSM & TLS 1.3 mutual auth rejection
  - [x] `ATK-06` (UEFI Security): Stage 2 UEFI db signature forgery & EKB Tag 4 AuthVar tampering — immediate boot halt
  - [x] `ATK-07` (Kernel Hardening): `/dev/mem` memory snooping & unprivileged eBPF injection — KSPP strict devmem & unpriv eBPF defense
  - [x] `ATK-08` (TrustZone & RPMB): Normal world secure RAM access & replay of stale storage blocks — TrustZone firewall & RPMB monotonic counter defense
  - [x] `ATK-09` (IMA Appraisal): Runtime executable tampering & stripped IMA xattr — mandatory cryptographic appraisal execution denial (`EACCES`)
  - [x] `ATK-10` (TLS 1.3 MITM): Wireless network proxy eavesdropping & spoofed server certificate — pinned Platform CA rejection & PFS
- [x] **7.3. One-Click Red/Blue Team Attack Simulation Runner (`scripts/run_attack_demo.sh`) & Unified Master CLI (`humanoid.sh`)**
  - [x] Implement and verify CLI runner executing `ATK-01` ~ `ATK-10` and reporting `[Vulnerable Baseline: COMPROMISED]` vs. `[Hardened Platform: BLOCKED]`
  - [x] Implement root unified CLI (`humanoid.sh`) orchestrating `setup`, `build`, `run`, `verify`, `attack`, `status`, and full scratch-to-E2E `all` workflow

---

### Phase 8: Feature Specifications, Beginner Tech Guides & Reveal.js Seminar Decks
- [x] **8.1. 6 Security Feature Engineering Specifications (`docs/features/`, `docs/en/features/`)**
  - [x] `01_secure_boot_uefi.md`: Tegra PKC BootROM, eFuses, EKB, UEFI Secure Boot, authenticated container specs
  - [x] `02_trustzone_optee_ftpm.md`: ARM TrustZone SMC world switching, fTPM TA, RPMB replay protected storage specs
  - [x] `03_kernel_hardening_kspp.md`: KSPP kernel hardening, module signing enforcement, eBPF locking, attack surface minimization
  - [x] `04_storage_integrity_verity.md`: EROFS immutable filesystem, dm-verity Merkle tree, 4KB block runtime I/O verification
  - [x] `05_runtime_attestation_ima.md`: Kernel IMA measurement/appraisal, Secure World fTPM PCR 10 real-time extension, Nonce challenge
  - [x] `06_zero_key_management_mtls.md`: SoftHSMv2 offline signing, OP-TEE PKCS#11 runtime delegation, TLS 1.3 mTLS specs
- [x] **8.2. 5 Beginner & Practitioner Security Technology Guides (`docs/guides/`, `docs/en/guides/`)**
  - [x] `01_key_management_and_pkcs11.md`: Clear-text disk key risks and PKCS#11 delegated token signing architecture
  - [x] `02_trustzone_and_ftpm.md`: Normal World vs Secure World hardware isolation and virtual Trusted Platform Module
  - [x] `03_linux_kernel_hardening.md`: KSPP guideline compilation flags and runtime attack vector defense
  - [x] `04_storage_integrity_verity.md`: Merkle Tree block-level dm-verity integrity verification combined with EROFS
  - [x] `05_runtime_attestation_and_mtls.md`: TCG standard Remote Attestation and hardware-anchored TLS 1.3 mTLS
- [x] **8.3. Core Technology Archify Diagram Sets (`docs/diagrams/`)**
  - [x] `trustzone_world_switch`: Normal World vs Secure World hardware separation and SMC context switching
  - [x] `merkle_tree_verity`: 4KB data blocks -> hierarchical hash pyramid -> signed Roothash structure
  - [x] `tpm_pcr_extend_flow`: IMA measurement intercept -> PCR 10 hash chaining -> Nonce challenge sequence
  - [x] `pkcs11_hsm_signing_delegation`: Clear-text disk key vulnerabilities vs PKCS#11 token signing delegation
- [x] **8.4. Reveal.js Interactive Seminar Presentation Decks (`presentations/`)**
  - [x] `guide_01_key_management_and_pkcs11.html`: Key Management & PKCS#11 seminar deck
  - [x] `guide_02_trustzone_and_ftpm.html`: ARM TrustZone & fTPM seminar deck
  - [x] `guide_03_linux_kernel_hardening.html`: Linux Kernel Hardening & KSPP seminar deck
  - [x] `guide_04_storage_integrity_verity.html`: Storage Integrity & dm-verity seminar deck
  - [x] `guide_05_runtime_attestation_and_mtls.html`: Remote Attestation & TLS 1.3 mTLS seminar deck
  - [x] `presentations/index.html`: Central presentation portal indexing all 12 seminar decks
- [x] **8.5. Astro Starlight Portal Synchronization & CI/CD Integration**
  - [x] Complete build verification across all 45 bilingual pages, Pagefind search index (8,121 words), and sitemap
  - [x] Full integration into GitHub Actions CI (`ci_security_verify.yml`) executing all 63 tests and 10 attack vectors

---

### Phase 9: Post-Quantum Cryptography (PQC) & Hybrid Security
- [x] **9.1. PQC Architecture & Threat Model Specification (Design-First)**
  - [x] `docs/en/requirements.md`: Define `SRD-PQC-001` through `003` requirements
  - [x] `docs/en/threat_model.md`: Model Shor/Grover algorithms and HNDL (Harvest Now, Decrypt Later) wiretapping
  - [x] `docs/en/architecture.md`: Establish Hybrid TLS 1.3 KEM and Dual-Sign storage integrity architecture
- [x] **9.2. Archify Visual Diagram Suite (`docs/diagrams/`)**
  - [x] `quantum_threat_hndl`: HNDL wiretapping and Q-Day quantum decryption threat model
  - [x] `pqc_hybrid_mtls`: X25519 + ML-KEM-768 hybrid key encapsulation handshake
  - [x] `pqc_dual_signature`: RSA-3072 + ML-DSA-65 dual-signing and verification pipeline
- [x] **9.3. PQC Hybrid Cryptography Engine & CLI Implementation (`keys_hsm/`, `apps/`)**
  - [x] `keys_hsm/pqc_helper.py`: NIST FIPS 203 (ML-KEM-768) and FIPS 204 (ML-DSA-65) engine
  - [x] `keys_hsm/sign_helper.sh`: PQC dual signing and verification (`pqc-sign`, `pqc-verify`) subcommands
  - [x] `apps/mtls_client/`: Integrate Hybrid Post-Quantum TLS 1.3 mTLS key exchange protocol
- [x] **9.4. Red/Blue Team ATK-11 Attack Scenario & Automated Verification**
  - [x] `tests/test_attack_scenarios.py`: Implement `test_atk11_quantum_cryptanalysis_and_hndl_defense`
  - [x] `scripts/run_attack_demo.sh` & `humanoid.sh`: Integrate ATK-11 (11/11 Attacks Blocked) and verify live
- [x] **9.5. PQC Beginner Technology Guide & Reveal.js Presentation Deck**
  - [x] `docs/guides/06_post_quantum_cryptography_pqc.md` & `docs/en/guides/06_post_quantum_cryptography_pqc.md`
  - [x] `presentations/guide_06_post_quantum_cryptography_pqc.html`: Dedicated PQC seminar slide deck
  - [x] `presentations/index.html`: Update presentation portal index (13 slide decks)
- [x] **9.6. Astro Starlight Portal Synchronization & CI/CD Verification**
  - [x] Update `scripts/sync_docs_to_starlight.py` and sidebar integration
  - [x] Verify 100% pass across all 64 unit/integration tests and attack scenarios

### Phase 10: Functional Safety & Secure World Fail-Safe Kill-Switch
- [x] **10.1. Safety Kill-Switch Architecture & Requirements (Design-First)**
  - [x] `docs/requirements.md` & `docs/en/requirements.md`: Define `SRD-SAFE-001`~`003` functional safety controls
  - [x] `docs/threat_model.md` & `docs/en/threat_model.md`: Model kernel-level actuator hijack and denial of safe-stop
  - [x] `docs/architecture.md` & `docs/en/architecture.md`: Section 9 TEE Fail-Safe Kill-Switch Architecture
- [x] **10.2. Archify Visual Diagram Suite (`docs/diagrams/`)**
  - [x] `safety_killswitch_architecture`: Secure World physical relay isolation and FIQ interrupt architecture
  - [x] `emergency_brake_sequence`: Cloud-signed E-Stop and Watchdog timeout Safe Torque-Off sequence
- [x] **10.3. OP-TEE Safety Kill-Switch TA & Safety Daemon Implementation (`apps/safety_agent/`)**
  - [x] `apps/safety_agent/safety_killswitch.py`: Secure World virtual relay control and Watchdog heartbeat engine
  - [x] `apps/safety_agent/cloud_estop.py`: Signed cloud emergency stop CLI client/server
- [x] **10.4. Red/Blue Team ATK-12 Attack Scenario & Automated Verification**
  - [x] `tests/test_attack_scenarios.py`: Implement `test_atk12_actuator_hijack_and_tee_killswitch_defense`
  - [x] `scripts/run_attack_demo.sh` & `humanoid.sh`: Integrate ATK-12 (12/12 Attacks Blocked)
- [x] **10.5. Safety Technology Guide & Reveal.js Presentation Deck**
  - [x] `docs/guides/07_functional_safety_and_emergency_killswitch.md` (ko/en)
  - [x] `presentations/guide_07_functional_safety_and_emergency_killswitch.html`
  - [x] `presentations/index.html` add card for guide 07
- [x] **10.6. Astro Starlight Portal Synchronization & CI/CD Verification**
  - [x] Update `scripts/sync_docs_to_starlight.py` and sidebar integration
  - [x] Verify 100% pass across all 65 unit/integration tests and attack scenarios

### Phase 11: Secure A/B Dual-Slot OTA & eMMC RPMB Anti-Rollback Architecture
- [x] **11.1. A/B OTA & RPMB Architecture & Requirements (Design-First)**
  - [x] `docs/requirements.md` & `docs/en/requirements.md`: Add `SRD-OTA-001`~`003` specifications
  - [x] `docs/threat_model.md` & `docs/en/threat_model.md`: Model downgrade attacks and bricking hazards
  - [x] `docs/architecture.md` & `docs/en/architecture.md`: Section 10 A/B Partitioning and RPMB Anti-Rollback Architecture
- [x] **11.2. Archify Visual Diagram Suite (`docs/diagrams/`)**
  - [x] `ota_ab_slot_fallback`: A/B trial counter management and 3-strike automatic boot fallback sequence
  - [x] `ota_rpmb_anti_rollback`: eMMC RPMB monotonic SVN validation and downgrade rejection flowchart
- [x] **11.3. A/B Slot Manager & eMMC RPMB Anti-Rollback Engine (`apps/ota_agent/`)**
  - [x] `apps/ota_agent/ab_slot_manager.py`: A/B slot state machine (`active`, `trial`, `successful`) and boot counter
  - [x] `apps/ota_agent/rpmb_rollback_engine.py`: OP-TEE RPMB secure monotonic SVN counter verifier
  - [x] `apps/ota_agent/ota_package_verifier.py`: Dual-Signed (RSA-3072 + ML-DSA-65) OTA bundle validation and staging
- [x] **11.4. Red/Blue Team ATK-13 Attack Scenario & Automated Verification**
  - [x] `tests/test_attack_scenarios.py`: Implement `test_atk13_firmware_downgrade_and_ab_fallback_defense`
  - [x] `scripts/run_attack_demo.sh` & `humanoid.sh`: Integrate ATK-13 (13/13 Attacks Blocked)
- [x] **11.5. A/B OTA Technology Guide & Reveal.js Presentation Deck**
  - [x] `docs/guides/08_secure_ab_ota_and_anti_rollback.md` (ko/en)
  - [x] `presentations/guide_08_secure_ab_ota_and_anti_rollback.html`
  - [x] `presentations/index.html` update portal card for guide 08
- [x] **11.6. Astro Starlight Portal Synchronization & CI/CD Verification**
  - [x] Update `scripts/sync_docs_to_starlight.py` and sidebar integration
  - [x] Verify 100% pass across all 66 unit/integration tests and attack scenarios

### Phase 12: CI/CD Automation & Physical Hardware-in-the-Loop (HIL) Testbed
- [x] **12.1. HIL Testbed Architecture & Requirements (Design-First)**
  - [x] `docs/requirements.md` & `docs/en/requirements.md`: Add `SRD-HIL-001`~`003` specifications
  - [x] `docs/threat_model.md` & `docs/en/threat_model.md`: Model physical deployment and test automation hazards
  - [x] `docs/architecture.md` & `docs/en/architecture.md`: Section 11 HIL Testbed Architecture
- [x] **12.2. Archify Visual Diagram Suite (`docs/diagrams/`)**
  - [x] `hil_testbed_architecture`: USB 4-channel relay, serial UART, and USB-C flashing wiring
  - [x] `hil_automated_recovery_sequence`: Automated Force Recovery entry and checkpoint assertion sequence
- [x] **12.3. HIL Test Orchestrator & Hardware Relay Controller (`tools/hil/`, `scripts/`)**
  - [x] `tools/hil/usb_relay_ctrl.py`: USB multi-channel relay driver (Power, Recovery, Reset actuation)
  - [x] `tools/hil/uart_checkpoint_checker.py`: FTDI/CH340 serial UART streaming and checkpoint parser
  - [x] `scripts/hil_test_runner.py`: End-to-end HIL test orchestrator CLI
- [x] **12.4. CI/CD GitHub Actions Dual-Matrix Pipeline (`.github/workflows/ci_security_verify.yml`)**
  - [x] Matrix partitioning for `qemu-virtual` (cloud runner) and `hil-physical-orin` (self-hosted runner)
  - [x] Implement automated HIL verification test suite (`tests/test_hil_automation.py`)
- [x] **12.5. HIL Technology Guide & Reveal.js Presentation Deck**
  - [x] `docs/guides/09_hil_testbed_and_hardware_ci.md` (ko/en)
  - [x] `presentations/guide_09_hil_testbed_and_hardware_ci.html`
  - [x] `presentations/index.html` update portal card for guide 09
- [x] **12.6. Astro Starlight Portal Synchronization & CI/CD Verification**
  - [x] Update `scripts/sync_docs_to_starlight.py` and sidebar integration
  - [x] Verify 100% pass across all unit/integration tests (67+ tests)

### Phase 13: Red Team Exploitable Misconfiguration Lab
- [x] **13.1. Comprehensive 8-Layer Vulnerability Taxonomy & Requirements (Design-First)**
  - [x] `docs/requirements.md` & `docs/en/requirements.md`: Add `SRD-RED-001`~`008` specifications
  - [x] `docs/threat_model.md` & `docs/en/threat_model.md`: Section 10 Vulnerability Taxonomy definition
- [x] **13.2. Archify Visual Diagram Suite (`docs/diagrams/`)**
  - [x] `redteam_misconfig_matrix`: 8 misconfiguration exploit paths vs hardened defense architecture
  - [x] `redteam_exploit_lifecycle`: Vulnerability discovery -> payload delivery -> system compromise sequence
- [x] **13.3. Red Team Exploitable Lab Framework (`apps/redteam_lab/`, `tests/`)**
  - [x] `apps/redteam_lab/misconfig_scenarios.py`: 8-layer misconfiguration and exploit simulation engine
  - [x] `tests/test_misconfigurations.py`: Vulnerable vs Hardened comparative test suite
  - [x] `scripts/run_misconfig_lab.sh` & `humanoid.sh redteam`: Unified master CLI runner
- [x] **13.4. Misconfiguration Prevention Technology Guide & Reveal.js Presentation Deck**
  - [x] `docs/guides/10_common_security_misconfigurations_and_exploits.md` (ko/en)
  - [x] `presentations/guide_10_common_security_misconfigurations_and_exploits.html`
  - [x] `presentations/index.html` update portal card for guide 10
- [x] **13.5. Astro Starlight Portal Synchronization & CI/CD Verification**
  - [x] Update `scripts/sync_docs_to_starlight.py` and sidebar integration
  - [x] Verify 100% pass across all unit/integration tests (78+ tests)

### Phase 14: C/C++ Memory Safety & Cryptographic Misuse Exploitation Lab
- [x] **14.1. Memory Safety & Crypto Misuse Requirements and Threat Modeling (Design-First)**
  - [x] `docs/requirements.md` & `docs/en/requirements.md`: Define `SRD-MEM-001`~`003`, `SRD-CRYP-001`~`003` specifications
  - [x] `docs/threat_model.md` & `docs/en/threat_model.md`: Section 11 modeling UAF, Stack Overflow, Double Free, ECB leaks, GCM Nonce Reuse, and Timing attacks
- [x] **14.2. Archify Visual Diagram Suite (`docs/diagrams/`)**
  - [x] `memory_safety_exploits`: Heap UAF dangling pointer corruption and Stack Canary trap sequence diagram
  - [x] `crypto_misuse_exploits`: AES-ECB contour leak and AES-GCM Nonce reuse key recovery architecture diagram
- [x] **14.3. Simulation Engine and Unit Test Suite Implementation (`apps/redteam_lab/`, `tests/`)**
  - [x] `apps/redteam_lab/memory_crypto_scenarios.py`: 6 deep memory & crypto exploit and hardening simulations
  - [x] `tests/test_memory_crypto_exploits.py`: Vulnerable (Exploited) vs Hardened (Blocked) comparative test suite
  - [x] `scripts/run_misconfig_lab.sh` & `humanoid.sh redteam`: Extend CLI with memory and crypto suites
- [x] **14.4. Memory Safety & Cryptographic Defense Technical Guide and Reveal.js Presentation Deck**
  - [x] `docs/guides/11_memory_safety_and_cryptographic_exploits.md` (ko/en)
  - [x] `presentations/guide_11_memory_safety_and_cryptographic_exploits.html`
  - [x] `presentations/index.html` update portal card for guide 11
- [x] **14.5. Astro Starlight Portal Synchronization & Full Test Verification**
  - [x] Update `scripts/sync_docs_to_starlight.py` and sidebar integration
  - [x] Verify 100% pass across all unit/integration tests (84 tests passing)

---

## 📝 Changelog

- **2026-10-31**:
  - **Official NVIDIA Jetson Linux R39.2.1 Secure Boot Architecture Implemented**:
    - Engineered `<genericfuse>` XML (`configs/secureboot/fuse_config.xml`) and `gen_ekb.py`-based T234 (Orin) / T264 (Thor) EKB image generation pipeline (`eks_t234.img`, `eks_t264.img`).
    - Implemented 8KB NVDA BCH container (`BCRT`) encryption and signing (`scripts/sign_jetson_secureboot.sh`) with 4-stage tamper-resistance defense against corrupted ciphertext, mismatched fuse XML, forged EKB, and revoked UEFI `db` signatures.
  - **Linux 6.8 fTPM / OP-TEE Early Initcall Race Condition Resolved**:
    - Crafted kernel patch (`patches/kernel/0001-optee-init-before-ftpm-and-ima.patch`) promoting `drivers/tee/optee/core.c` from `module_init` (level 6) to `subsys_initcall_sync` (level 4s) integrated into `scripts/build_kernel.sh`.
    - Guaranteed fTPM (`/dev/tpmrm0`) registration before `late_initcall` (level 7) `ima_init`, permanently eliminating the `ima: No TPM chip found, activating TPM-bypass!` defect and verifying real-time boot measurement extension into Secure World fTPM PCR 10.
  - **OP-TEE Test Suite (`xtest`) Build & Packaging Integrated**:
    - Added `build_optee_test` function in `scripts/build_tfa_optee.sh`, compiling `xtest` and 20 test `.ta` Trusted Applications and staging to `build/firmware/`.
    - Integrated `xtest`, test TAs (`/lib/optee_armtz/`), and shared libraries into Minimal Initramfs and Ubuntu Rootfs with automated `tee-supplicant` launch in the interactive shell.
    - Implemented dynamic Device Tree `initrd` size calculation (`generate_custom_dtb`) in `scripts/run_qemu.sh` to prevent kernel decompression truncation and panic.
  - **Unified Master CLI (`humanoid.sh`)**:
    - Deployed single-entrypoint master CLI automating `setup` -> `build` -> `run` -> `verify` -> `attack` workflows.
    - Full automated test suite passing 100% (56/56 unit and integration tests passing).
- **2026-10-26**:
  - NVIDIA Jetson Tegra PKC Secure Boot simulation and TrustZone Cold Boot interlock verified:
    - Successfully validated sequential cold boot under QEMU PFLASH0 (`flash0.bin`): TF-A BL1/BL2/BL31 -> OP-TEE OS (Early fTPM TA) -> Linux Kernel (PSCI v1.1).
    - Fixed TF-A BL2 S-EL1 MMU logging abort trap and stack overflow (`patches/tfa/0001-fix-qemu-bl2-mmu-and-stack.patch`).
    - Implemented NVIDIA Jetson Tegra PKC signer (`scripts/sign_jetson_secureboot.sh`) using SoftHSMv2 PKCS#11 RSA-3072 (`SecureBootKey`), SoC eFuse fuse model (`configs/secureboot/tegra_fuses.json`), 512-byte authenticated `NVD1` container header generation, and tamper-resistance verification.
    - Verified all 46 unit/integration tests passing 100% (`tests/test_secureboot_chain.py` included).
  - Phase 6 completed: Secure World-based Cloud-Humanoid mTLS (`apps/mtls_client/`), OpenSSL 3.x PKCS#11 Provider TLS 1.3 mutual authentication, TCG Remote Attestation agent and verifier service (`apps/attestation_agent/`), CI/CD workflow (`.github/workflows/ci_security_verify.yml`), and automated integration test suite (`tests/test_secure_mtls.py`, 39/39 tests passing 100%).
  - Phase 5 completed: Kernel security hardening and immutable EROFS + dm-verity rootfs build pipeline (`scripts/build_rootfs.sh`), SoftHSM PKCS#11 root hash signing & verification, IMA policy formulation, and automated unit test suite expansion (`tests/test_ftpm_ima.py`, 30/30 unit tests passing 100%).
  - Phase 4 completed: SoftHSMv2 offline key management pipeline (`keys_hsm/setup_softhsm.sh`), RFC 7512 PKCS#11 signing helper (`keys_hsm/sign_helper.sh`), zero-plaintext private key audit tool (`keys_hsm/audit_zero_keys.sh`), and automated unit test suite (`tests/test_hsm_keys.py`) constructed and verified.
  - Phase 3 completed: OP-TEE Core (`vexpress-qemu_armv8a`) embedded with early fTPM TA (`ms-tpm-20-ref`) into `tee-pager_v2.bin`, PKCS#11 TA (`fd02c9da-306c-48c7-a49c-bbd827ae86ee.ta`), userspace client libraries (`libteec.so`, `libckteec.so`), and `tee-supplicant` build pipeline established.
  - Linux Kernel 6.8 Noble hardened build (`CONFIG_TCG_FTPM_TEE=y`, `CONFIG_TEE=y`, `CONFIG_OPTEE=y`, `CONFIG_EROFS_FS=y`, `CONFIG_IMA=y`) compiled locally and signed kernel modules generated.
  - Minimal QEMU ramdisk (`initramfs_minimal.cpio.gz`) automated with `tee-supplicant` and fTPM validation scripts.
  - Automated comprehensive Phase 3 test suite (`tests/test_ftpm_ima.py`) implemented with 100% pass rate (15/15 tests passing).
- **2026-10-25**:
  - Phase 0 completed: baseline repo setup (`.gitignore`, `README.md`, `AGENTS.md`) and master design documents completed (`roadmap_checklist.md`, `requirements.md`, `architecture.md`, `key_management_hsm.md`, `threat_model.md`).
  - Archify transition: all diagrams generated as validated interactive HTML artifacts (`docs/diagrams/*.html`) and standalone high-resolution SVGs (`docs/diagrams/*.svg`) embedded into documents.
  - Starlight documentation portal: Astro Starlight portal (`starlight/`) with Cyberpunk Neon theme matching `linux-kernel-hardening-lab` and GitHub Pages auto-deploy CI (`.github/workflows/deploy_docs.yml`) configured.
  - Phase 1 completed: VS Code Dev Container & Docker build/cache environment established (`docker/Dockerfile`, `docker/docker-compose.yml`, `docker/entrypoint.sh`, `.devcontainer/devcontainer.json`, `scripts/env_container.sh`).
  - Phase 2 completed: NVIDIA L4T official source fetcher (`scripts/fetch_l4t_sources.sh`), Dual-Target kernel configuration & build pipeline (`configs/kernel/`, `scripts/build_kernel.sh`), TF-A & OP-TEE build pipeline (`configs/optee/`, `scripts/build_tfa_optee.sh`), QEMU secure runner (`scripts/run_qemu.sh`), and automated verification test suite (`tests/test_boot_optee.py`) established.