---
title: "09. 물리 하드웨어 HIL 테스트베드와 지속적 보안 검증(CI/CD)"
description: "QEMU 가상 검증의 한계 극복, USB 다채널 릴레이 기반 전원/복구 모드 완전 자동화, UART 5대 체크포인트"
---

> **문서 대상**: 보안 엔지니어, 로보틱스 DevOps 엔지니어, 임베디드 펌웨어 개발자  
> **핵심 주제**: 가상 머신(QEMU) 검증의 한계 극복, USB 다채널 릴레이 기반 전원/복구 모드 자동화, UART 보안 체크포인트 어설션, CI/CD HIL 테스트베드 구축

> [!TIP] 📽️ **세미나 발표 슬라이드 (Reveal.js Presentation)**
> 본 기술 가이드의 핵심 내용을 시각화한 대화형 전체화면 세미나 발표 슬라이드를 제공함:
> 👉 **[인터랙티브 슬라이드 쇼 열기 (`guide_09_hil_testbed_and_hardware_ci.html`)](/humanoid-sec-platform/presentations/guide_09_hil_testbed_and_hardware_ci.html)** (새 창 전체화면) | [📊 전체 발표자료 허브](/humanoid-sec-platform/presentations/index.html)

---

## 1. 가상 머신(QEMU) 검증을 넘어: 왜 물리 HIL 테스트베드가 필수적인가?

### 1.1. QEMU 가상 검증의 강력함과 근본적 한계
본 플랫폼은 QEMU `aarch64` (`virt,secure=on`) 에뮬레이터를 통해 복잡한 TF-A BL31, OP-TEE OS, Linux 6.8 커널, fTPM 2.0 및 dm-verity 불변 파일시스템을 가상 환경에서 100% 무결하게 시뮬레이션 검증함.

그러나 실제 양산 배포 환경에서는 소프트웨어 에뮬레이터가 포착할 수 없는 **물리 실리콘 고유의 하드웨어 특성**이 존재함:
1. **SoC On-Chip eFuse 영구 소각 검증**: 실제 Tegra 하드웨어 퓨즈(`0x209`, `PKC_HASH`)는 OTP(One-Time Programmable) 물리 소자이므로, 실제 전압 인가 및 소각 타이밍이 올바르게 작동하는지 물리 보드에서 확인 필수.
2. **eMMC / NVMe 하드웨어 버스 및 타이밍**: 고속 PCIe 4.0 NVMe SSD 링크 트레이닝, dm-verity 4KB 머클 블록 DMA 읽기 속도, 실제 플래시 칩오프 내구성.
3. **OP-TEE eMMC RPMB 하드웨어 암호화 블록**: 실제 eMMC 칩 내부의 RPMB 컨트롤러와 OP-TEE 간의 HMAC-SHA256 인증 프레임 전송 및 하드웨어 지연 시간.
4. **침묵하는 부팅 실패(Silent Boot Regressions)**: 플래싱은 정상 완료되었으나 전원 불안정이나 회로 결함으로 인해 Secure Boot가 우회되거나 fTPM 디바이스가 커널에 등록되지 못한 채 부팅되는 회귀 결함.

[![HIL Testbed Architecture](/humanoid-sec-platform/diagrams/hil_testbed_architecture.svg)](/humanoid-sec-platform/diagrams/hil_testbed_architecture.html)
> 💡 *클릭 시 [Archify 인터랙티브 다이어그램](/humanoid-sec-platform/diagrams/hil_testbed_architecture.html)으로 이동하여 USB 다채널 릴레이 배선도와 시스템 신뢰 경계를 탐색할 수 있음.*

---

## 2. USB 다채널 릴레이 기반 자동 복구 모드(APX) 시퀀서

### 2.1. 개발자의 수동 버튼 조작 한계
일반적으로 NVIDIA Jetson 보드를 플래싱하거나 펌웨어 복구를 진행하려면 작업자가 직접 보드의 전원 케이블을 뽑고, `Force Recovery` 버튼을 누른 채 `Power` 버튼을 누르고 2초를 세는 번거로운 수동 과정을 반복해야 함:
- 사람의 버튼 타이밍 실수(너무 일찍 떼거나 늦게 뗌)로 인한 복구 모드 진입 실패.
- 24시간 무인 작동하는 야간 CI/CD 자동화 파이프라인 구축 불가.
- 핀 쇼트나 과전압으로 인한 개발용 고가 보드 손상 위험.

