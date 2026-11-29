---
title: "휴머노이드 로봇 위협 모델링 (STRIDE)"
description: "로봇 특화 공격 표면 분석, STRIDE 위협 매트릭스 및 방어 통제 매핑"
---

> **Methodology**: STRIDE (Spoofing, Tampering, Repudiation, Information Disclosure, Denial of Service, Elevation of Privilege)  
> **Target System**: NVIDIA Jetson Humanoid Robot Autonomous Platform  
> **Status**: Approved / Baseline

---

## 1. 배경 및 휴머노이드 로봇 특화 위협 환경

- **물리적 안전 위험**: 휴머노이드 로봇은 인간과 동일한 물리 공간에서 협업 및 자율 작동함에 따라, 사이버 공격이 데이터 유출을 넘어 **물리적 파괴, 인명 상해, 제어권 탈취로 인한 오작동**으로 직결됨.
- **물리 접근 공격 표면**: 원격 데이터센터 서버와 달리 공격자가 하드웨어 본체에 직접 접근(Physical Access) 가능한 환경에 노출되어 하드웨어 덤프부터 무선 MITM까지 전방위 방어 필수.

---

## 2. 공격 표면 (Attack Surface Analysis)

[![STRIDE Threat Model](/humanoid-sec-platform/diagrams/threat_model_stride.svg)](/humanoid-sec-platform/diagrams/threat_model_stride.html)
> 💡 *클릭 시 [Archify 인터랙티브 뷰어](/humanoid-sec-platform/diagrams/threat_model_stride.html)로 이동하여 공격 표면, STRIDE 위협, 구현된 보안 통제, SRD 요구사항 간의 연결 관계 인터랙티브 탐색 지원.*

1. **물리 및 하드웨어 인터페이스**:
   - 로봇 분해 후 eMMC/UFS 플래시 칩 분리를 통한 오프라인 루트 파일시스템 변조 및 개인키 덤프 시도.
   - 유지보수 포트(UART, JTAG)를 통한 부트로더 인터럽트 및 디버그 쉘 획득.
   - 내부 모터 제어 CAN 버스 또는 라이다/카메라 센서 이더넷 라인 패킷 스니핑 및 조작.
2. **네트워크 및 무선 통신 인터페이스**:
   - 가짜 클라우드 관제 서버 위장을 통한 중간자 공격(MITM) 및 허위 명령 주입.
   - 악의적으로 변조된 펌웨어 또는 오염된 AI 모델 가중치(Weights) OTA 배포.
3. **소프트웨어 런타임 인터페이스**:
   - ROS 2 제어 노드의 메모리 손상 취약점을 통한 임의 코드 실행.
   - 루트 권한 획득 후 악성 커널 모듈(`.ko`) 주입을 통한 루트킷(Rootkit) 설치.

---

## 3. STRIDE 위협 분석 매트릭스 및 10대 실증 공격 시나리오

> 💡 *공격 시나리오별 심층 기술 명세 및 방어 검증 코드는 [공격 시나리오 및 다계층 방어 검증 가이드](/humanoid-sec-platform/attack-defense-guide/) 참조.*

