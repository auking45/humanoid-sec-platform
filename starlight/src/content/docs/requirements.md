---
title: "보안 요구사항 정의서 (SRD)"
description: "부팅 체인, 커널, TEE, 무결성 측정, HSM 및 통신 보안 요구사항 상세 명세"
---

> **Document ID**: `SRD-HSEC-2026-V1`  
> **Target Platform**: NVIDIA Jetson Humanoid Platform (QEMU aarch64 virt verification & L4T 6.x)  
> **Status**: Approved / Baseline

---

## 1. 개요 (Overview)

- **문서 목적**: 휴머노이드 로봇 제어 시스템을 위한 종합 보안 요구사항 명세서(System Security Requirements Document, SRD).
- **보안 범위**: 하드웨어 루트 오브 트러스트(RoT)부터 운영체제(OS), 런타임 무결성 검증, 암호키 관리, 클라우드 양방향 mTLS 통신에 이르는 전 생명주기 보안 요구사항 정의 및 허용 기준/테스트 산출물 매핑.

### 요구사항 식별자(ID) 체계
- `SRD-BOOT-xxx`: 부팅 체인 및 신뢰 체인(Chain of Trust) 요구사항
- `SRD-KERN-xxx`: 커널 하드닝 및 보안 서브시스템 요구사항
- `SRD-TEE-xxx`: ARM TrustZone, OP-TEE 및 fTPM 요구사항
- `SRD-STOR-xxx`: 스토리지 무결성 및 불변 파일시스템(EROFS/dm-verity) 요구사항
- `SRD-MEAS-xxx`: 런타임 측정(IMA) 및 원격 증명(Remote Attestation) 요구사항
- `SRD-HSM-xxx`: 키 계층, HSM(SoftHSMv2) 및 무평문 키(Zero-Plaintext) 요구사항
- `SRD-COMM-xxx`: Secure World 연동 mTLS 보안 통신 요구사항
- `SRD-PQC-xxx`: 양자 내성 암호(PQC) 및 하이브리드 키 교환/서명 요구사항
- `SRD-SAFE-xxx`: 기능 안전 및 Secure World 긴급 제동 킬스위치(Fail-Safe Kill-Switch) 요구사항
- `SRD-OTA-xxx`: A/B 듀얼 슬롯 안전 OTA 및 eMMC RPMB 안티롤백 복구 요구사항
- `SRD-HIL-xxx`: 물리 하드웨어 HIL(Hardware-in-the-Loop) 테스트 자동화 및 릴레이 제어 요구사항
- `SRD-RED-xxx`: Red Team 취약점 실습 연구소 및 보안 설정 오류(Misconfiguration) 탐지 요구사항
- `SRD-MEM-xxx`: C/C++ 메모리 안전성 결함(Heap UAF, Stack Overflow, Double Free) 방어 요구사항
- `SRD-CRYP-xxx`: 암호학적 오용(ECB Mode, Nonce Reuse, Timing Attack) 탐지 및 방어 요구사항
- `SRD-ENV-xxx`: 개발 및 빌드 환경(DevContainer, CI/CD) 요구사항

---

## 2. 보안 요구사항 상세 명세

### 2.1. 부팅 체인 및 Secure Boot (`SRD-BOOT`)