### 2.2. USB 4채널 릴레이 시퀀서 동작 원리
HIL 테스트베드는 호스트 CI 러너의 제어를 받는 **USB 4-채널 릴레이 모듈**([`tools/hil/usb_relay_ctrl.py`](https://github.com/auking45/humanoid-sec-platform/blob/main/tools/hil/usb_relay_ctrl.py))을 직결하여 밀리초 단위로 제어함:
- **Channel 1 (19V DC Main VDD)**: Jetson 메인 전원 인가 및 완전 차단(Cold Power Cycle).
- **Channel 2 (Force Recovery Pin)**: Jetson 보드 버튼 핀헤더의 Recovery 핀을 GND로 강제 단락/해제.
- **Channel 3 (Reset Pin)**: 하드웨어 리셋 핀 제어.

[![HIL Automated Recovery Sequence](/humanoid-sec-platform/diagrams/hil_automated_recovery_sequence.svg)](/humanoid-sec-platform/diagrams/hil_automated_recovery_sequence.html)
> 💡 *클릭 시 [Archify 인터랙티브 시퀀스](/humanoid-sec-platform/diagrams/hil_automated_recovery_sequence.html)로 이동하여 전원 차단, 복구 모드 진입, 부팅 로그 파싱 타임라인 애니메이션을 재생할 수 있음.*

```text
[HIL Runner CLI]                     [USB 릴레이]                    [Jetson 물리 보드]
       |                                  |                                  |
       |--- 1. Ch1 OPEN (전원 차단) ------>|=== 19V DC 라인 차단 ===========>| (완전 방전 0V)
       |--- 2. Ch2 CLOSED (복구핀 단락) -->|=== Recovery 핀 GND 연결 =======>|
       |--- 3. Ch1 CLOSED (전원 인가) ---->|=== 19V DC 전원 투입 ===========>|
       |                                  |                                  | (SoC BootROM 기동)
       |--- 4. 2.0초 대기 후 Ch2 OPEN --->|=== Recovery 핀 해제 ============>|
       |                                  |                                  |
       |=== 5. USB 폴링: 0955:7023 APX Recovery 장치 100% 감지 성공 =================>|
```

---

## 3. 실시간 직렬 UART 보안 체크포인트 어설션

보드가 정상 부팅된 후 직렬 디버그 포트(FTDI / CH340, 115200 bps 8N1)를 통해 실시간으로 쏟아지는 커널 및 펌웨어 부팅 로그를 감시하여, **5대 보안 체크포인트**가 모두 충족되는지 정규식 기반으로 자동 판정함 ([`tools/hil/uart_checkpoint_checker.py`](https://github.com/auking45/humanoid-sec-platform/blob/main/tools/hil/uart_checkpoint_checker.py)):

| 체크포인트 ID | 감시 단계 | 검증 패턴 (Regex) | 보안 의미 |
| :--- | :--- | :--- | :--- |
| **CP1_SECURE_BOOT** | BootROM / TF-A | `Secure Boot: Enabled` \| `BCRT: container authenticated` | 온칩 eFuse 해시와 RSA-3072 서명이 일치함 |
| **CP2_OPTEE_FTPM** | OP-TEE OS (S-EL1) | `Early fTPM TA Initialized` \| `fTPM 2.0 probed` | TrustZone 내부 fTPM TA가 등록되고 RPMB 스토리지 바인딩됨 |
| **CP3_KERNEL_IMA** | Linux Kernel 6.8 | `ima: using TPM 2.0 for integrity logging` | KSPP 하드닝 및 부팅 측정값이 PCR 10에 실시간 체이닝됨 |
| **CP4_DM_VERITY** | Storage Integrity | `Root hash matched: 0 filesystem corruptions` | EROFS 4KB 블록 트리가 1바이트 변조 없이 온더플라이 검증됨 |
| **CP5_SECURE_MTLS** | Fleet Zero-Trust | `mTLS handshake verified via OP-TEE PKCS#11` | Normal World에 개인키 노출 없이 상호 TLS 1.3 핸드셰이크 성공 |

5개 체크포인트 중 **단 1개라도 누락되거나 실패할 경우**, HIL 테스트 러너는 즉각 에러 코드(1)를 반환하고 GitHub Actions CI 빌드를 차단하여 현장 배포 사고를 원천 방지함.

---

## 4. 통합 마스터 CLI 및 HIL 테스트 실습

### 4.1. HIL 파이프라인 단일 명령 실행
통합 마스터 CLI [`humanoid.sh`](https://github.com/auking45/humanoid-sec-platform/blob/main/humanoid.sh)를 통해 가상 시뮬레이션 또는 실제 하드웨어 대상 HIL 테스트를 원클릭으로 구동 가능함:

```bash
# HIL 파이프라인 구동 (기본: 하드웨어 미연결 시 자동 시뮬레이션 모드)
./humanoid.sh hil

# 물리 보드가 연결된 전용 테스트베드 환경에서 직접 구동
./humanoid.sh hil --physical
```

### 4.2. 실행 결과 확인 예시
```text
[INFO]  ==================================================
[INFO]  Launching Jetson HIL Test Automation Pipeline
[INFO]  Target Board: jetson-agx-orin-devkit | Mode: Simulation
[INFO]  ==================================================
[INFO]  [STEP 1/5] Actuating USB Relay for Force Recovery (APX Mode)...
[INFO]  [RELAY CH1] -> OPEN (OFF)
[INFO]  [RELAY CH2] -> CLOSED (ON) (Holding Recovery for 0.5s)
[INFO]  [+] Target in Force Recovery mode (APX 0955:7023 ready).
[INFO]  [STEP 2/5] Validating Secure Boot & Rootfs Staging Payloads...
[INFO]  [+] SoC Fuse Model verified: tegra_fuses.json
[INFO]  [STEP 3/5] Executing Board Flashing (odmfuse / flash.sh)...
[INFO]  [+] Bootloader, EKB, and EROFS dm-verity deployed to target NVMe storage.
[INFO]  [STEP 4/5] Actuating USB Relay for Cold Production Reboot...
[INFO]  [+] Power cycle completed. Target initializing hardware cold boot.
[INFO]  [STEP 5/5] Streaming UART Console & Asserting Security Checkpoints...
[INFO]  [ASSERT OK] [CP1_SECURE_BOOT] BootROM PKC RSA-3072 Signature Verification
[INFO]  [ASSERT OK] [CP2_OPTEE_FTPM] OP-TEE OS & Early fTPM TA Initialization
[INFO]  [ASSERT OK] [CP3_KERNEL_IMA] Linux 6.8 KSPP Hardening & IMA PCR 10 Hash Chaining
[INFO]  [ASSERT OK] [CP4_DM_VERITY] dm-verity Root Filesystem Cryptographic Integrity
[INFO]  [ASSERT OK] [CP5_SECURE_MTLS] Secure World OP-TEE PKCS#11 TLS 1.3 mTLS Handshake
==================================================
HIL Pipeline Summary: PASS (5 / 5 Checkpoints Passed)
==================================================
  [PASS] CP1_SECURE_BOOT: BootROM PKC RSA-3072 Signature Verification
  [PASS] CP2_OPTEE_FTPM: OP-TEE OS & Early fTPM TA Initialization
  [PASS] CP3_KERNEL_IMA: Linux 6.8 KSPP Hardening & IMA PCR 10 Hash Chaining
  [PASS] CP4_DM_VERITY: dm-verity Root Filesystem Cryptographic Integrity
  [PASS] CP5_SECURE_MTLS: Secure World OP-TEE PKCS#11 TLS 1.3 mTLS Handshake

[+] Physical HIL Security Certification: PASSED (Zero Defects)
```

---

## 5. 요약 및 권장 실무 수칙

1. **가상(Virtual)과 물리(Physical) 매트릭스 병행**: PR 단계에서는 신속한 QEMU 가상 검증으로 로직 결함을 걸러내고, 머지 전 야간 빌드에서는 HIL 물리 테스트베드를 통해 온칩 하드웨어 특성을 최종 인증할 것.
2. **무인 릴레이 제어 표준화**: USB 릴레이를 이용한 전원 사이클링과 복구 모드 진입 시퀀스를 전면 자동화하여 인간 작업자의 조작 오차 및 하드웨어 벽돌화 위험을 원천 제거할 것.
3. **엄격한 부팅 체크포인트 어설션**: 부팅 완료 여부만 보지 않고, Secure Boot 활성화, fTPM 바인딩, dm-verity 무손상 등 5대 보안 기준을 실시간 UART로 전수 검증할 것.