| 위협 카테고리 (STRIDE) | 공격 시나리오 ID 및 명칭 | 위험도 | 영향도 (Impact) | 대응 보안 통제 (Security Control) |
| :---: | :--- | :---: | :--- | :--- |
| **Spoofing (신원 도용)** | **ATK-05**: 파일시스템 개인키 탈취 및 복제 로봇 mTLS 침투<br>**ATK-10**: 관제 통신 중간자 공격(MITM) 및 허위 명령 주입 | **Critical** | 비인가 장치 관제망 접속, 로봇 복제, 허위 모션 주입 | **Zero Plaintext Key 정책**, OP-TEE PKCS#11 TA 격리, **TLS 1.3 mTLS (상호 인증) + PFS** |
| **Tampering (데이터 변조)** | **ATK-01**: 부트로더/커널 암호문 변조 및 사설 서명키 우회<br>**ATK-03**: 오프라인 플래시 칩 분리 후 바이너리 변조<br>**ATK-06**: Stage 2 UEFI db 서명 위조 및 AuthVar 변조<br>**ATK-09**: 런타임 실행 바이너리 변조 및 IMA xattr 서명 제거 | **Critical** | 백도어 커널 구동, 제어 바이너리 영구 오염, 비인가 프로세스 실행 | **Root of Trust 기반 Secure Boot (PKC + eFuse + SBKPKC)**, **EROFS + dm-verity**, **Stage 2 UEFI db RSA-3072**, **IMA Appraisal (`ima_policy=tcb`)** |
| **Repudiation (부인 방지)** | **ATK-04**: 스텔스 악성코드 실행 및 원격 증명 Quote 재전송 | **Medium** | 침해 사실 은폐, 허위 상태 보고, 사후 포렌식 불가 | **IMA 런타임 측정 -> fTPM PCR 10 해시 체이닝**, Fresh Nonce 기반 Remote Attestation |
| **Information Disclosure (정보 유출)** | **ATK-05**: 디스크 덤프를 통한 개인키 및 AI 모델 추출<br>**ATK-07**: 물리 메모리(`/dev/mem`) 직접 탈취 | **Critical** | 핵심 지적 재산권(IP) 탈취, 시스템 제어 토큰 노출 | **Zero Plaintext Key (`CKA_EXTRACTABLE=FALSE`)**, **KSPP 하드닝 (`CONFIG_STRICT_DEVMEM=y`)** |
| **Denial of Service (서비스 거부)** | DoS 공격을 통한 로봇 실시간 제어 루프 중단 및 관제 불능 유발 | **High** | 로봇 균형 상실 및 전도, 인명 안전 사고 | **Watchdog 연동 페일세이프(Fail-Safe)**, 검증 실패 시 안전 정지 모드 진입 |
| **Elevation of Privilege (권한 상승)** | **ATK-02**: 비인가 루트킷 커널 모듈(`.ko`) 주입<br>**ATK-07**: 커널 런타임 공격 표면 장악 (eBPF, 힙 오염)<br>**ATK-08**: Normal World의 TrustZone 보안 메모리 침범 및 롤백 | **Critical** | 커널 링 0 장악, TrustZone TZDRAM 침해, 이전 취약 상태 복원 | **`CONFIG_MODULE_SIG_FORCE=y`**, **KSPP 커널 하드닝**, **ARM TrustZone 하드웨어 메모리 방화벽**, **RPMB Write Counter 인증** |

---

## 4. 보안 통제(Security Controls) 매핑 테이블

플랫폼 구현 핵심 기술과 대응 위협 및 보안 요구사항(SRD) 매핑 구조:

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

> 💡 *컴포넌트별 상세 매핑은 상단 [STRIDE 다이어그램](/humanoid-sec-platform/diagrams/threat_model_stride.html) 참조.*

---

## 5. 잔여 위험(Residual Risk) 및 운영 고려사항

1. **물리적 사이드채널 및 글리치 공격 (Fault Injection / Power Analysis)**:
   - 본 플랫폼은 소프트웨어/에뮬레이션 보안 계층을 중심으로 검증함. 실물 로봇 양산 보드 적용 시 하드웨어 쉴드 및 전원/클록 글리치 방어 회로 병행 필수.
2. **SoftHSMv2 환경에서 물리 HSM으로의 전환**:
   - 개발 및 CI/CD 환경에서는 편의성과 재현성을 위해 SoftHSMv2를 활용하되, 프로덕션 릴리스 시 동일한 PKCS#11 API를 지원하는 FIPS 140-2/3 Level 3 인증 물리 HSM(Hardware Security Module)으로 무수정 전환 수행.

---

## 6. 양자 컴퓨팅 위협 모델링 (Quantum Threat Modeling & HNDL)

### 6.1. 양자 컴퓨터 도래에 따른 보안 위협 분석
양자 컴퓨터(Q-Day) 실용화 시, Shor 알고리즘과 Grover 알고리즘에 의해 현재의 암호화 체계가 직접적 위협에 직면함:

1. **Shor 알고리즘 기반 공개키 암호 전면 붕괴**:
   - 이산대수 및 소인수분해 문제에 의존하는 RSA(RSA-3072) 및 타원곡선 암호(ECDSA P-256, ECDH X25519)가 다항 시간 내 해독됨.
   - 영향: TLS 1.3 키 교환 세션키 탈취, 부팅 펌웨어 및 커널 모듈 서명 위조 가능.
2. **HNDL (Harvest Now, Decrypt Later) 도청 위협**:
   - 적대적 국가 또는 공격자가 현재 휴머노이드 로봇 관제 무선 트래픽(실시간 센서 덤프, 모터 제어 명령, 관제 좌표)을 저장(Harvest)해 둔 뒤, 양자 컴퓨터 등장 후 일괄 복호화(Decrypt) 수행.
   - 자율 로봇의 장기 임무 데이터 및 국가/산업 시설 기밀성 침해.
3. **Grover 알고리즘 기반 대칭키/해시 안전성 반감**:
   - AES-128은 유효 보안 강도가 64비트로 감소하여 무차별 대입 공격에 취약해짐. SHA-256 충돌 저항성은 128비트로 감소.
   - 완화: 대칭키 암호화는 AES-256, 해시 함수는 SHA-384 이상 유지 필수.

### 6.2. 하이브리드 PQC 방어 전략 (Hybrid Quantum-Resistant Controls)
- **Hybrid KEM (X25519 + ML-KEM-768)**: 고전 ECDH 키 교환과 NIST FIPS 203 ML-KEM 격자 암호를 병합하여 어느 한쪽이 깨지더라도 세션 기밀성을 완전 보장.
- **Dual-Signature (RSA-3072 + ML-DSA-65)**: NIST FIPS 204 격자 기반 전자서명을 결합하여 양자 공격자의 위조 서명 주입 차단 (`ATK-11`).

---

## 7. 기능 안전 및 물리적 모터 탈취 위협 모델 (Safety Threat: Actuator Hijack & Fail-Safe)

### 7.1. 위협 분석: "커널이 장악된 로봇의 폭주"
휴머노이드 로봇은 고출력 액추에이터(BLDC 모터, 유압 밸브)를 장착하고 인간과 동일한 물리 공간에서 협동 작업함:
1. **커널 레벨 모터 오버라이드 공격 (Actuator Hijack)**:
   - 제로데이 취약점 등으로 Normal World Linux 링 0 권한을 획득한 공격자가 모터 드라이버(`CAN`, `EtherCAT`)를 조작하여 관절 속도/토크 한계치를 무시하고 작업자 또는 주변 시설로 로봇을 돌진시킴.
   - 소프트웨어 수준의 리눅스 종료 명령(`shutdown`, `kill`)은 이미 변조된 커널에 의해 무시됨.
2. **원격 관제 불능 (Denial of Safe-Stop)**:
   - 통신망 두절(Jamming)을 유발하거나 로봇 텔레메트리 보고 데몬을 프리징하여 관제 센터의 비상 정지(E-Stop) 신호 수신을 의도적으로 방해함.

### 7.2. TEE 기반 하드웨어 킬스위치 방어 통제 (Hardware Fail-Safe Kill-Switch)
- **Secure World 모터 릴레이 물리 격리**:
  - 모터 인버터 메인 전원(Relay/Enable)은 Linux 커널이 직접 제어할 수 없으며, ARM TrustZone S-EL0 Trusted Application(`safety_killswitch_ta`)의 전용 보안 GPIO에만 배선됨.
- **Secure Watchdog & 하트비트 만료 (Torque-Off)**:
  - Linux 커널이 200ms 주기로 정상 무결성(fTPM PCR 10, 커널 생존) 하트비트를 OP-TEE에 보고하지 않으면, Secure World 하드웨어 인터럽트(FIQ)가 발생하여 모터 전원을 즉각 차단하고 Normal World CPU 코어를 PSCI로 강제 정지함 (`ATK-12`).