| ID | 요구사항 명칭 | 중요도 | 상세 내용 | 검증 기준 (Acceptance Criteria) | 검증 테스트 |
| :---: | :--- | :---: | :--- | :--- | :---: |
| **SRD-BOOT-001** | Root of Trust 기반 검증 체인 | **MUST** | 시스템 부팅은 변조 불가능한 RoT(QEMU Secure ROM/Jetson BootROM)에서 시작하여 TF-A BL31, OP-TEE Core, Linux 커널 순으로 암호 서명 연속 검증 필수. | 서명 미검증 또는 변조 바이너리 로드 시 부팅 즉각 중단. | `tests/test_boot_optee.py`, `tests/test_secureboot_chain.py` |
| **SRD-BOOT-002** | Secure World / Normal World 격리 | **MUST** | ARM TrustZone 기술을 적용하여 Secure World(EL3, S-EL1, S-EL0)와 Normal World(NS-EL1, NS-EL0) 간 하드웨어 메모리 및 레지스터 격리 보장. | Normal World에서 Secure World 메모리 영역 접근 시 SError/Abort 발생 확인. | `tests/test_boot_optee.py` |
| **SRD-BOOT-003** | 롤백 방지 (Anti-Rollback) | **SHOULD** | 부팅 펌웨어는 단조 증가 카운터 또는 보안 버전을 확인하여 취약한 구버전 펌웨어로의 다운그레이드 원천 차단. | 낮은 보안 버전 바이너리 플래시 시도 시 로더 단계 거부. | 시뮬레이션 테스트 |
| **SRD-BOOT-004** | NVIDIA Tegra PKC Secure Boot 컨테이너 검증 | **MUST** | NVIDIA Jetson 하드웨어 온칩 퓨즈(`PKC_HASH`) 및 512바이트 `NVD1` 인증 컨테이너 헤더 검증. SoftHSM RSA-3072 서명 및 퓨즈 해시 일치 확인. | 1바이트 페이로드 변조 또는 불일치 퓨즈 주입 시 부팅 즉각 거절(`SECURE_BOOT_VIOLATION`). | `tests/test_secureboot_chain.py` |
| **SRD-BOOT-005** | TrustZone Cold Boot 통합 시퀀스 | **MUST** | PFLASH0(`flash0.bin`) 펌웨어 기반 TF-A BL1/BL2/BL31 -> OP-TEE OS(Early fTPM TA) -> Linux Kernel(PSCI v1.1) 순차 연동 콜드 부팅 보장. | UART1 OP-TEE fTPM 초기화 및 UART0 Linux `/dev/tee0`, `/dev/tpmrm0` 디바이스 바인딩 성공. | `tests/test_secureboot_chain.py` |

---

### 2.2. 커널 하드닝 (`SRD-KERN`)

| ID | 요구사항 명칭 | 중요도 | 상세 내용 | 검증 기준 (Acceptance Criteria) | 검증 테스트 |
| :---: | :--- | :---: | :--- | :--- | :---: |
| **SRD-KERN-001** | KSPP 권고 보안 설정 적용 | **MUST** | KSPP 권고에 따라 주소 공간 난수화(KASLR), 스택 보호(`CONFIG_STACKPROTECTOR_STRONG`), 엄격한 메모리 쓰기 금지(W^X) 강제 적용. | 커널 `.config` 파라미터 검증 및 부팅 후 보안 속성 확인. | `tests/test_boot_optee.py` |
| **SRD-KERN-002** | 강제 커널 모듈 서명 | **MUST** | 동적 로드되는 모든 커널 모듈(`.ko`)은 승인된 키로 서명되어야 하며 미서명 모듈 적재 전면 차단 (`CONFIG_MODULE_SIG_FORCE=y`). | 미서명 또는 변조 모듈 `insmod` 시 `-EKEYREJECTED` 오류 반환 및 로드 거절. | `tests/test_boot_optee.py` |
| **SRD-KERN-003** | Dual-Target 호환성 설계 | **MUST** | QEMU 검증용 커널 설정과 실제 NVIDIA Jetson 보드용 커널 설정 간 동일 보안 베이스라인(`security_hardening.config`) 공유. | `merge_config.sh`를 통해 보드 타겟과 QEMU 타겟이 동일 보안 config 상속. | 빌드 검증 |

---

### 2.3. ARM TrustZone & OP-TEE / fTPM (`SRD-TEE`)

