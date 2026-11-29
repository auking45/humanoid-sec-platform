---
title: "휴머노이드 보안 플랫폼 (Humanoid Security Platform)"
description: "NVIDIA Jetson 휴머노이드 로봇을 위한 QEMU 기반 보안 하드닝 및 검증 플랫폼"
template: splash
hero:
  title: "Humanoid Security Platform"
  tagline: "NVIDIA Jetson 휴머노이드 로봇을 위한 QEMU 및 L4T 보안 검증 플랫폼 (OP-TEE, fTPM, EROFS dm-verity, Secure mTLS)"
  actions:
    - text: "빠른 시작 가이드"
      link: /humanoid-sec-platform/quick-start/
      icon: right-arrow
      variant: primary
    - text: "시스템 아키텍처"
      link: /humanoid-sec-platform/architecture/
      icon: open-book
      variant: secondary
    - text: "Archify 다이어그램"
      link: /humanoid-sec-platform/diagrams/
      icon: external
      variant: minimal
---

> **QEMU-based security verification & hardening platform for NVIDIA Jetson humanoid robots (L4T, OP-TEE, fTPM, dm-verity/IMA, PKCS#11 HSM, and Secure World mTLS).**

[![CI Security Verification](https://github.com/auking45/humanoid-sec-platform/actions/workflows/ci_security_verify.yml/badge.svg)](https://github.com/auking45/humanoid-sec-platform/actions/workflows/ci_security_verify.yml)
[![Deploy Documentation](https://github.com/auking45/humanoid-sec-platform/actions/workflows/deploy_docs.yml/badge.svg)](https://github.com/auking45/humanoid-sec-platform/actions/workflows/deploy_docs.yml)
[![Documentation Portal](https://img.shields.io/badge/Docs-Starlight%20Portal-00f0ff.svg)](https://auking45.github.io/humanoid-sec-platform/)
[![License: Apache-2.0](https://img.shields.io/badge/License-Apache_2.0-blue.svg)](https://github.com/auking45/humanoid-sec-platform/blob/main/LICENSE)
[![Dev Container](https://img.shields.io/badge/Dev%20Container-Ready-green?logo=visualstudiocode)](https://github.com/auking45/humanoid-sec-platform/blob/main/.devcontainer/devcontainer.json)

🌐 **[English Documentation](/humanoid-sec-platform/en/)** | **[공식 기술 문서 포털 (Starlight)](https://auking45.github.io/humanoid-sec-platform/)**

---

## 1. 개요 (Overview)

- **배경**: 차세대 휴머노이드 로봇은 AI 제어 컴퓨터(NVIDIA Jetson AGX Orin/Thor)를 탑재하고 물리 환경에서 직접 구동됨에 따라, 물리적 침해 및 공급망 공격, 비인가 제어 명령 주입 방지를 위한 **심층 방어(Defense-in-Depth)** 보안 아키텍처 필수 요구.
- **플랫폼 목적**: 실물 하드웨어 보드 없이도 CI/CD 파이프라인 및 로컬 개발 환경에서 NVIDIA JetPack(L4T) 기반 보안 설계를 100% 동일하게 에뮬레이션 및 사전 검증하는 QEMU `aarch64` (`virt` 머신) 기반 보안 검증 플랫폼.

---

## 2. 핵심 아키텍처 및 보안 기능 (Key Architecture & Features)

[![Humanoid Security Platform Architecture](/humanoid-sec-platform/diagrams/system_architecture.svg)](/humanoid-sec-platform/diagrams/system_architecture.html)
> 💡 *이미지 클릭 시 [Archify 인터랙티브 뷰어 (HTML)](/humanoid-sec-platform/diagrams/system_architecture.html)로 이동하여 테마 전환, 경로 트레이싱, 컴포넌트 포커스 기능 지원.*

- **공식 L4T 소스 기반 (Official L4T Source Integration)**:
  - NVIDIA JetPack 7.2.1 (Jetson Linux R39.2.1, Linux Kernel 6.8, Ubuntu 24.04 Noble, Jetson Thor & Orin) 공식 Kernel, OP-TEE, Sample Rootfs 기반 구축.
- **Dual-Target 커널 설정 체계**:
  - `[L4T 기본 defconfig]` + `[security_hardening.config]` + `[qemu_compat.config]` 분리 설계를 통해 실물 보드와 100% 보안 정책 호환성 유지.
- **OP-TEE 기반 fTPM & PKCS#11 TA**:
  - Microsoft Reference Implementation (`ms-tpm-20-ref`) fTPM TA 및 OP-TEE `pkcs11` TA 탑재, QEMU 가상 RPMB 스토리지 연동.
- **스토리지 및 런타임 무결성 (EROFS + dm-verity + IMA)**:
  - 고성능 압축 읽기 전용 파일시스템(`EROFS`) + `dm-verity` 블록 해시 트리 암호 서명 검증.
  - 리눅스 `IMA`를 통한 실행 바이너리 무결성 측정 및 fTPM PCR 10 확장 기록.
- **Zero Plaintext Key 정책 & SoftHSMv2**:
  - 코드베이스 내 평문 개인키(`.pem`, `.key`) 저장 전면 배제.
  - 오프라인 서명키는 SoftHSMv2(PKCS#11) 토큰 내부 생성 및 RFC 7512 `pkcs11:` URI 참조.
- **Secure World 기반 Cloud-Humanoid mTLS**:
  - Normal World 파일시스템에 개인키 비노출 원칙 준수.
  - OP-TEE PKCS#11 TA 내부 장치 키 격리 보관 및 OpenSSL 3.x Provider 연동 상호 인증 수행.
- **양자 내성 암호 (PQC Hybrid)**:
  - NIST FIPS 203 (`ML-KEM-768`) 하이브리드 TLS 1.3 키 교환 및 FIPS 204 (`ML-DSA-65`) + RSA-3072 듀얼 서명 검증 체계.
- **기능 안전 & Secure World 긴급 제동 킬스위치**:
  - Normal World 커널 장악 시에도 OP-TEE 전용 Secure GPIO 릴레이와 Watchdog FIQ로 50ms 이내 Safe Torque-Off(STO) 물리 전원 차단 보장.
- **A/B 듀얼 슬롯 안전 OTA & eMMC RPMB 안티롤백**:
  - 3-Strike 부팅 검증 자동 폴백 상태 머신 및 eMMC RPMB 하드웨어 단조 카운터(SVN) 기반 다운그레이드 공격 차단.
- **물리 하드웨어 HIL 테스트베드 & Red Team 취약점 실습 연구소**:
  - USB 4채널 릴레이 + UART 5대 보안 체크포인트 자동 검증 파이프라인 (`./humanoid.sh hil`).
  - 8대 아키텍처 설정 오류 + 6대 C/C++ 메모리 안전성 및 암호 오용(총 14대) 실증 연구소 (`./humanoid.sh redteam`).

---

## 3. 빠른 시작 (Quick Start)

### 3.1. 사전 준비 (Prerequisites)
- Docker 24.0+ 및 Docker Compose v2.x
- VS Code 및 [Dev Containers 확장 프로그램](https://marketplace.visualstudio.com/items?itemName=ms-vscode-remote.remote-containers) (권장)

### 3.2. VS Code Dev Container 실행 (권장)
1. VS Code에서 본 레포지토리 오픈.
2. `F1` 키 입력 후 `Dev Containers: Reopen in Container` 선택.
3. 컨테이너 내부 자동 구성 완료:
   - `aarch64-linux-gnu-gcc` 크로스 툴체인
   - QEMU `aarch64` 에뮬레이터 (`virt` 머신, RPMB 가상화)
   - SoftHSMv2, `tpm2-tools`, `erofs-utils`, `ccache` (20GB 캐시 볼륨)

### 3.3. 통합 마스터 CLI (`./humanoid.sh`) 원클릭 실행
- 저장소 클론 직후 밑바닥(Scratch)부터 **키 프로비저닝 → L4T 소스 확보 → TF-A/OP-TEE/커널/EROFS 빌드 → Secure Boot 서명 → QEMU 부팅 검증 → 84개 자동화 테스트, 13대 공격 데모, 14대 Red Team 취약점 연구소, HIL 테스트**까지 `./humanoid.sh` 단일 명령어로 제어함.

```bash
# 1. Scratch부터 전체 환경 구축 + 빌드 + 부팅 실검증 + 전체 테스트/공격 데모 원클릭 실행 (Minimal 프로필)
./humanoid.sh all --minimal

# 2. 공식 L4T R39.2.1 Ubuntu 24.04 LTS (dm-verity + OverlayFS) 전체 빌드 및 E2E 검증
./humanoid.sh all --ubuntu

# 3. 대화형 QEMU 보안 셸 즉시 기동 (Ubuntu 24.04 LTS / Minimal 선택)
./humanoid.sh run --ubuntu
./humanoid.sh run --minimal

# 4. 전체 84개 테스트 슈트, 13대 공격 시뮬레이션(ATK-01~13), 14대 Red Team 연구소, HIL 검증 실행
./humanoid.sh verify
./humanoid.sh attack
./humanoid.sh redteam
./humanoid.sh hil

# 5. 현재 빌드 아티팩트, HSM 토큰 키, eFuse 상태 점검
./humanoid.sh status
```

---

## 4. 디렉토리 구조 (Directory Layout)

```text
.
├── AGENTS.md                       # AI 에이전트 작업 지침, 아키텍처 요약 및 커밋/문서화 원칙
├── README.md                       # 프로젝트 소개, 빠른 시작, 아키텍처 개요
├── .gitignore                      # 캐시, 빌드 아티팩트, 평문 키 제외 설정
├── .devcontainer/                  # VS Code Dev Container 정의
├── docker/                         # 빌드 및 CI 공용 Dockerfile & Compose
├── docs/                           # 마스터 체크리스트, SRD, 아키텍처, 키 관리, 위협 모델 (국문)
│   ├── en/                         # 영문 공식 문서 (English Documentation)
│   └── diagrams/                   # Archify 검증 다이어그램 (JSON-IR, HTML, SVG)
├── starlight/                      # Astro Starlight 공식 기술 문서 포털 (사이버펑크 네온 테마)
├── tools/
│   └── archify/                    # Archify CLI 렌더러 및 SVG 추출 도구
├── scripts/                        # 소스 다운로드, 빌드, QEMU 실행 래퍼
├── configs/                        # 커널 및 OP-TEE 빌드 설정 fragments
├── keys_hsm/                       # SoftHSMv2 토큰 초기화 및 PKCS#11 서명 헬퍼
├── apps/                           # mTLS 클라이언트 및 Attestation 에이전트 소스
└── tests/                          # QEMU 기반 pytest E2E 보안 자동화 검증
```

---

## 5. 상세 기술 가이드 및 세미나 발표 슬라이드 (Guides & Presentations)

### 5.1. 보안 입문 & 핵심 기술 가이드
| 기술 주제 | 국문 가이드 | 영문 가이드 | 세미나 발표 슬라이드 (Reveal.js) |
| :--- | :--- | :--- | :--- |
| **01. 키 관리와 PKCS#11** | [01_key_management_and_pkcs11.md](/humanoid-sec-platform/guides/01-key-management-and-pkcs11/) | [01_key_management_and_pkcs11.md](/humanoid-sec-platform/en/guides/01-key-management-and-pkcs11/) | [guide_01_key_management_and_pkcs11.html](/humanoid-sec-platform/presentations/guide_01_key_management_and_pkcs11.html) |
| **02. ARM TrustZone & fTPM** | [02_trustzone_and_ftpm.md](/humanoid-sec-platform/guides/02-trustzone-and-ftpm/) | [02_trustzone_and_ftpm.md](/humanoid-sec-platform/en/guides/02-trustzone-and-ftpm/) | [guide_02_trustzone_and_ftpm.html](/humanoid-sec-platform/presentations/guide_02_trustzone_and_ftpm.html) |
| **03. 리눅스 커널 하드닝** | [03_linux_kernel_hardening.md](/humanoid-sec-platform/guides/03-linux-kernel-hardening/) | [03_linux_kernel_hardening.md](/humanoid-sec-platform/en/guides/03-linux-kernel-hardening/) | [guide_03_linux_kernel_hardening.html](/humanoid-sec-platform/presentations/guide_03_linux_kernel_hardening.html) |
| **04. 스토리지 무결성 & dm-verity** | [04_storage_integrity_verity.md](/humanoid-sec-platform/guides/04-storage-integrity-verity/) | [04_storage_integrity_verity.md](/humanoid-sec-platform/en/guides/04-storage-integrity-verity/) | [guide_04_storage_integrity_verity.html](/humanoid-sec-platform/presentations/guide_04_storage_integrity_verity.html) |
| **05. 런타임 원격 증명 & mTLS** | [05_runtime_attestation_and_mtls.md](/humanoid-sec-platform/guides/05-runtime-attestation-and-mtls/) | [05_runtime_attestation_and_mtls.md](/humanoid-sec-platform/en/guides/05-runtime-attestation-and-mtls/) | [guide_05_runtime_attestation_and_mtls.html](/humanoid-sec-platform/presentations/guide_05_runtime_attestation_and_mtls.html) |
| **06. 양자 내성 암호 (PQC/Hybrid)** | [06_post_quantum_cryptography_pqc.md](/humanoid-sec-platform/guides/06-post-quantum-cryptography-pqc/) | [06_post_quantum_cryptography_pqc.md](/humanoid-sec-platform/en/guides/06-post-quantum-cryptography-pqc/) | [guide_06_post_quantum_cryptography_pqc.html](/humanoid-sec-platform/presentations/guide_06_post_quantum_cryptography_pqc.html) |
| **07. 기능 안전 & 긴급 제동 킬스위치** | [07_functional_safety_and_emergency_killswitch.md](/humanoid-sec-platform/guides/07-functional-safety-and-emergency-killswitch/) | [07_functional_safety_and_emergency_killswitch.md](/humanoid-sec-platform/en/guides/07-functional-safety-and-emergency-killswitch/) | [guide_07_functional_safety_and_emergency_killswitch.html](/humanoid-sec-platform/presentations/guide_07_functional_safety_and_emergency_killswitch.html) |
| **08. 보안 A/B OTA & 롤백 방지** | [08_secure_ab_ota_and_anti_rollback.md](/humanoid-sec-platform/guides/08-secure-ab-ota-and-anti-rollback/) | [08_secure_ab_ota_and_anti_rollback.md](/humanoid-sec-platform/en/guides/08-secure-ab-ota-and-anti-rollback/) | [guide_08_secure_ab_ota_and_anti_rollback.html](/humanoid-sec-platform/presentations/guide_08_secure_ab_ota_and_anti_rollback.html) |
| **09. 물리 하드웨어 HIL 테스트베드** | [09_hil_testbed_and_hardware_ci.md](/humanoid-sec-platform/guides/09-hil-testbed-and-hardware-ci/) | [09_hil_testbed_and_hardware_ci.md](/humanoid-sec-platform/en/guides/09-hil-testbed-and-hardware-ci/) | [guide_09_hil_testbed_and_hardware_ci.html](/humanoid-sec-platform/presentations/guide_09_hil_testbed_and_hardware_ci.html) |
| **10. 8대 보안 설정 오류 & 익스플로잇** | [10_common_security_misconfigurations_and_exploits.md](/humanoid-sec-platform/guides/10-common-security-misconfigurations-and-exploits/) | [10_common_security_misconfigurations_and_exploits.md](/humanoid-sec-platform/en/guides/10-common-security-misconfigurations-and-exploits/) | [guide_10_common_security_misconfigurations_and_exploits.html](/humanoid-sec-platform/presentations/guide_10_common_security_misconfigurations_and_exploits.html) |
| **11. 메모리 안전성 & 암호 오용 익스플로잇** | [11_memory_safety_and_cryptographic_exploits.md](/humanoid-sec-platform/guides/11-memory-safety-and-cryptographic-exploits/) | [11_memory_safety_and_cryptographic_exploits.md](/humanoid-sec-platform/en/guides/11-memory-safety-and-cryptographic-exploits/) | [guide_11_memory_safety_and_cryptographic_exploits.html](/humanoid-sec-platform/presentations/guide_11_memory_safety_and_cryptographic_exploits.html) |
| **전체 세미나 허브 포털** | - | - | [📊 presentations/index.html](/humanoid-sec-platform/presentations/index.html) |

### 5.2. 설계 및 아키텍처 명세서
| 문서명 | 국문 (Korean) | 영문 (English) |
| :--- | :--- | :--- |
| **마스터 실행 체크리스트** | [roadmap_checklist.md](/humanoid-sec-platform/roadmap-checklist/) | [roadmap_checklist.md](/humanoid-sec-platform/en/roadmap-checklist/) |
| **E2E 검증 & 공격 실습 가이드** | [e2e_verification_guide.md](/humanoid-sec-platform/e2e-verification-guide/) | [e2e_verification_guide.md](/humanoid-sec-platform/en/e2e-verification-guide/) |
| **공격 시나리오 및 다계층 방어 가이드** | [attack_defense_guide.md](/humanoid-sec-platform/attack-defense-guide/) | [attack_defense_guide.md](/humanoid-sec-platform/en/attack-defense-guide/) |
| **물리 보드 배포 & 플래싱 가이드** | [hardware_deployment_guide.md](/humanoid-sec-platform/hardware-deployment-guide/) | [hardware_deployment_guide.md](/humanoid-sec-platform/en/hardware-deployment-guide/) |
| **보안 요구사항 명세서** | [requirements.md](/humanoid-sec-platform/requirements/) | [requirements.md](/humanoid-sec-platform/en/requirements/) |
| **시스템 아키텍처 명세서** | [architecture.md](/humanoid-sec-platform/architecture/) | [architecture.md](/humanoid-sec-platform/en/architecture/) |
| **키 관리 및 HSM/mTLS 아키텍처** | [key_management_hsm.md](/humanoid-sec-platform/key-management-hsm/) | [key_management_hsm.md](/humanoid-sec-platform/en/key-management-hsm/) |
| **휴머노이드 위협 모델링** | [threat_model.md](/humanoid-sec-platform/threat-model/) | [threat_model.md](/humanoid-sec-platform/en/threat-model/) |
| **Archify 다이어그램 컬렉션** | [docs/diagrams/](/humanoid-sec-platform/diagrams/) | [docs/diagrams/](/humanoid-sec-platform/diagrams/) |

---

## 6. 라이선스 (License)

본 프로젝트는 [Apache-2.0 License](https://github.com/auking45/humanoid-sec-platform/blob/main/LICENSE) 하에 배포됨.