- **암호학적 서명 원격 E-Stop**:
  - 클라우드 관제 센터가 긴급 비상 정지 패킷을 전송하면, OP-TEE 내부에서 관제 CA 서명 및 Nonce를 직통 검증하고 50ms 이내에 물리 전원을 차단함.

---

## 8. 무선 펌웨어 업데이트(OTA) 및 다운그레이드 롤백 위협 모델 (OTA & Rollback Threat)

### 8.1. 위협 분석: 펌웨어 다운그레이드 및 벽돌화(Bricking)
1. **취약한 구버전 펌웨어 강제 다운그레이드 (Downgrade / Rollback Attack)**:
   - 과거에 패치된 중대 보안 취약점(예: 이전 커널 버전의 권한 상승 결함)이 존재하는 정상 서명 펌웨어를 재주입하여 플랫폼 보안 레벨을 과거 상태로 강제 회귀시킴.
   - 공격자는 구버전 바이너리가 공식 서명되어 있으므로 Secure Boot 서명 검증을 정상 통과하는 허점을 악용함.
2. **업데이트 도중 전원 차단 및 벽돌화 (Bricking / Update Interruption)**:
   - 펌웨어 플래싱 중 배터리 방전이나 통신 두절 발생 시 단일 슬롯 시스템은 영구 부팅 불능(Brick) 상태에 빠져 원격 복구가 불가능해짐.
3. **손상된 OS 배포에 의한 부팅 루프 (Bootloop)**:
   - 업데이트된 OS의 라이브러리 충돌이나 dm-verity 불일치로 인해 부팅 직후 패닉이 반복되어 관제 신호를 수신하지 못함.

### 8.2. A/B 듀얼 슬롯 및 RPMB 하드웨어 롤백 방지 통제
- **eMMC RPMB 모노토닉 보안 버전 카운터 (Anti-Rollback SVN)**:
  - 펌웨어 헤더에 보안 버전 번호(SVN, Security Version Number)를 기표하고, OP-TEE 내부 RPMB의 단조 증가 카운터보다 낮은 버전은 플래시 기록 단계에서 원천 거절함 (`ATK-13`).
- **A/B 듀얼 슬롯 및 무중단 자동 폴백 (Automatic Slot Fallback)**:
  - 신규 펌웨어는 비활성 슬롯(`Slot B`)에 기록된 후 재부팅 시험을 거침.
  - 신규 슬롯 부팅 시도 카운터(최대 3회) 내에 부팅 성공 마크(`mark_successful`)를 찍지 못하면 부트로더/TF-A가 즉시 이전 활성 슬롯(`Slot A`)으로 자동 롤백 복구함.
- **Dual-Signature OTA 번들 검증**:
  - OTA 패키지는 관제 CA의 RSA-3072 서명과 PQC ML-DSA-65 서명을 동시에 검증하여 네트워크 상의 위조 패키지 주입을 차단함.

---

## 9. 물리 하드웨어 플래싱 및 HIL 테스트베드 위협 모델 (HIL Testbed & Flashing Threat)

### 9.1. 위협 분석: 물리 배포 및 자동화 테스트베드 위험
1. **수동 조작 오류에 의한 하드웨어 벽돌화 (Human Flashing Error & Bricking)**:
   - 복구 모드 진입이나 eFuse 소각 시 작업자의 케이블 분리, 버튼 타이밍 실수, 잘못된 키 해시 주입으로 고가의 로봇 컴퓨팅 보드가 영구 파손됨.
2. **부팅 단계 침묵 실패 (Silent Boot Failure & Unasserted Checkpoints)**:
   - 플래싱은 완료되었으나 Secure Boot가 비활성화된 채 부팅되거나, fTPM 디바이스 드라이버가 초기화되지 못해 보안 기능이 우회된 채 정상 부팅으로 오인되는 결함.
3. **CI/CD 환경과 물리 하드웨어 테스트 간 불일치 (Virtual-to-Physical Gap)**:
   - QEMU 가상 에뮬레이터에서는 통과하지만 실제 Tegra 온칩 메모리 타이밍, PCIe NVMe SSD 링크, 직렬 UART 통신에서 결함이 발생하는 환경 차이.

