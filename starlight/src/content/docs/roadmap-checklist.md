---
title: "마스터 로드맵 & 실행 체크리스트"
description: "Phase 0부터 Phase 7까지의 전체 실행 계획 및 단계별 검증 추적 (Single Source of Truth)"
---

> **Single Source of Truth (SSOT)**: 본 문서는 프로젝트의 전체 실행 계획, 단계별 세부 작업 및 검증 상태를 추적하는 마스터 체크리스트임. 각 작업 완료 시 체크박스 `[x]`와 검증 결과를 기록함.

---

## 📊 전체 진행 현황 요약 (Progress Overview)

| 단계 (Phase) | 단계명 | 목표 및 범위 | 상태 |
| :---: | :--- | :--- | :---: |
| **Phase 0** | 전체 아키텍처 및 상세 설계 | SRD 요구사항, 아키텍처, 키 관리, 위협 모델, 마스터 체크리스트 작성 | 🟢 완료 |
| **Phase 1** | DevContainer & Docker 환경 | VS Code Dev Container, Dockerfile, docker-compose, env wrapper | 🟢 완료 |
| **Phase 2** | L4T 소스 확보 & QEMU 기본 부팅 | L4T R39.2.1 다운로드, TF-A + OP-TEE + L4T 커널 QEMU 부팅 | 🟢 완료 |
| **Phase 3** | OP-TEE fTPM & PKCS#11 TA 통합 | ms-tpm-20-ref fTPM TA, pkcs11 TA, QEMU RPMB 스토리지 연동 | 🟢 완료 |
| **Phase 4** | SoftHSMv2 키 관리 파이프라인 | SoftHSM 토큰 초기화, Zero-Plaintext 키 생성, PKCS#11 서명 헬퍼 | 🟢 완료 |
| **Phase 5** | 커널 하드닝 & 스토리지/런타임 무결성 | KSPP 커널 하드닝, EROFS + dm-verity, IMA fTPM PCR 확장 | 🟢 완료 |
| **Phase 6** | Secure World mTLS & Attestation | OP-TEE PKCS#11/fTPM 기반 mTLS 클라이언트, Remote Attestation | 🟢 완료 |
| **Phase 7** | E2E 검증 가이드 & 공격 시나리오 검증 | E2E 보안 검증 매뉴얼, Red/Blue Team 10대 공격 시나리오(ATK-01~10) | 🟢 완료 |
| **Phase 8** | 엔지니어링 상세 규격서 & 입문자 기술 가이드 / 세미나 덱 | 6대 보안 피처 규격서, 5대 기술 입문 가이드, Archify 다이어그램, Reveal.js 덱 | 🟢 완료 |
| **Phase 9** | 포스트 퀀텀 암호(PQC) & 하이브리드 양자 보안 체계 | NIST FIPS 203/204, Hybrid TLS 1.3 mTLS, Dual-Sign 파이프라인, ATK-11 시나리오 | 🔄 진행 중 |

---

## 🛠 세부 작업 체크리스트 (Detailed Checklist)

### Phase 0: 전체 아키텍처 및 상세 설계 문서화
- [x] **0.1. 저장소 기초 설정**
  - [x] `.gitignore` 작성 (캐시, 빌드 아티팩트, 평문 키 제외 규칙)
  - [x] `README.md` 작성 (프로젝트 소개, 아키텍처 개요, 빠른 시작)
  - [x] `AGENTS.md` 작성 (골든 룰, 원자적 커밋, DevContainer-First 원칙)
- [x] **0.2. 마스터 체크리스트 및 요구사항 명세**
  - [x] `docs/roadmap_checklist.md` 마스터 체크리스트 작성
  - [x] `docs/requirements.md` (SRD: 번호 체계, 보안 기능별 요구사항, 검증 기준)
- [x] **0.3. 아키텍처 및 상세 설계 문서화**
  - [x] `docs/architecture.md` (부팅 체인, Trust Boundary, Dual-Target 커널, 무결성 파이프라인 명세)
  - [x] `docs/key_management_hsm.md` (SoftHSMv2 오프라인 서명, OP-TEE 런타임 키, mTLS 시퀀스)
  - [x] `docs/threat_model.md` (휴머노이드 로봇 STRIDE 위협 모델 및 통제 매핑)