| ID | 요구사항 명칭 | 중요도 | 상세 내용 | 검증 기준 (Acceptance Criteria) | 검증 테스트 |
| :---: | :--- | :---: | :--- | :--- | :---: |
| **SRD-TEE-001** | OP-TEE OS 통합 | **MUST** | S-EL1에서 동작하는 OP-TEE OS를 구동하고, Normal World 리눅스와 TEE SMC 인터페이스를 통해 신뢰 실행 환경(TEE) 제공. | 리눅스 `/dev/tee0`, `/dev/teepriv0` 인식 및 `tee-supplicant` 데몬 정상 구동. | `tests/test_boot_optee.py` |
| **SRD-TEE-002** | fTPM (Firmware TPM) TA 구현 | **MUST** | OP-TEE 내부에서 Microsoft Reference (`ms-tpm-20-ref`) fTPM TA 구동 및 리눅스 커널(`CONFIG_TCG_FTPM_TEE`)에 표준 TPM 2.0 인터페이스 노출. | `/dev/tpmrm0`, `/dev/tpm0` 생성 및 `tpm2_getcap` 질의 성공. | `tests/test_ftpm_ima.py` |
| **SRD-TEE-003** | 가상 RPMB 지속 스토리지 | **MUST** | fTPM의 NVRAM 상태 및 Secure Storage 데이터는 가상 eMMC RPMB 파티션에 암호화 보관되어 재부팅 후에도 영속 유지 보장. | QEMU 재부팅 후에도 fTPM NV 인덱스 및 PCR 상태 보존 검증. | `tests/test_ftpm_ima.py` |
| **SRD-TEE-004** | OP-TEE PKCS#11 TA 지원 | **MUST** | Secure World 내 암호화 키 격리 생성/운용을 위해 `CFG_PKCS11_TA=y` 탑재 및 사용자 공간 `libckteec.so` 연동 제공. | `pkcs11-tool --module /usr/lib/libckteec.so -L`로 토큰 슬롯 목록 정상 조회. | `tests/test_boot_optee.py` |

---

### 2.4. 스토리지 무결성 & 불변 파일시스템 (`SRD-STOR`)

| ID | 요구사항 명칭 | 중요도 | 상세 내용 | 검증 기준 (Acceptance Criteria) | 검증 테스트 |
| :---: | :--- | :---: | :--- | :--- | :---: |
| **SRD-STOR-001** | Read-Only EROFS 루트 파일시스템 | **MUST** | 운영체제 루트 파일시스템(Rootfs)은 읽기 전용 EROFS로 구성하여 런타임 쓰기 공격 차단. | 루트 마운트 Read-Only 설정 확인 및 임의 파일 쓰기 시도 차단. | `tests/test_ftpm_ima.py` |
| **SRD-STOR-002** | dm-verity 블록 무결성 검증 | **MUST** | 커널은 `dm-verity`를 통해 EROFS 스토리지의 모든 데이터 블록을 읽을 때마다 암호 해시 트리로 실시간 무결성 검증. | 디스크 이미지 1바이트 임의 변조 시 커널 I/O Error 발생 및 접근 차단. | `tests/test_ftpm_ima.py` |
| **SRD-STOR-003** | Root Hash 암호학적 서명 | **MUST** | dm-verity 머클 트리의 최상위 Root Hash는 오프라인 키로 서명되며, Initramfs는 내장 인증서로 서명 검증 후 마운트. | 변조된 Root Hash 또는 불일치 서명 주입 시 마운트 거부 및 부팅 중단. | `tests/test_ftpm_ima.py` |
| **SRD-STOR-004** | 듀얼 프로파일 Rootfs 및 OverlayFS 전환 | **MUST** | CI용 고속 검증 프로파일(`--minimal`)과 공식 L4T Ubuntu 24.04 Rootfs + OverlayFS 프로파일(`--ubuntu`, 읽기 전용 dm-verity `lowerdir` + 쓰기 가능 `upperdir` 결합 후 `switch_root`)을 모두 지원. | `--ubuntu` 부팅 시 dm-verity 검증 통과 후 OverlayFS 마운트 및 Ubuntu 24.04 사용자 공간(`dpkg`/`bash`) 정상 진입 확인. | `tests/test_secureboot_chain.py` |

---

### 2.5. 런타임 무결성 측정 및 원격 증명 (`SRD-MEAS`)