### 9.2. HIL 자동화 및 다채널 릴레이 보안 통제 (HIL Automated Defense Controls)
- **USB 다채널 릴레이 시퀀서 (Automated Power & Recovery Cycling)**:
  - 사람의 물리적 조작 없이 USB 릴레이를 통해 전원(DC 19V), Force Recovery, Reset 라인을 밀리초 단위로 제어하여 APX 복구 모드 진입 및 콜드 부팅 시퀀스를 100% 재현 가능하게 자동화.
- **실시간 UART 시리얼 보안 체크포인트 어설션 (Strict Checkpoint Assertion)**:
  - FTDI/CH340 직렬 포트를 통해 BootROM -> TF-A BL31 -> OP-TEE OS -> Linux 6.8 부팅 로그를 실시간 파싱하고, `Secure Boot: Enabled`, `fTPM 2.0 probed`, `dm-verity verified` 필수 어설션이 충족되지 않으면 CI 빌드를 즉각 실패 처리.
- **CI/CD 듀얼 매트릭스 분기 (QEMU Virtual & Physical HIL Matrix)**:
  - 클라우드 가상 러너(`qemu-virtual`)와 로컬 하드웨어 테스트베드(`hil-physical-orin`)를 매트릭스로 결합하여 소프트웨어 로직과 물리 하드웨어 특성을 독립적/상호 보완적으로 검증.

---

## 10. 엔지니어링 설정 오류 및 Red Team 취약점 분류체계 (Taxonomy of Misconfigurations)

휴머노이드 로봇 임베디드 플랫폼에서 개발 편의성, 디버깅 흔적, C/C++ 시스템 프로그래밍 결함 또는 암호 알고리즘 오용으로 인해 발생하는 취약점을 8대 범주(Taxonomy)로 분류함:

```text
+-----------------------------------------------------------------------------------+
|               Robotics Platform Vulnerability Taxonomy Matrix                     |
+-----------------------------------------------------------------------------------+
| [1. AUTH: 인증 및 부트 무결성 결함]    -> eFuse 미소각(SecurityMode=0), 검증 건너뛰기  |
| [2. EXEC: 코드 실행 및 링 0 보호 결함] -> 모듈 서명 비활성화, devmem/eBPF 샌드박스 해제 |
| [3. CONF: 설정 및 스토리지 무결성 결함] -> dm-verity ignore_corruption, r/w 루트fs 허용 |
| [4. RACE: 초기화 시퀀스 레이스 결함]   -> fTPM 등록 지연으로 인한 IMA TPM-Bypass 발동   |
| [5. KEYS: 비밀키 생명주기 관리 결함]   -> 평문 .key/.pem 파일시스템 방치, CKA 추출 허용 |
| [6. SAFE: 기능 안전 및 릴레이 결함]    -> 모터 비상 정지 릴레이의 Linux sysfs GPIO 노출 |
| [7. MEM:  C/C++ 메모리 안전성 결함]    -> Heap Use-After-Free, Stack Overflow, Double Free|
| [8. CRYP: 암호학적 설정 및 오용 결함]  -> AES-ECB 패턴 노출, GCM Nonce 재사용, 타이밍 공격|
+-----------------------------------------------------------------------------------+
```

1. **인증 및 부트 무결성 (AUTH)**:
   - 온칩 eFuse 잠금 플래그(`SecurityMode=1`) 소각을 누락하여 개발 단계의 열린 상태로 출하되는 경우. 공격자는 사설 키로 임의 서명된 악성 부트로더나 커널을 주입하여 기기를 초기부터 장악 가능.
2. **코드 실행 및 커널 링 0 보호 (EXEC)**:
   - 외부 센서 및 CAN 드라이버 테스트 시 서명 과정을 우회하기 위해 `module.sig_enforce=0`을 부팅 옵션에 영구 등록하는 경우. 공격자는 링 3 사용자 공간 침해 후 미서명 LKM 커널 모듈을 적재하여 영구 은닉 루트킷 구축.