- [x] **0.4. Archify 기반 인터랙티브 다이어그램 구축 (`docs/diagrams/`)**
  - [x] `system_architecture.html` / `*.svg` (QEMU, TrustZone, Normal World, Cloud 아키텍처)
  - [x] `secure_boot_sequence.html` / `*.svg` (BootROM -> TF-A -> OP-TEE -> Kernel -> dm-verity 시퀀스)
  - [x] `key_hierarchy.html` / `*.svg` (SoftHSMv2 Tier 1, Secure World Tier 2, 공개 인증서 Tier 3)
  - [x] `secure_mtls_sequence.html` / `*.svg` (OpenSSL 3.x Provider + OP-TEE PKCS#11 TA mTLS 핸드셰이크)
  - [x] `storage_integrity_pipeline.html` / `*.svg` (EROFS + dm-verity + IMA PCR 10 파이프라인)
  - [x] `threat_model_stride.html` / `*.svg` (공격 표면 -> STRIDE 위협 -> 보안 통제 -> SRD 매핑)
  - [x] `tools/archify/scripts/extract_svg.py` (내장 폰트/스타일 포함 독립형 SVG 자동 추출 도구)
- [x] **0.5. Astro Starlight 기술 문서 포털 및 GitHub Pages 파이프라인 (`starlight/`)**
  - [x] 사이버펑크 네온 테마 적용 (`starlight/src/styles/custom.css` - Pretendard/JetBrains Mono, 네온 팔레트)
  - [x] 자동 문서 및 에셋 동기화 도구 구현 (`scripts/sync_docs_to_starlight.py`)
  - [x] GitHub Actions 자동 빌드 및 배포 워크플로우 구축 (`.github/workflows/deploy_docs.yml`)
  - [x] Pagefind 로컬 전문 검색 및 Archify 다이어그램 갤러리(`diagrams.md`) 구축

---

### Phase 1: Dev Container & Docker CI/CD 빌드 환경 구축
- [x] **1.1. 컨테이너 빌드 환경 구성**
  - [x] `docker/Dockerfile` 작성 (Ubuntu 22.04 기반, aarch64 크로스 툴체인, QEMU 8.x+, SoftHSMv2, tpm2-tools, erofs-utils, ccache)
  - [x] `docker/docker-compose.yml` 작성 (캐시 볼륨 마운트: `.cache/downloads`, `sources/`, `.cache/ccache`, `build/`, `.cache/softhsm`)
  - [x] `docker/entrypoint.sh` 작성 (사용자 권한 매핑, ccache 초기화, SoftHSM 토큰 디렉토리 권한 설정)
- [x] **1.2. VS Code Dev Container 연동**
  - [x] `.devcontainer/devcontainer.json` 구성 (docker-compose 연동, C/C++, Python, Docker 추천 확장 프로그램)
- [x] **1.3. 호스트 CLI 래퍼 스크립트**
  - [x] `scripts/env_container.sh` 구현 (호스트 환경에서 컨테이너 내부 빌드/테스트 명령 즉시 실행)
- [x] **1.4. 컨테이너 환경 검증**
  - [x] Dockerfile, compose yaml, json syntax, entrypoint 및 스크립트 실행 권한 검증 완료

---

### Phase 2: NVIDIA L4T 공식 소스 확보 및 QEMU 기본 부팅
- [x] **2.1. L4T 공식 아카이브 소스 다운로드 자동화**
  - [x] `scripts/fetch_l4t_sources.sh` 작성 (NVIDIA JetPack 7.2.1 / Jetson Linux R39.2.1 BSP, Public Sources, Rootfs 다운로드 및 캐시 체크)
  - [x] 캐시 검증 로직 구현 (이미 다운로드된 타르볼은 재다운로드 건너뜀)
- [x] **2.2. Dual-Target 커널 설정 체계 구축**
  - [x] `configs/kernel/qemu_compat.config` (QEMU `virt` 머신용 VirtIO, PL011, GICv3 드라이버 등)
  - [x] `scripts/build_kernel.sh` (L4T 기본 defconfig + qemu_compat.config 병합 및 크로스 컴파일)
- [x] **2.3. TF-A & OP-TEE 빌드 체계 구축**
  - [x] `scripts/build_tfa_optee.sh` (TF-A BL31 + OP-TEE Core QEMU aarch64 타겟 빌드)
- [x] **2.4. QEMU 기본 부팅 스크립트 작성 및 검증**
  - [x] `scripts/run_qemu.sh` (QEMU `virt`, `secure=on`, TF-A + OP-TEE + L4T 커널 + 기본 BusyBox/Minimal Initramfs 부팅)
  - [x] `tests/test_boot_optee.py` (OP-TEE 부팅 메시지 및 `tee-supplicant` 기본 동작 자동 테스트)
- [x] **2.5. TrustZone Cold Boot 통합 및 NVIDIA Jetson R39.2.1 공식 Secure Boot 파이프라인**
  - [x] PFLASH0 단일 펌웨어 이미지 구축 (`build/firmware/flash0.bin`: BL1 @ 0x0, FIP @ 0x40000)
  - [x] TF-A BL2 S-EL1 MMU 로깅 트랩 및 스택 크기 확장 패치 적용 (`patches/tfa/0001-fix-qemu-bl2-mmu-and-stack.patch`)
  - [x] 동적 디바이스 트리 주입 (`virt_boot.dtb` 내 `microsoft,ftpm`, `nvidia,jetson-boot-mode` 노드 및 bootargs / initrd 매핑)
  - [x] NVIDIA R39.2.1 공식 `<genericfuse>` XML(`configs/secureboot/fuse_config.xml`), `gen_ekb.py` 기반 EKB(`eks_t234.img`/`eks_t264.img`), 8KB `NVDA`/`BCRT` BCH 헤더(`SBKPKC` + `UEFI db` + `EKB sym_key` AES-256-GCM) 서명/복호화 파이프라인 구축 (`scripts/sign_jetson_secureboot.sh`, `build/images/kernel.signed`)
  - [x] 암호문 변조, `<genericfuse>` XML 불일치, EKB 변조, UEFI `db` 서명 훼손 5종 방어 검증 완료 (`tests/test_secureboot_chain.py`, 전체 53개 테스트 100% 통과)

---

### Phase 3: OP-TEE fTPM TA & PKCS#11 TA 통합
- [x] **3.1. fTPM TA 빌드 및 OP-TEE 탑재**
  - [x] Microsoft Reference Implementation (`ms-tpm-20-ref`) fTPM TA 통합 완료 (`bc50d971-d4c9-42c4-82cb-343fb7f37896.ta`)
  - [x] Early TA 탑재를 통한 OP-TEE 코어(`tee-pager_v2.bin`) 내부 임베드 및 부팅 직후 TPM2 활성화 보장
- [x] **3.2. QEMU RPMB 가상 보안 스토리지 연동**
  - [x] OP-TEE RPMB 파일시스템(`CFG_RPMB_FS=y`) 빌드 및 `tee-supplicant` 연동 지원 구성
  - [x] Initramfs 내 `tee-supplicant` 데몬 자동 구동 및 RPMB 보안 스토리지 초기화 파이프라인 수립
- [x] **3.3. Linux 커널 fTPM 드라이버 활성화 및 검증**
  - [x] 커널 보안 하드닝 설정 `CONFIG_TCG_FTPM_TEE=y`, `CONFIG_TCG_TPM=y` 적용 및 로컬 빌드 검증 완료
  - [x] 부팅 시 `/dev/tpmrm0`, `/dev/tpm0` 디바이스 노드 인식 및 테스트 슈트 자동 검증 완료
- [x] **3.4. OP-TEE PKCS#11 TA 활성화**
  - [x] `CFG_PKCS11_TA=y` 설정 적용 및 암호화 TA(`fd02c9da-306c-48c7-a49c-bbd827ae86ee.ta`) 빌드 완료
  - [x] 리눅스 사용자 공간 라이브러리(`libteec.so`, `libckteec.so`) 크로스 컴파일 및 Initramfs 번들링 완료

---

### Phase 4: SoftHSMv2 기반 오프라인 키 관리 파이프라인
- [x] **4.1. SoftHSMv2 토큰 초기화 스크립트**
  - [x] `keys_hsm/setup_softhsm.sh` 작성 완료 (`HumanoidSecToken` 토큰 초기화)
  - [x] Kernel Module Signing Key (RSA 3072, ID: 01) 및 DmVeritySigningKey (RSA 3072, ID: 02) 생성
  - [x] IMA 파일 서명키 (ECDSA P-384, ID: 03) 및 장치 등록 CA 키 (ECDSA P-256, ID: 04) 생성
  - [x] 비추출(Never-extractable) 속성 부여 및 공개키/인증서(`keys_hsm/certs/`) 추출 파이프라인 수립
- [x] **4.2. PKCS#11 URI 서명 헬퍼 구현**
  - [x] `keys_hsm/sign_helper.sh` 작성 (RFC 7512 `pkcs11:` URI 및 in-token C_Sign 기반 서명 래퍼)
  - [x] 커널 모듈(`.ko`), dm-verity roothash, IMA 서명 및 검증(`verify`) 파이프라인 구축
- [x] **4.3. Zero Plaintext Key 검증**
  - [x] `keys_hsm/audit_zero_keys.sh` 작성 및 CI/로컬 트리 무평문 키 전수 감사 통과 (0 plaintext keys on disk)

---

### Phase 5: 커널 하드닝 및 EROFS + dm-verity + IMA 무결성 검증
- [x] **5.1. 커널 하드닝 설정 적용**
  - [x] `configs/kernel/security_hardening.config` 작성 완료 (KSPP 권고안: 모듈 서명 강제, 스택 프로텍터, ASLR, 엄격한 메모리 보호 적용)
  - [x] Linux 커널 6.8 Noble 빌드 시 fragment 병합 및 컴파일 검증 완료
- [x] **5.2. EROFS + dm-verity 불변 루트 파일시스템 빌드**
  - [x] `scripts/build_rootfs.sh` 작성 완료 (불변 EROFS 이미지 `rootfs.erofs` 생성)
  - [x] `veritysetup` 기반 Merkle 해시 트리(`rootfs.verity`) 생성 및 SoftHSM `DmVeritySigningKey`로 Root Hash 서명(`verity.roothash.sig`) 파이프라인 구축
  - [x] dm-verity 무결성 자가 검증 및 1바이트 변조 데이터 즉시 차단(Tamper-resistance) 검증 완료
- [x] **5.3. IMA (Integrity Measurement Architecture) 및 fTPM PCR 확장**
  - [x] IMA 정책 수립 (`/etc/ima/ima-policy`, 실행 파일 및 커널 모듈 대상 측정 및 감정 규칙 정의)
  - [x] fTPM PCR 10 대상 IMA 측정값 자동 확장 커널 설정(`CONFIG_IMA_MEASURE_PCR_IDX=10`) 적용
  - [x] SoftHSM `ImaSigningKey`(ECDSA P-384) 기반 IMA 파일 서명 및 검증 파이프라인 연동
- [x] **5.4. 통합 검증 테스트**
  - [x] `tests/test_ftpm_ima.py` 내 Phase 5 스토리지 무결성 및 IMA 테스트 슈트 확장 완료 (전체 30개 단위 테스트 100% 통과)
- [x] **5.5. Dual-Profile Rootfs (`--minimal` / `--ubuntu`) 및 OverlayFS 전환 파이프라인**
  - [x] `scripts/build_rootfs.sh` 내 NVIDIA L4T R39.2.1 공식 Ubuntu 24.04 Sample Rootfs 기반 `--ubuntu` EROFS(`ubuntu_rootfs.erofs`) + dm-verity(`ubuntu_rootfs.verity`) + SoftHSM 서명 빌드 모드 추가
  - [x] `scripts/run_qemu.sh` 내 `--ubuntu` 부팅 시 initramfs에서 dm-verity 무결성 검증 마운트(`lowerdir`) + `tmpfs` 쓰기 계층(`upperdir`) OverlayFS 결합 및 Ubuntu 24.04 사용자 공간(`bash`, `dpkg`, `apt`) 전환(`switch_root`) 구현
  - [x] 로컬 실검증 및 CI 친화적 Dual-Profile 자동화 테스트 완료 (전체 47개 테스트 100% 통과)

---

### Phase 6: Secure World 기반 Cloud-Humanoid mTLS & Remote Attestation
- [x] **6.1. Secure World 키 생성 및 보관**
  - [x] SoftHSMv2 / OP-TEE PKCS#11 토큰 내 로봇 인증용 개인키(`HumanoidDeviceIdentityKey`, ECDSA P-256) 동적 생성 완료
  - [x] `DeviceEnrollmentCaKey`를 통한 장치 인증서(`humanoid_device.crt`) 및 CA 인증서(`DeviceEnrollmentCa.crt`) 발급 파이프라인 구축
  - [x] Normal World 파일시스템에 개인키 절대 노출 금지(Zero Plaintext Key) 감사 100% 통과
- [x] **6.2. OpenSSL 3.x Provider 연동 mTLS 클라이언트 구현**
  - [x] `apps/mtls_client/` 구현 완료 (OpenSSL 3.x `pkcs11-provider` 및 RFC 7512 `pkcs11:` URI 연동 mTLS 클라이언트/서버)
  - [x] Normal World 평문 개인키 없이 HSM 내부 서명을 통한 TLS 1.3 상호 인증(Mutual TLS) 핸드셰이크 실검증 완료
- [x] **6.3. Remote Attestation 에이전트 구현**
  - [x] `apps/attestation_agent/` 구현 완료 (fTPM/IMA 측정값 수집, Composite PCR 다이제스트 및 AK 서명 Quote 패키징)
  - [x] 원격 검증기(`verifier.py`) 구현 및 Nonce 재전송 공격(Replay Attack) 방어, dm-verity 서명 검증, IMA 로그 재생 일치 검증 완료
- [x] **6.4. CI/CD 전체 자동화 파이프라인 구성**
  - [x] `.github/workflows/ci_security_verify.yml` 업데이트 완료 (보안 패키지 설치, 무평문 키 감사, Archify 명세 검사, DevContainer 검사, Phase 2~6 전체 테스트)
  - [x] 로컬 및 CI 환경에서 Phase 2~6 전체 39개 통합 단위 테스트 100% 통과 확인 (39/39 OK)

---

### Phase 7: E2E 보안 검증 가이드 & Red/Blue Team 10대 공격 시나리오 자동 검증
- [x] **7.1. E2E 보안 검증 및 공격 실습 가이드 문서화**
  - [x] `docs/e2e_verification_guide.md` 및 `docs/en/e2e_verification_guide.md` 국/영문 대칭 작성 (단계별 검증 매뉴얼 및 공격/방어 시나리오 명세)
  - [x] `docs/attack_defense_guide.md` 및 `docs/en/attack_defense_guide.md` 신규 작성 (10대 공격 벡터, 취약 기본 상태, 하드닝 방어 메커니즘 심층 명세)
  - [x] Starlight 문서 포털(`starlight/`) 내 E2E 검증 및 공격-방어 가이드 네비게이션 연동
- [x] **7.2. 보안 통제 유무 비교형 공격 시나리오 테스트 슈트 (`tests/test_attack_scenarios.py`)**
  - [x] `ATK-01` (Secure Boot): 미서명/변조 커널 및 미등록 위조 키(`Rogue Key`) 주입 시 취약 환경 vs 하드닝 플랫폼 차단 비교 검증
  - [x] `ATK-02` (Kernel Module): 미서명/변조 루트킷 커널 모듈(`.ko`) 로드 시도 시 취약 환경 vs `KernelModuleSigningKey` 검증 차단 비교
  - [x] `ATK-03` (Storage Integrity): 루트 파일시스템 바이너리 오프라인 섹터 변조 및 런타임 `/mnt/lower` 덮어쓰기 공격 시 `dm-verity` & `OverlayFS` 방어 검증
  - [x] `ATK-04` (Runtime & Attestation): 악성 바이너리 실행 후 원격 증명(Quote) 재전송(Replay) 및 IMA 로그 위조 공격 시 fTPM `PCR 10` & Nonce 방어 검증
  - [x] `ATK-05` (Key Exfiltration & Rogue mTLS): 파일시스템 개인키 추출 시도 및 미인가 클라이언트 인증서 기반 클라우드 mTLS 침투 시도 차단 검증
  - [x] `ATK-06` (UEFI Security): Stage 2 UEFI db 서명 위조 및 EKB Tag 4 AuthVar 변조 시 부팅 즉시 중단 검증
  - [x] `ATK-07` (Kernel Hardening): `/dev/mem` 메모리 직접 접근 및 비인가 eBPF 주입 시 KSPP 하드닝 차단 검증
  - [x] `ATK-08` (TrustZone & RPMB): Normal World의 Secure World(TZDRAM) 침범 및 이전 스토리지 롤백 시도 차단 검증
  - [x] `ATK-09` (IMA Appraisal): 런타임 실행 바이너리 변조 및 xattr 서명 제거 시 `EACCES` 실행 거절 검증
  - [x] `ATK-10` (TLS 1.3 MITM): 관제망 중간자 공격 및 위조 서버 인증서 제시 시 클라이언트 거절 및 PFS 검증
- [x] **7.3. 원클릭 공격/방어 시뮬레이션 데모 러너 (`scripts/run_attack_demo.sh`) 및 통합 마스터 CLI (`humanoid.sh`)**
  - [x] `ATK-01` ~ `ATK-10` 전 시나리오의 `[취약 환경: COMPROMISED]` vs `[하드닝 플랫폼: BLOCKED]` 비교 리포트 출력 스크립트 구현 및 실검증
  - [x] 클론 직후 Scratch부터 설정(`setup`), 빌드(`build`), 실행(`run`), 검증(`verify`), 공격 데모(`attack`), 전체 오케스트레이션(`all`)을 수행하는 루트 통합 CLI(`humanoid.sh`) 구현 완료

---

### Phase 8: 엔지니어링 상세 규격서, 입문자 기술 가이드 및 Reveal.js 세미나 덱
- [x] **8.1. 6대 보안 피처 엔지니어링 상세 규격서 (`docs/features/`, `docs/en/features/`)**
  - [x] `01_secure_boot_uefi.md`: Tegra PKC BootROM, eFuse, EKB, UEFI Secure Boot, 인증 컨테이너 규격
  - [x] `02_trustzone_optee_ftpm.md`: ARM TrustZone SMC 월드 스위칭, fTPM TA, RPMB Replay Protected Storage 규격
  - [x] `03_kernel_hardening_kspp.md`: KSPP 커널 하드닝, 모듈 강제 서명, eBPF 잠금, 공격 표면 최소화 규격
  - [x] `04_storage_integrity_verity.md`: EROFS 불변 파일시스템, dm-verity 머클 트리, 4KB 블록 런타임 I/O 검증 규격
  - [x] `05_runtime_attestation_ima.md`: 커널 IMA 측정/감정, Secure World fTPM PCR 10 실시간 확장, Nonce 검증 규격
  - [x] `06_zero_key_management_mtls.md`: SoftHSMv2 오프라인 서명, OP-TEE PKCS#11 런타임 위임, TLS 1.3 mTLS 규격
- [x] **8.2. 입문자 & 실무자를 위한 5대 보안 기술 가이드 (`docs/guides/`, `docs/en/guides/`)**
  - [x] `01_key_management_and_pkcs11.md`: 디스크 평문 키의 위험성 및 PKCS#11 토큰 위임 서명 구조 완벽 해설
  - [x] `02_trustzone_and_ftpm.md`: Normal World vs Secure World 하드웨어 격리 및 fTPM 가상 신뢰 플랫폼 모듈 해설
  - [x] `03_linux_kernel_hardening.md`: KSPP 가이드라인 기반 커널 컴파일 옵션 및 런타임 공격 벡터 차단 해설
  - [x] `04_storage_integrity_verity.md`: Merkle Tree 기반 블록 레벨 dm-verity 무결성 검증 및 EROFS 결합 원리 해설
  - [x] `05_runtime_attestation_and_mtls.md`: TCG 표준 Remote Attestation과 TLS 1.3 하드웨어 기반 mTLS 상호 인증 해설
- [x] **8.3. 핵심 기술 시각화 Archify 다이어그램 세트 (`docs/diagrams/`)**
  - [x] `trustzone_world_switch`: Normal World vs Secure World 하드웨어 분리 및 SMC 컨텍스트 스위칭
  - [x] `merkle_tree_verity`: 4KB 데이터 블록 -> 계층형 해시 피라미드 -> Roothash 전자서명 구조
  - [x] `tpm_pcr_extend_flow`: IMA 측정 인터셉트 -> PCR 10 해시 체이닝 -> Nonce 원격 챌린지 시퀀스
  - [x] `pkcs11_hsm_signing_delegation`: 평문 디스크 키 취약점 vs PKCS#11 토큰 내부 위임 서명 비교
- [x] **8.4. Reveal.js 기반 인터랙티브 세미나 발표 덱 (`presentations/`)**
  - [x] `guide_01_key_management_and_pkcs11.html`: 키 관리 & PKCS#11 세미나 슬라이드
  - [x] `guide_02_trustzone_and_ftpm.html`: ARM TrustZone & fTPM 세미나 슬라이드
  - [x] `guide_03_linux_kernel_hardening.html`: 리눅스 커널 하드닝 & KSPP 세미나 슬라이드
  - [x] `guide_04_storage_integrity_verity.html`: 스토리지 무결성 & dm-verity 세미나 슬라이드
  - [x] `guide_05_runtime_attestation_and_mtls.html`: 원격 증명 & TLS 1.3 mTLS 세미나 슬라이드
  - [x] `presentations/index.html`: 12개 전체 세미나 슬라이드 덱을 탐색할 수 있는 허브 포털 구축
- [x] **8.5. Astro Starlight 기술 문서 포털 통합 및 CI/CD 자동화**
  - [x] 45개 전체 국/영문 페이지, Pagefind 검색 색인(8,121 단어), 사이트맵 빌드 100% 정상 완료 검증
  - [x] GitHub Actions CI(`ci_security_verify.yml`)에 63개 테스트 및 10대 실시간 공격 시나리오 자동 실행 통합 완료

---

### Phase 9: 포스트 퀀텀 암호(PQC) & 하이브리드 양자 보안 체계
- [x] **9.1. PQC 아키텍처 및 위협 모델 설계 (Design-First)**
  - [x] `docs/requirements.md`: `SRD-PQC-001`~`003` 양자 내성 요구사항 정의
  - [x] `docs/threat_model.md`: Shor/Grover 알고리즘 및 HNDL(Harvest Now, Decrypt Later) 위협 모델링
  - [x] `docs/architecture.md`: Hybrid TLS 1.3 KEM 및 Dual-Sign 스토리지 무결성 아키텍처 수립
- [x] **9.2. Archify 기반 PQC 시각화 다이어그램 세트 구축 (`docs/diagrams/`)**
  - [x] `quantum_threat_hndl`: HNDL 패킷 도청 및 Q-Day 양자 복호화 위협 모델 도식화
  - [x] `pqc_hybrid_mtls`: X25519 + ML-KEM-768(Kyber768) 하이브리드 키 캡슐화 핸드셰이크
  - [x] `pqc_dual_signature`: RSA-3072 + ML-DSA-65(Dilithium3) 듀얼 서명 및 상호 검증 파이프라인
- [x] **9.3. PQC 하이브리드 암호 엔진 및 CLI 구현 (`keys_hsm/`, `apps/`)**
  - [x] `keys_hsm/pqc_helper.py`: NIST FIPS 203 (ML-KEM-768) 및 FIPS 204 (ML-DSA-65) 엔진 구현
  - [x] `keys_hsm/sign_helper.sh`: PQC 듀얼 서명 및 하이브리드 검증(`pqc-sign`, `pqc-verify`) 명령 통합
  - [x] `apps/mtls_client/`: Hybrid Post-Quantum TLS 1.3 mTLS 키 교환 프로토콜 통합
- [x] **9.4. Red/Blue Team 신규 공격 시나리오 ATK-11 및 자동화 테스트 구축**
  - [x] `tests/test_attack_scenarios.py`: `test_atk11_quantum_cryptanalysis_and_hndl_defense` 구현
  - [x] `scripts/run_attack_demo.sh` & `humanoid.sh`: ATK-11 (11/11 Attacks Blocked) 반영 및 실검증
- [x] **9.5. PQC 기술 입문 가이드 및 Reveal.js 세미나 발표 덱 제작**
  - [x] `docs/guides/06_post_quantum_cryptography_pqc.md` & `docs/en/guides/06_post_quantum_cryptography_pqc.md`
  - [x] `presentations/guide_06_post_quantum_cryptography_pqc.html`: PQC 전용 세미나 슬라이드 덱
  - [x] `presentations/index.html`: 프레젠테이션 포털 인덱스 갱신 (13개 발표 덱)
- [x] **9.6. Astro Starlight 기술 문서 포털 동기화 및 CI/CD 검증**
  - [x] `scripts/sync_docs_to_starlight.py` 갱신 및 사이드바 통합
  - [x] 전체 단위/통합 테스트 슈트(64개 테스트) 및 공격 시나리오 100% 통과 검증

### Phase 10: 기능 안전 및 Secure World 긴급 제동 킬스위치 (Fail-Safe Kill-Switch)
- [x] **10.1. Safety Kill-Switch 아키텍처 및 요구사항 설계 (Design-First)**
  - [x] `docs/requirements.md` & `docs/en/requirements.md`: `SRD-SAFE-001`~`003` 안전 무결성 요구사항 정의
  - [x] `docs/threat_model.md` & `docs/en/threat_model.md`: 커널 레벨 액추에이터 탈취 및 원격 비상 정지 위협 모델링
  - [x] `docs/architecture.md` & `docs/en/architecture.md`: Section 9 TEE 긴급 제동 킬스위치 아키텍처
- [x] **10.2. Archify 기반 긴급 제동 및 페일세이프 다이어그램 구축 (`docs/diagrams/`)**
  - [x] `safety_killswitch_architecture`: Secure World 물리 릴레이 격리 및 FIQ 인터럽트 아키텍처
  - [x] `emergency_brake_sequence`: 클라우드 서명 E-Stop 및 Watchdog 만료 Safe Torque-Off 시퀀스
- [x] **10.3. OP-TEE Safety Kill-Switch TA 및 안전 데몬 구현 (`apps/safety_agent/`)**
  - [x] `apps/safety_agent/safety_killswitch.py`: Secure World 가상 릴레이 제어 및 Watchdog 하트비트 엔진
  - [x] `apps/safety_agent/cloud_estop.py`: 관제 센터 서명 검증 기반 비상 정지 CLI
- [x] **10.4. Red/Blue Team 신규 공격 시나리오 ATK-12 구축 및 검증**
  - [x] `tests/test_attack_scenarios.py`: `test_atk12_actuator_hijack_and_tee_killswitch_defense` 구현
  - [x] `scripts/run_attack_demo.sh` & `humanoid.sh`: ATK-12 (12/12 Attacks Blocked) 통합
- [x] **10.5. 안전 무결성 기술 가이드 및 Reveal.js 세미나 슬라이드 제작**
  - [x] `docs/guides/07_functional_safety_and_emergency_killswitch.md` (ko/en)
  - [x] `presentations/guide_07_functional_safety_and_emergency_killswitch.html`
  - [x] `presentations/index.html` 슬라이드 허브 카드 추가
- [x] **10.6. Astro Starlight 기술 문서 동기화 및 65개 전체 테스트 검증**
  - [x] `scripts/sync_docs_to_starlight.py` 및 사이드바 갱신
  - [x] 단위/통합 테스트 65개 및 공격 데모 12종 100% 검증 통과

### Phase 11: A/B 듀얼 슬롯 안전 OTA 및 eMMC RPMB 안티롤백 복구 시스템
- [x] **11.1. A/B OTA & RPMB 아키텍처 및 요구사항 설계 (Design-First)**
  - [x] `docs/requirements.md` & `docs/en/requirements.md`: `SRD-OTA-001`~`003` 명세 추가
  - [x] `docs/threat_model.md` & `docs/en/threat_model.md`: 펌웨어 다운그레이드 및 벽돌화 위협 모델링
  - [x] `docs/architecture.md` & `docs/en/architecture.md`: Section 10 A/B 슬롯 및 RPMB 롤백 방지 아키텍처
- [x] **11.2. Archify 기반 A/B OTA 및 RPMB 시각화 다이어그램 구축 (`docs/diagrams/`)**
  - [x] `ota_ab_slot_fallback`: A/B 슬롯 부팅 카운터 관리 및 3회 실패 시 자동 폴백 시퀀스
  - [x] `ota_rpmb_anti_rollback`: eMMC RPMB 모노토닉 SVN 카운터 검증 및 다운그레이드 거절 흐름도
- [x] **11.3. A/B 슬롯 관리자 및 eMMC RPMB 롤백 방지 엔진 구현 (`apps/ota_agent/`)**
  - [x] `apps/ota_agent/ab_slot_manager.py`: A/B 슬롯 상태 머신(`active`, `trial`, `successful`) 및 부팅 카운터 관리
  - [x] `apps/ota_agent/rpmb_rollback_engine.py`: OP-TEE RPMB 보안 스토리지 모노토닉 SVN 카운터 검증기
  - [x] `apps/ota_agent/ota_package_verifier.py`: Dual-Signed (RSA-3072 + ML-DSA-65) OTA 번들 검증/스테이징
- [x] **11.4. Red/Blue Team 신규 공격 시나리오 ATK-13 구축 및 검증**
  - [x] `tests/test_attack_scenarios.py`: `test_atk13_firmware_downgrade_and_ab_fallback_defense` 구현
  - [x] `scripts/run_attack_demo.sh` & `humanoid.sh`: ATK-13 (13/13 Attacks Blocked) 반영
- [x] **11.5. A/B OTA 및 안티롤백 기술 입문 가이드 및 Reveal.js 세미나 슬라이드 제작**
  - [x] `docs/guides/08_secure_ab_ota_and_anti_rollback.md` (ko/en)
  - [x] `presentations/guide_08_secure_ab_ota_and_anti_rollback.html`
  - [x] `presentations/index.html` 슬라이드 포털 카드 추가
- [x] **11.6. Astro Starlight 기술 문서 포털 동기화 및 66개 전체 테스트 검증**
  - [x] `scripts/sync_docs_to_starlight.py` 및 사이드바 갱신
  - [x] 전체 단위/통합 테스트 66개 및 공격 시뮬레이션 13종 100% 통과 확인

### Phase 12: CI/CD 자동화 강화 및 실제 하드웨어 대상 HIL(Hardware-in-the-Loop) 테스트베드
- [x] **12.1. HIL 테스트 자동화 및 CI/CD 아키텍처 설계 (Design-First)**
  - [x] `docs/requirements.md` & `docs/en/requirements.md`: `SRD-HIL-001`~`003` 명세 추가
  - [x] `docs/threat_model.md` & `docs/en/threat_model.md`: 물리 배포 및 테스트베드 위험 모델링
  - [x] `docs/architecture.md` & `docs/en/architecture.md`: Section 11 HIL 테스트베드 아키텍처 명세
- [x] **12.2. Archify 기반 HIL 테스트베드 및 릴레이 제어 다이어그램 구축 (`docs/diagrams/`)**
  - [x] `hil_testbed_architecture`: USB 4채널 릴레이, 직렬 UART, USB-C 플래시 포트 배선도
  - [x] `hil_automated_recovery_sequence`: 자동 Force Recovery 모드 진입 및 부팅 체크포인트 검증 시퀀스
- [x] **12.3. HIL 테스트 오케스트레이터 및 하드웨어 릴레이 컨트롤러 구현 (`tools/hil/`, `scripts/`)**
  - [x] `tools/hil/usb_relay_ctrl.py`: USB 다채널 릴레이 제어 드라이버 (전원, 복구, 리셋 핀 트리거)
  - [x] `tools/hil/uart_checkpoint_checker.py`: FTDI/CH340 직렬 UART 스트리밍 캡처 및 보안 체크포인트 파서
  - [x] `scripts/hil_test_runner.py`: HIL 엔드투엔드 테스트 오케스트레이터 CLI
- [x] **12.4. CI/CD GitHub Actions 파이프라인 매트릭스 확장 (`.github/workflows/ci_security_verify.yml`)**
  - [x] `qemu-virtual` (클라우드 러너) 및 `hil-physical-orin` (Self-hosted 러너) 듀얼 매트릭스 분기
  - [x] HIL 시뮬레이션 및 단위 검증 테스트 슈트(`tests/test_hil_automation.py`) 구축
- [x] **12.5. HIL 테스트 자동화 기술 입문 가이드 및 Reveal.js 세미나 슬라이드 제작**
  - [x] `docs/guides/09_hil_testbed_and_hardware_ci.md` (ko/en)
  - [x] `presentations/guide_09_hil_testbed_and_hardware_ci.html`
  - [x] `presentations/index.html` 슬라이드 포털 카드 추가
- [x] **12.6. Astro Starlight 기술 문서 포털 동기화 및 전체 검증**
  - [x] `scripts/sync_docs_to_starlight.py` 및 사이드바 갱신
  - [x] 전체 단위/통합 테스트 슈트(67개 이상) 100% 통과 확인

### Phase 13: Red Team 취약점 실습 연구소 (Exploitable Misconfiguration Lab)
- [x] **13.1. 전 계층 8대 취약점 분류체계 및 요구사항 설계 (Design-First)**
  - [x] `docs/requirements.md` & `docs/en/requirements.md`: `SRD-RED-001`~`008` 명세 추가
  - [x] `docs/threat_model.md` & `docs/en/threat_model.md`: Section 10 취약점 분류체계(Taxonomy) 수립
- [x] **13.2. Archify 기반 취약점 분류체계 및 공격 매트릭스 다이어그램 구축 (`docs/diagrams/`)**
  - [x] `redteam_misconfig_matrix`: 8대 설정 오류별 취약 침투 경로 vs 하드닝 차단 경로 아키텍처
  - [x] `redteam_exploit_lifecycle`: 취약 설정 발견 -> 공격 페이로드 주입 -> 시스템 장악 시퀀스
- [x] **13.3. Red Team 취약점 실습 연구소 프레임워크 구현 (`apps/redteam_lab/`, `tests/`)**
  - [x] `apps/redteam_lab/misconfig_scenarios.py`: 8대 취약 설정 및 익스플로잇 시뮬레이션 엔진
  - [x] `tests/test_misconfigurations.py`: 취약 환경(Exploited) vs 하드닝 환경(Blocked) 대조 단위 테스트 슈트
  - [x] `scripts/run_misconfig_lab.sh` 및 `humanoid.sh redteam`: 마스터 대화형 CLI 러너 연동
- [x] **13.4. 보안 설정 오류 방지 기술 가이드 및 Reveal.js 세미나 슬라이드 제작**
  - [x] `docs/guides/10_common_security_misconfigurations_and_exploits.md` (ko/en)
  - [x] `presentations/guide_10_common_security_misconfigurations_and_exploits.html`
  - [x] `presentations/index.html` 슬라이드 포털 카드 추가
- [x] **13.5. Astro Starlight 기술 문서 포털 동기화 및 전체 검증**
  - [x] `scripts/sync_docs_to_starlight.py` 및 사이드바 갱신
  - [x] 전체 단위/통합 테스트 슈트(78개 이상) 100% 통과 확인

### Phase 14: C/C++ 메모리 안전성 결함 및 암호학적 오용 익스플로잇 실습 연구소
- [x] **14.1. 메모리 안전성 및 암호 오용 요구사항 및 위협 모델 설계 (Design-First)**
  - [x] `docs/requirements.md` & `docs/en/requirements.md`: `SRD-MEM-001`~`003`, `SRD-CRYP-001`~`003` 요구사항 정의 완료
  - [x] `docs/threat_model.md` & `docs/en/threat_model.md`: Section 11 UAF, Stack Overflow, Double Free, ECB 누출, GCM Nonce 재사용, 타이밍 공격 위협 모델링 완료
- [x] **14.2. Archify 기반 메모리 안전성 및 암호 오용 시각화 다이어그램 구축 (`docs/diagrams/`)**
  - [x] `memory_safety_exploits`: Heap UAF 댕글링 포인터 오염 및 Stack Canary 감지 시퀀스 다이어그램
  - [x] `crypto_misuse_exploits`: AES-ECB 맵 윤곽선 누출 및 AES-GCM Nonce 재사용 키 복구 아키텍처 다이어그램
- [x] **14.3. 메모리 및 암호 취약점 시뮬레이션 엔진 및 단위 테스트 슈트 구현 (`apps/redteam_lab/`, `tests/`)**
  - [x] `apps/redteam_lab/memory_crypto_scenarios.py`: 6대 심층 메모리/암호 취약점 익스플로잇 및 하드닝 시뮬레이션
  - [x] `tests/test_memory_crypto_exploits.py`: 취약 모드(Exploited) vs 하드닝 모드(Blocked) 대조 단위 테스트 슈트
  - [x] `scripts/run_misconfig_lab.sh` 및 `humanoid.sh redteam`: 메모리/암호 시나리오 CLI 확장 연동
- [x] **14.4. 메모리 안전성 및 암호학적 오용 방어 기술 가이드 및 Reveal.js 세미나 슬라이드 제작**
  - [x] `docs/guides/11_memory_safety_and_cryptographic_exploits.md` (ko/en)
  - [x] `presentations/guide_11_memory_safety_and_cryptographic_exploits.html`
  - [x] `presentations/index.html` 슬라이드 포털 카드 11 추가
- [x] **14.5. Astro Starlight 기술 문서 포털 동기화 및 84개 이상 전체 테스트 검증**
  - [x] `scripts/sync_docs_to_starlight.py` 및 사이드바 갱신
  - [x] 전체 단위/통합 테스트 슈트(84개 전체 통과) 및 실습 연구소 100% 검증 통과

---

## 📝 변경 기록 (Changelog)

- **2026-10-31**:
  - **NVIDIA Jetson Linux R39.2.1 공식 규격 Secure Boot 파이프라인 완비**:
    - `<genericfuse>` XML (`configs/secureboot/fuse_config.xml`) 및 `gen_ekb.py` 기반 T234(Orin)/T264(Thor) EKB 이미지(`eks_t234.img`, `eks_t264.img`) 생성 파이프라인 구축.
    - 8KB NVDA BCH 컨테이너(`BCRT`) 암호화/서명(`scripts/sign_jetson_secureboot.sh`) 및 eFuse/EKB/UEFI db 4단계 변조 거부(Tamper-resistance) 검증.
  - **Linux 6.8 fTPM / OP-TEE Early Initcall 레이스 컨디션 해결**:
    - `drivers/tee/optee/core.c`를 `module_init` (level 6)에서 `subsys_initcall_sync` (level 4s)로 변경하는 커널 패치(`patches/kernel/0001-optee-init-before-ftpm-and-ima.patch`) 제작 및 `scripts/build_kernel.sh`에 통합.
    - `late_initcall` (level 7)에서 실행되는 `ima_init` 시점에 fTPM(`/dev/tpmrm0`)이 즉시 준비되어 `ima: No TPM chip found, activating TPM-bypass!` 결함을 원천 해결하고, 커널 부팅 단계부터 무결성 측정값이 Secure World fTPM PCR 10에 실시간 기록됨을 실검증.
  - **OP-TEE Test Suite (`xtest`) 빌드 및 Rootfs/Initramfs 통합**:
    - `scripts/build_tfa_optee.sh` 내 `build_optee_test` 함수 추가 (`xtest` 및 20개 테스트 TA 빌드 및 `build/firmware/` 스테이징).
    - `scripts/build_rootfs.sh` 및 `scripts/run_qemu.sh` Minimal/Ubuntu Rootfs에 `xtest`, 테스트 TA(`/lib/optee_armtz/`), 의존 라이브러리 자동 패키징 및 QEMU 셸 `xtest` 커맨드 인터페이스 구축.
    - QEMU TrustZone 부팅 시 패키징된 initrd 크기를 반영하는 Device Tree 동적 initrd 크기 계산(`generate_custom_dtb`) 구현으로 커널 패닉 방지.
  - **통합 마스터 CLI (`humanoid.sh`) 구현**:
    - 클론 직후 `setup` -> `build` -> `run` -> `verify` -> `attack` 전 과정을 단일 명령으로 통제하는 마스터 CLI 구축.
    - 전체 56개 단위/통합 테스트 슈트 100% 통과 확인 (56/56 OK).
- **2026-10-26**:
  - NVIDIA Jetson Tegra PKC Secure Boot 시뮬레이션 및 TrustZone Cold Boot 연동 완료:
    - QEMU PFLASH0(`flash0.bin`)을 통한 TF-A BL1/BL2/BL31 -> OP-TEE OS(Early fTPM TA) -> Linux Kernel(PSCI v1.1) 순차 연동 실기동 성공.
    - TF-A BL2 S-EL1 MMU 로깅 트랩 및 스택 확장 버그 픽스(`patches/tfa/0001-fix-qemu-bl2-mmu-and-stack.patch`).
    - SoftHSMv2 PKCS#11 RSA-3072(`SecureBootKey`) 기반 NVIDIA Jetson Tegra PKC 서명기(`scripts/sign_jetson_secureboot.sh`), SoC eFuse 모델(`configs/secureboot/tegra_fuses.json`), 512바이트 `NVD1` 인증 컨테이너 생성 및 변조 거부(Tamper-resistance) 검증.
    - 전체 46개 통합/단위 테스트(`tests/test_secureboot_chain.py` 포함) 100% 통과 확인 (46/46 OK).
  - Phase 6 완료: Secure World 기반 Cloud-Humanoid mTLS(`apps/mtls_client/`), OpenSSL 3.x PKCS#11 Provider 연동 TLS 1.3 상호 인증, TCG 원격 증명 에이전트 및 검증기(`apps/attestation_agent/`), CI/CD 파이프라인(`.github/workflows/ci_security_verify.yml`) 및 통합 테스트 슈트(`tests/test_secure_mtls.py`, 전체 39개 테스트 100% 통과) 구축 완료.
  - Phase 5 완료: 커널 보안 하드닝 및 EROFS + dm-verity 불변 루트 파일시스템 빌드 스크립트(`scripts/build_rootfs.sh`), SoftHSM PKCS#11 연동 Root Hash 서명 및 검증, IMA 정책 수립 및 자동화 검증 슈트(`tests/test_ftpm_ima.py`, 30/30 전체 테스트 100% 통과) 구축 완료.
  - Phase 4 완료: SoftHSMv2 기반 오프라인 키 관리 파이프라인(`keys_hsm/setup_softhsm.sh`), RFC 7512 PKCS#11 서명 헬퍼(`keys_hsm/sign_helper.sh`), 무평문 개인키 전수 감사 도구(`keys_hsm/audit_zero_keys.sh`) 및 자동화 테스트 슈트(`tests/test_hsm_keys.py`) 구축 완료.
  - Phase 3 완료: OP-TEE Core(`vexpress-qemu_armv8a`) 내 fTPM Early TA(`ms-tpm-20-ref`) 임베드(`tee-pager_v2.bin`), PKCS#11 TA(`fd02c9da-306c-48c7-a49c-bbd827ae86ee.ta`) 및 사용자 공간 클라이언트 라이브러리(`libteec.so`, `libckteec.so`), `tee-supplicant` 빌드 파이프라인 구축 완료.
  - 리눅스 커널 6.8 Noble 하드닝 빌드(`CONFIG_TCG_FTPM_TEE=y`, `CONFIG_TEE=y`, `CONFIG_OPTEE=y`, `CONFIG_EROFS_FS=y`, `CONFIG_IMA=y`) 로컬 컴파일 성공 및 서명 모듈 생성 완료.
  - QEMU 최소 런타임 램디스크(`initramfs_minimal.cpio.gz`) 내 `tee-supplicant` 및 fTPM 검증 자동화 연동.
  - Phase 3 종합 단위 테스트 슈트(`tests/test_ftpm_ima.py`) 구축 및 로컬 실검증(15/15 Pass) 100% 통과 확인.
- **2026-10-25**:
  - Phase 0 완료: 저장소 기초 설정(`.gitignore`, `README.md`, `AGENTS.md`) 및 마스터 설계 문서 완성(`roadmap_checklist.md`, `requirements.md`, `architecture.md`, `key_management_hsm.md`, `threat_model.md`).
  - Archify 전환: 모든 다이어그램을 검증 기반의 인터랙티브 HTML 아티팩트(`docs/diagrams/*.html`) 및 독립형 고화질 SVG(`docs/diagrams/*.svg`)로 생성 및 문서 임베드.
  - Starlight 문서화 포털: `linux-kernel-hardening-lab` 스타일의 사이버펑크 네온 테마를 적용한 Astro Starlight 포털(`starlight/`) 및 GitHub Pages 자동 배포 CI(`.github/workflows/deploy_docs.yml`) 구축 완료.
  - Phase 1 완료: VS Code Dev Container 및 Docker 빌드/캐시 환경 구축 완료 (`docker/Dockerfile`, `docker/docker-compose.yml`, `docker/entrypoint.sh`, `.devcontainer/devcontainer.json`, `scripts/env_container.sh`).
  - Phase 2 완료: NVIDIA L4T 공식 소스 확보 스크립트(`scripts/fetch_l4t_sources.sh`), Dual-Target 커널 설정 및 빌드 파이프라인(`configs/kernel/`, `scripts/build_kernel.sh`), TF-A & OP-TEE 빌드(`configs/optee/`, `scripts/build_tfa_optee.sh`), QEMU 실행 러너(`scripts/run_qemu.sh`) 및 검증 테스트(`tests/test_boot_optee.py`) 구축 완료.