| ID | 요구사항 명칭 | 중요도 | 상세 내용 | 검증 기준 (Acceptance Criteria) | 검증 테스트 |
| :---: | :--- | :---: | :--- | :--- | :---: |
| **SRD-MEAS-001** | IMA (Integrity Measurement Architecture) | **MUST** | 커널 IMA 서브시스템을 활성화하여 실행 바이너리 및 동적 라이브러리 해시를 fTPM PCR 10에 순차 확장(Extend) 기록. | 바이너리 실행 시 `/sys/kernel/security/ima/runtime_measurements` 기록 및 PCR 10 갱신 확인. | `tests/test_ftpm_ima.py` |
| **SRD-MEAS-002** | Remote Attestation 증명 패키징 | **MUST** | fTPM AK(Attestation Key) 기반 Quote 및 IMA 로그를 수집하여 서명된 원격 증명 리포트 패키징 및 Verifier 검증 제공. | `apps/attestation_agent` 생성 Quote의 원격 검증기 서명 검증 성공. | `tests/test_secure_mtls.py` |

---

### 2.6. 키 관리 및 HSM (`SRD-HSM`)

| ID | 요구사항 명칭 | 중요도 | 상세 내용 | 검증 기준 (Acceptance Criteria) | 검증 테스트 |
| :---: | :--- | :---: | :--- | :--- | :---: |
| **SRD-HSM-001** | Zero-Plaintext Key 정책 | **MUST** | 코드베이스 및 커밋 히스토리에 어떤 경우에도 평문 개인키(`.pem`, `.key`) 저장 전면 배제. | Git 커밋 검사 및 CI 보안 감사 통과. | CI 파이프라인 |
| **SRD-HSM-002** | SoftHSMv2 PKCS#11 오프라인 서명 | **MUST** | 빌드/서명용 모든 개인키는 SoftHSMv2 토큰 내부에서 생성되고 RFC 7512 PKCS#11 URI로만 접근 허용. | 키 생성 스크립트의 토큰 내 키 생성 및 `pkcs11:` URI 서명 동작 확인. | `keys_hsm/setup_softhsm.sh` |
| **SRD-HSM-003** | 하드웨어 HSM 투명 마이그레이션 | **SHOULD** | PKCS#11 표준 규격을 준수하여 환경변수(`PKCS11_MODULE_PATH`, `PKCS11_URI`) 변경만으로 물리 HSM 전환 지원. | 모듈 경로 및 URI 교체만으로 서명 파이프라인 무수정 유지. | 단위 테스트 |

---

### 2.7. Secure World 기반 통신 보안 (`SRD-COMM`)

| ID | 요구사항 명칭 | 중요도 | 상세 내용 | 검증 기준 (Acceptance Criteria) | 검증 테스트 |
| :---: | :--- | :---: | :--- | :--- | :---: |
| **SRD-COMM-001** | Secure World 격리 클라이언트 개인키 | **MUST** | 로봇-클라우드 상호 인증(mTLS)용 장치 개인키는 Normal World 파일시스템에 존재하지 않고 OP-TEE PKCS#11 TA 내부에만 격리 보관. | Normal World 스토리지 내 클라이언트 개인키 파일 비존재 확인. | `tests/test_secure_mtls.py` |
| **SRD-COMM-002** | OpenSSL 3.x Provider 기반 연동 | **MUST** | mTLS 클라이언트는 OpenSSL 3.x `pkcs11-provider`를 활용하여 TLS 핸드셰이크 서명 연산을 Secure World 내부로 위임 수행. | TLS 1.3 mTLS 연결 성공 및 Secure SRAM 서명 위임 로그 확인. | `tests/test_secure_mtls.py` |

---

### 2.9. 양자 내성 암호 및 하이브리드 보안 (`SRD-PQC`)