3. **설정 및 파일시스템 무결성 (CONF)**:
   - 디버깅 편의를 위해 dm-verity의 에러 대응 플래그를 `ignore_corruption`으로 설정하는 경우. 공격자는 물리 플래시 메모리 직접 쓰기나 오프라인 조작으로 바이너리를 변조해도 커널 크래시 없이 백도어를 실행 가능.
4. **초기화 순서 및 경쟁 상태 (RACE)**:
   - fTPM 드라이버가 늦게 로드되어 커널 IMA 무결성 시스템이 측정 대상 하드웨어를 발견하지 못하고 소프트웨어 바이패스 모드로 진입하는 경우. 런타임에 실행되는 악성코드 해시가 PCR 10에 기록되지 않아 원격 증명 체계 무력화.
5. **키 관리 및 자격증명 노출 (KEYS)**:
   - SoftHSMv2 또는 OP-TEE PKCS#11 토큰을 거치지 않고 개발 스크립트 편의상 디스크에 `.pem` 평문 개인키를 캐싱해 두는 경우. 파일시스템 덤프나 정보 유출 공격으로 기기 고유 정체성이 영구 탈취됨.
6. **기능 안전 및 액추에이터 제어 (SAFE)**:
   - 모터 전원 차단 릴레이를 Secure World가 아닌 Normal World Linux sysfs(`/sys/class/gpio`)로 배선하는 경우. 커널 장악 시 공격자가 릴레이 활성화 신호를 강제 고정하여 관제 센터의 비상 정지 및 워치독 셧다운을 무력화하고 모터 폭주 유발.
7. **C/C++ 메모리 안전성 결함 (MEM)**:
   - 고속 실시간 제어 노드(CAN, EtherCAT, LiDAR 파서)에서 발생하는 Heap Use-After-Free, Stack Buffer Overflow, Double Free 결함. 공격자는 메모리 오염을 통해 제어 흐름(Control Flow)을 하이재킹하거나 서비스 거부(DoS) 유발.
8. **암호학적 오용 및 결함 (CRYP)**:
   - 암호화 프리미티브의 부적절한 설정(AES-ECB 모드 적용으로 인한 데이터 시각 패턴 노출, AES-GCM IV/Nonce 고정 재사용으로 인한 인증키 소실 및 위조 패킷 주입, 바이트별 조기 종료 비교로 인한 타이밍 부채널 공격)으로 보안 통제가 무력화되는 결함.

---

## 11. 메모리 안전성 결함 및 암호학적 오용 상세 위협 분석 (Memory Safety & Cryptographic Flaws)

휴머노이드 로봇 임베디드 스택의 하위 계층(C/C++ 드라이버, 통신 스택, 센서 전처리) 및 암호 연산 모듈에서 발생하는 심층 취약점과 대응 메커니즘을 상세 분석함:

### 11.1. C/C++ 메모리 안전성 결함 (Memory Safety Exploits)

1. **힙 메모리 해제 후 재사용 (Heap Use-After-Free, UAF)**:
   - **위협 시나리오**: 센서 패킷 수신 버퍼 또는 관절 궤적 데이터 구조체가 `free()`된 후 포인터가 `NULL`로 초기화되지 않고 잔존하는 경우(Dangling Pointer). 공격자가 동일한 크기의 악성 페이로드를 할당하면 이전 객체 위치에 제어 데이터나 함수 포인터가 덮어씌워져 임의 코드 실행 또는 임의 모션 주입 발생.
   - **보안 통제**: 리눅스 커널 KSPP `CONFIG_INIT_ON_FREE_DEFAULT_ON=y` 및 사용자 공간 할당자 제로화(Zero-fill on Free), C++ 스마트 포인터(`std::unique_ptr`, `std::shared_ptr`) 및 정적 분석 도구 강제 적용.