| ID | 요구사항 명칭 | 중요도 | 상세 내용 | 검증 기준 (Acceptance Criteria) | 검증 테스트 |
| :---: | :--- | :--- :| :--- | :--- | :---: |
| **SRD-PQC-001** | Hybrid Quantum-Safe TLS 1.3 키 교환 | **MUST** | 로봇-클라우드 간 mTLS 통신은 고전 ECDH(X25519)와 양자 내성 KEM(ML-KEM-768 / Kyber768)을 결합한 하이브리드 키 교환을 수행하여 HNDL 공격 방어. | 도청 패킷에 대해 고전 키 유출 가정 시에도 세션 암호문 복호화 불가 검증. | `tests/test_attack_scenarios.py` (`ATK-11`), `tests/test_secure_mtls.py` |
| **SRD-PQC-002** | Dual-Verification 펌웨어 및 스토리지 서명 | **MUST** | dm-verity Roothash 및 커널 모듈에 대해 고전 서명(RSA-3072)과 격자 기반 양자 서명(ML-DSA-65 / Dilithium3)을 동시 인가하는 이중 서명 구조 강제. | 두 서명 중 하나라도 위조/누락 시 마운트 및 모듈 적재 즉시 거절. | `tests/test_attack_scenarios.py`, `keys_hsm/sign_helper.sh` |
| **SRD-PQC-003** | 양자 내성 런타임 증명 (PQC Attestation) | **SHOULD** | fTPM PCR 10 해시 로그 및 Quote 페이로드를 양자 내성 서명 알고리즘으로 캡슐화하여 클라우드 검증 서버로 안전하게 바인딩. | PQC 서명 기반 Attestation 번들 검증 성공 확인. | `tests/test_secure_mtls.py` |

---

### 2.10. 기능 안전 및 긴급 제동 킬스위치 (`SRD-SAFE`)

| ID | 요구사항 명칭 | 중요도 | 상세 내용 | 검증 기준 (Acceptance Criteria) | 검증 테스트 |
| :---: | :--- | :---: | :--- | :--- | :--- :|
| **SRD-SAFE-001** | Secure World 모터 릴레이 물리 차단 제어 | **MUST** | 로봇 관절 모터 구동 전원(Relay/Enable GPIO)은 Normal World Linux가 아닌 OP-TEE Secure World Trusted Application(`safety_killswitch_ta`)의 전용 보안 GPIO/FIQ 라인으로만 제어 보장. | Normal World 리눅스 루트 권한자가 `/dev/mem` 또는 sysfs 조작으로 모터 전원을 복구할 수 없음 검증. | `tests/test_attack_scenarios.py` (`ATK-12`) |
| **SRD-SAFE-002** | 하드웨어 Secure Watchdog 기반 Fail-Safe 트리거 | **MUST** | Normal World 커널이 fTPM 이상, IMA 불일치, 또는 커널 패닉/루트킷 침해로 인해 하트비트를 미갱신할 경우 Secure Watchdog이 모터를 즉시 안전 제동(Safe Stop / Torque-Off). | 하트비트 타임아웃(200ms) 초과 시 Secure World 인터럽트에 의한 자동 모터 전원 차단 검증. | `tests/test_attack_scenarios.py` (`ATK-12`) |
| **SRD-SAFE-003** | 클라우드 관제 센터 암호 서명 기반 긴급 정지 (E-Stop) | **MUST** | 관제 센터가 긴급 정지 명령 발행 시, OP-TEE 내부에서 관제 CA 서명 및 신선도(Nonce)를 검증하고 즉각 물리 모터 차단 및 Normal World 코어 정지(PSCI CPU Freeze). | 서명되지 않은 악성 E-Stop 명령 거절 및 정당한 E-Stop 수신 시 50ms 이내 모터 차단. | `tests/test_attack_scenarios.py` (`ATK-12`) |

---

### 2.11. A/B 듀얼 슬롯 안전 OTA 및 안티롤백 (`SRD-OTA`)