2. **스택 버퍼 오버플로우 (Stack Buffer Overflow & Canary Hijacking)**:
   - **위협 시나리오**: 경계 검사가 결여된 직렬 UART 디버그 쉘 또는 고정 크기 스택 버퍼에 초과 길이의 명령어를 복사하는 경우(`strcpy`, `sprintf`). 스택 프레임의 복귀 주소(Saved Return Address / LR)를 조작하여 공격자가 의도한 쉘코드 또는 가젯 체인(ROP)으로 제어 흐름 강제 전이.
   - **보안 통제**: GCC/Clang 컴파일 타임 `-fstack-protector-strong` 플래그 활성화. 스택 프레임 반환 전 레지스터 기반 카나리(`__stack_chk_guard`) 불일치를 탐지하여 즉시 프로세스를 강제 종료(`__stack_chk_fail`)함으로써 쉘코드 실행 차단.
3. **이중 메모리 해제 (Double Free & Heap Metadata Corruption)**:
   - **위협 시나리오**: 예외 처리 경로 또는 복합 상태 머신에서 동일한 메모리 청크를 2회 연속 `free()`하는 경우. glibc/ptmalloc 힙 관리자의 fastbin/tcache 연결 리스트가 순환 참조(Circular Link) 상태에 빠져 임의 주소 쓰기(Write-What-Where) 및 힙 무결성 붕괴 발생.
   - **보안 통제**: 해제 직후 포인터를 `NULL`로 초기화하는 방어적 프로그래밍 패턴(`SAFE_FREE`) 및 힙 할당자의 무결성 검증 플래그 활성화.

### 11.2. 암호학적 오용 및 부채널 취약점 (Cryptographic Misuse & Side-Channels)

1. **AES-ECB 모드 패턴 보존 누출 (ECB Mode Structural Leak)**:
   - **위협 시나리오**: LiDAR 포인트 클라우드, 카메라 비전 프레임, 3D 점유 그리드 맵을 암호화할 때 단순 블록 단위 독립 치환 모드인 AES-ECB(Electronic Codebook)를 적용하는 경우. 평문의 동일한 16바이트 블록이 항상 동일한 암호문 블록으로 변환되므로, 복호화 키 없이도 환경 지도의 윤곽, 인간 식별 외곽선, 장애물 패턴이 그대로 노출됨.
   - **보안 통제**: 블록 암호 단독 ECB 사용을 전면 금지하고, 인증된 암호화 모드(Authenticated Encryption with Associated Data, AEAD)인 AES-GCM-256 또는 ChaCha20-Poly1305 의무화.
2. **AES-GCM Nonce 재사용 참사 (GCM Nonce Reuse Catastrophe)**:
   - **위협 시나리오**: 하드웨어 가속기 초기화 실패나 정적 카운터 구현 실수로 인해 동일한 256비트 AES 키로 동일한 96비트 IV(Nonce)를 2회 이상 사용하는 경우. 공격자는 두 암호문을 단순 XOR하여 평문의 차분(Delta)을 즉시 복구할 뿐만 아니라, 갈루아 유한체(Galois Field $GF(2^{128})$) 방정식 풀이를 통해 GHASH 인증키($H$)를 도출하여 임의의 위조 관제 패킷을 생성 가능.
   - **보안 통제**: CSPRNG 기반 암호학적 안전 난수 생성기(`getrandom`, `/dev/urandom`)를 통한 단일회성(One-Time) Nonce 생성 및 단조 증가 하드웨어 카운터 기반 IV 생성 체계 보장.
3. **메모리 비교 타이밍 공격 (MAC Timing Attack via Early Exit)**:
   - **위협 시나리오**: 관제 서버가 보낸 메시지 인증 코드(HMAC-SHA256)를 검증할 때 표준 C 라이브러리의 `memcmp()` 또는 일반 바이트 단위 순차 비교 루프를 사용하는 경우. 첫 번째 불일치 바이트 위치에 따라 비교 함수의 반환 시간이 선형적으로 달라지므로, 공격자는 나노초 단위 응답 시간 통계를 분석하여 올바른 MAC 바이트를 앞에서부터 순차적으로 브루트포스 복구 가능.
   - **보안 통제**: 상시 일정한 실행 시간을 보장하는 상수 시간 비교(Constant-Time Comparison) 함수(`CRYPTO_memcmp`, Python `hmac.compare_digest`) 적용 필수.