| ID | 요구사항 명칭 | 중요도 | 상세 내용 | 검증 기준 (Acceptance Criteria) | 검증 테스트 |
| :---: | :--- | :---: | :--- | :--- | :--- :|
| **SRD-OTA-001** | A/B 듀얼 슬롯 무중단 업데이트 & 자동 롤백 | **MUST** | 시스템 스토리지를 Slot A와 Slot B로 분할하여 비활성 슬롯에 신규 OS/커널을 배포하고, 부팅 무결성(dm-verity/부트로더) 실패 시 이전 정상 슬롯으로 자동 복구(Fallback). | 손상된 신규 슬롯 부팅 시도시 3회 재시도 후 즉각 이전 정상 슬롯 자동 롤백. | `tests/test_attack_scenarios.py` (`ATK-13`) |
| **SRD-OTA-002** | eMMC RPMB 하드웨어 안티롤백 버전 강제 | **MUST** | OP-TEE 보안 스토리지(eMMC RPMB) 내부의 하드웨어 모노토닉 보안 카운터(SVN, Security Version Number)를 확인하여, 현재보다 낮은 버전의 취약한 펌웨어 설치 전면 거절. | 낮은 보안 버전 바이너리 업데이트 시도 시 RPMB 카운터 검증 실패로 업데이트 즉각 거절 (`ROLLBACK_DETECTED`). | `tests/test_attack_scenarios.py` (`ATK-13`) |
| **SRD-OTA-003** | OTA 페이로드 이중 서명 암호학적 검증 | **MUST** | OTA 번들은 관제 CA의 RSA-3072 서명과 PQC ML-DSA-65 서명을 동시에 포함해야 하며, 복호화 전 메타데이터 및 페이로드 무결성을 TEE 연동 헬퍼로 검증. | 1바이트 변조 또는 서명 누락 패키지 설치 시도시 서명 불일치로 압축 해제 거절. | `tests/test_attack_scenarios.py` (`ATK-13`) |

---

### 2.12. 물리 하드웨어 HIL 테스트 자동화 및 릴레이 제어 (`SRD-HIL`)

| ID | 요구사항 명칭 | 중요도 | 상세 내용 | 검증 기준 (Acceptance Criteria) | 검증 테스트 |
| :---: | :--- | :---: | :--- | :--- | :--- :|
| **SRD-HIL-001** | USB 릴레이 기반 물리 전원 및 Force Recovery 자동 제어 | **MUST** | CI Self-hosted Runner가 USB 다채널 릴레이(Power, Recovery, Reset)를 제어하여 보드 수동 조작 없이 전원 차단, 복구 모드 진입, 리셋을 완전 자동화. | HIL 테스트 러너 명령으로 APX 복구 모드 진입(0955:7023/7223) 및 콜드 부팅 시퀀스 100% 자동 전환. | `tests/test_hil_automation.py` |
| **SRD-HIL-002** | UART 시리얼 콘솔 감시 및 부팅 체크포인트 어설션 | **MUST** | 물리 보드의 FTDI/CH340 직렬 UART 콘솔(115200 bps) 출력을 실시간 스트리밍 캡처하여 BootROM, TF-A, OP-TEE, 커널 dmesg 보안 체크포인트를 정규식 어설션. | `Secure Boot: Enabled`, `fTPM 2.0 probed`, `dm-verity filesystem integrity verified` 문자열 감지 실패 시 CI 즉각 실패. | `tests/test_hil_automation.py` |
| **SRD-HIL-003** | CI/CD QEMU 가상 검증 및 HIL 물리 테스트 매트릭스 분기 | **MUST** | GitHub Actions 파이프라인에서 QEMU 가상 검증(`qemu-virtual`)과 하드웨어 테스트베드(`hil-physical-orin`)를 매트릭스로 분기하여 물리 보드 유무에 무관하게 결정론적 검증 보장. | Self-hosted runner 태그 기반 물리 보드 자동 감지 및 시뮬레이션 폴백 모드 지원. | `.github/workflows/ci_security_verify.yml` |

---

### 2.13. Red Team 취약점 실습 연구소 및 보안 설정 오류 탐지 (`SRD-RED`)

| ID | 요구사항 명칭 | 중요도 | 상세 내용 | 검증 기준 (Acceptance Criteria) | 검증 테스트 |
| :---: | :--- | :---: | :--- | :--- | :--- :|
| **SRD-RED-001** | 온칩 eFuse 잠금 미흡 탐지 (AUTH-01) | **MUST** | `SecurityMode=0`(Open) 설정 방치 시 BootROM이 임의 키로 서명된 변조 커널을 거절하지 않고 실행하는 취약점 재현 및 하드닝 강제. | 취약 모드에서 변조 커널 로드 성공 확인, 하드닝 모드에서 `SECURE_BOOT_VIOLATION`으로 부팅 즉각 차단. | `tests/test_misconfigurations.py` |
| **SRD-RED-002** | 강제 커널 모듈 서명 비활성화 탐지 (EXEC-01) | **MUST** | `CONFIG_MODULE_SIG_FORCE=n` 또는 `module.sig_enforce=0` 상태에서 미서명 백도어 루트킷(`.ko`)이 커널 링 0에 적재되는 취약점 재현. | 취약 모드에서 미서명 모듈 `insmod` 성공, 하드닝 모드에서 `-EKEYREJECTED`로 로드 거절. | `tests/test_misconfigurations.py` |
| **SRD-RED-003** | dm-verity 무결성 에러 무시 탐지 (CONF-01) | **MUST** | `ignore_corruption` 커널 파라미터 적용 시 루트 파일시스템 4KB 블록 변조에도 I/O 에러 없이 악성 쉘코드가 실행되는 취약점 재현. | 취약 모드에서 변조 바이너리 실행 성공, 하드닝 모드에서 즉각적인 I/O 에러(`EIO`) 및 커널 패닉으로 방어. | `tests/test_misconfigurations.py` |
| **SRD-RED-004** | fTPM 초기화 지연 및 TPM 우회 탐지 (RACE-01) | **MUST** | fTPM 로드가 IMA 초기화보다 늦어 `ima: No TPM chip found` TPM-bypass 모드가 발동될 때 악성 바이너리가 PCR 10에 기록되지 않는 취약점 재현. | 취약 모드에서 IMA 측정 우회 확인, 하드닝 모드(`subsys_initcall_sync`)에서 부팅 단계부터 fTPM PCR 10 누적 측정 확인. | `tests/test_misconfigurations.py` |
| **SRD-RED-005** | 평문 비밀키 디스크 방치 탐지 (KEYS-01) | **MUST** | 개발 편의를 위해 `/tmp`나 `.env`에 평문 `.key`/`.pem` 파일 방치 시 비인가 프로세스가 기기 인증서를 추출하여 관제망에 침투하는 취약점 재현. | 취약 모드에서 평문 키 유출 확인, 하드닝 모드에서 `audit_zero_keys` 및 SoftHSM/OP-TEE PKCS#11 격리 검증. | `tests/test_misconfigurations.py` |
| **SRD-RED-006** | TLS 인증서 신뢰 검증 무력화 탐지 (NETW-01) | **MUST** | 관제 mTLS 클라이언트가 `InsecureSkipVerify`를 활성화하여 가짜 사설 프록시의 MITM 동작 주입에 무방비 노출되는 취약점 재현. | 취약 모드에서 가짜 서버에 접속 성공, 하드닝 모드에서 Pinned CA 및 TLS 1.3 강제로 핸드셰이크 거절. | `tests/test_misconfigurations.py` |
| **SRD-RED-007** | 액추에이터 제어 릴레이 sysfs 노출 탐지 (SAFE-01) | **MUST** | 모터 차단 릴레이가 리눅스 `/sys/class/gpio`로 노출되어 루트킷이 비상 정지 및 워치독 차단 신호를 무력화하고 모터 폭주를 유지하는 취약점 재현. | 취약 모드에서 소프트웨어 릴레이 오버라이드 성공, 하드닝 모드에서 TrustZone Secure GPIO 물리 격리로 방어. | `tests/test_misconfigurations.py` |
| **SRD-RED-008** | OTA 보안 버전(SVN) 검증 누락 탐지 (ROLL-01) | **MUST** | OTA 번들에서 서명만 검증하고 버전을 비교하지 않아 취약한 구버전 펌웨어로의 다운그레이드가 허용되는 취약점 재현. | 취약 모드에서 구버전 플래시 성공, 하드닝 모드에서 eMMC RPMB 모노토닉 SVN 카운터 불일치로 업데이트 거절. | `tests/test_misconfigurations.py` |

---

### 2.14. C/C++ 메모리 안전성 결함 및 하드닝 (`SRD-MEM`)

| ID | 요구사항 명칭 | 중요도 | 상세 내용 | 검증 기준 (Acceptance Criteria) | 검증 테스트 |
| :---: | :--- | :---: | :--- | :--- | :--- :|
| **SRD-MEM-001** | Heap Use-After-Free (UAF) 방어 | **MUST** | 동적 할당된 로봇 관절/센서 패킷 객체 해제 후 재참조 시 발생하는 함수 포인터 탈취 시도를 차단. | KSPP 힙 제로화(`init_on_free=1`), SLAB 프리리스트 난수화 및 포인터 검증으로 제어권 탈취 무력화. | `tests/test_memory_crypto_exploits.py` |
| **SRD-MEM-002** | Stack Buffer Overflow & ROP 방어 | **MUST** | 제어 패킷 버퍼 초과 입력으로 스택 프레임 및 리턴 주소 덮어쓰기 시도를 탐지. | 컴파일러 스택 카나리(`-fstack-protector-strong`) 및 W^X 실행 방지로 즉각적인 `SIGABRT` 강제 종료. | `tests/test_memory_crypto_exploits.py` |
| **SRD-MEM-003** | Heap Double Free & 청크 오염 방어 | **MUST** | 동일 힙 청크에 대한 이중 해제(`free()`)로 힙 메타데이터를 오염시키는 공격을 탐지. | 글리벡/커널 힙 무결성 검증기로 더블 프리 감지 시 즉각 `SIGSEGV`/Aborted 처리. | `tests/test_memory_crypto_exploits.py` |

---

### 2.15. 암호학적 오용 및 결함 설정 탐지 (`SRD-CRYP`)

| ID | 요구사항 명칭 | 중요도 | 상세 내용 | 검증 기준 (Acceptance Criteria) | 검증 테스트 |
| :---: | :--- | :---: | :--- | :--- | :--- :|
| **SRD-CRYP-001** | AES-ECB 취약 모드 패턴 누출 탐지 | **MUST** | 라이다/카메라 이미지 데이터 암호화 시 평문 패턴이 암호문에 그대로 드러나는 전자 부호표(ECB) 모드 사용을 전면 금지. | ECB 모드의 패턴 보존 엔트로피 결함 실증 및 AES-256-GCM AEAD 모드 강제로 데이터 기밀성/무결성 보장. | `tests/test_memory_crypto_exploits.py` |
| **SRD-CRYP-002** | AES-GCM 고정 IV/Nonce 재사용 대재앙 방어 | **MUST** | 동일 키로 AES-GCM 암호화 시 96-bit Nonce 재사용으로 인한 Keystream 노출 및 GHASH 인증키 유출 공격을 차단. | 중복 Nonce 발생 시 암호화 엔진이 즉각 거절(`NONCE_REUSED_ERROR`) 및 단조 카운터/TRNG 강제. | `tests/test_memory_crypto_exploits.py` |
| **SRD-CRYP-003** | MAC/HMAC 검증 시 타이밍 공격 방어 | **MUST** | 인증 태그 비교 시 바이트 단위 조기 종료(`memcmp`)로 발생하는 처리 시간 차이(Side-Channel) 누출을 차단. | 고정 상수 시간 비교(`hmac.compare_digest` / `CRYPTO_memcmp`)를 강제하여 타이밍 차이 원천 제거. | `tests/test_memory_crypto_exploits.py` |

---

### 2.16. 개발 및 빌드 환경 (`SRD-ENV`)

| ID | 요구사항 명칭 | 중요도 | 상세 내용 | 검증 기준 (Acceptance Criteria) | 검증 테스트 |
| :---: | :--- | :---: | :--- | :--- | :---: |
| **SRD-ENV-001** | VS Code Dev Container & CI 단일화 | **MUST** | 로컬 개발 환경(VS Code Dev Containers)과 GitHub Actions CI 환경은 동일한 Dockerfile 및 구성을 공유하여 환경 불일치 배제. | 로컬 컨테이너 빌드 결과와 CI 파이프라인 빌드 결과 간 100% 동일 재현. | DevContainer & CI |
| **SRD-ENV-002** | 볼륨 분리를 통한 빌드 캐시 최적화 | **MUST** | L4T 소스, 다운로드 타르볼, ccache 및 SoftHSM 토큰을 호스트 볼륨에 영속 저장하여 중복 다운로드/빌드 방지. | 캐시 볼륨 마운트 확인 및 2회차 빌드 시 즉각 캐시 히트 검증. | 빌드 검증 |