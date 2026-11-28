---
title: "07. 기능 안전과 Secure World 긴급 제동 킬스위치: 모터 폭주 방어"
description: "액추에이터 탈취 위협, OP-TEE 전용 Secure GPIO 릴레이 물리 격리, Watchdog FIQ 및 Safe Torque-Off"
---

> **문서 목적**: 로봇이 해킹당해 리눅스 커널이 장악되었을 때 발생할 수 있는 관절 모터의 물리적 폭주 위협을 이해하고, ARM TrustZone 및 OP-TEE Secure World 기반의 하드웨어 전원 격리 릴레이, Secure Watchdog FIQ 인터럽트, 암호학적 E-Stop을 통한 Safe Torque-Off(STO) 페일세이프 메커니즘을 입문자 눈높이에서 알기 쉽게 설명함.  
> **대상 독자**: 로봇 제어 엔지니어, 임베디드 기능 안전(Safety) 설계자, 시스템 보안 입문자  
> **상태**: Production Guide  

> [!TIP] 📽️ **세미나 발표 슬라이드 (Reveal.js Presentation)**
> 본 기술 가이드의 핵심 내용을 시각화한 대화형 전체화면 세미나 발표 슬라이드를 제공함:
> 👉 **[인터랙티브 슬라이드 쇼 열기 (`guide_07_functional_safety_and_emergency_killswitch.html`)](/humanoid-sec-platform/presentations/guide_07_functional_safety_and_emergency_killswitch.html)** (새 창 전체화면) | [📊 전체 발표자료 허브](/humanoid-sec-platform/presentations/index.html)  

---

## 1. 물리적 위험의 실체: "소프트웨어 침해가 살인 무기가 될 때"

웹 서버나 PC가 해킹당하면 데이터 유출이나 랜섬웨어 감염 등의 논리적 피해에 그침.  
하지만 **수십 개의 고출력 BLDC 모터와 고용량 배터리를 장착한 100kg 이상의 휴머노이드 로봇**이 해킹당하면 상황은 완전히 달라짐:

[![Safety Kill-Switch Architecture](/humanoid-sec-platform/diagrams/safety_killswitch_architecture.svg)](/humanoid-sec-platform/diagrams/safety_killswitch_architecture.html)
> 💡 *클릭 시 [Archify 인터랙티브 뷰어](/humanoid-sec-platform/diagrams/safety_killswitch_architecture.html)로 이동하여 Normal World 격리 및 Secure GPIO 물리 릴레이 제어 아키텍처 확인 가능.*

### 1.1. 커널 레벨 액추에이터 탈취 (Actuator Hijack)
1. **취약점 공격**: 공격자가 제로데이 취약점으로 Normal World Linux 커널(Ring 0)의 루트 권한을 장악함.
2. **모터 드라이버 오버라이드**: 모터 드라이버(`CAN`, `EtherCAT`)를 직접 조작하여 관절 속도와 토크 리미트를 강제로 해제하고 작업자 방향으로 최고 속도 충돌 명령을 내림.
3. **소프트웨어 셧다운 무력화**: 사용자가 키보드나 GUI에서 `sudo shutdown` 또는 프로세스 킬을 시도하더라도, 커널 시스템 콜 계층이 이미 악성코드에 의해 후킹되어 있어 시스템 종료 명령을 완전히 무시함.

> **핵심 원칙**: 침해당한 운영체제(Linux) 스스로에게 안전을 맡길 수 없음. **소프트웨어와 물리적으로 분리된 하드웨어 보안 영역(TrustZone)**이 개입해야 함.

---

## 2. Secure World 물리 전원선 릴레이 격리 (Hardware Isolation)

휴머노이드 플랫폼은 모터 인버터로 공급되는 주 전원선(Relay VDD)의 제어권을 Normal World Linux에 일절 부여하지 않음:

### 2.1. 하드웨어 배선 분리
- **보안 전용 GPIO (Secure GPIO)**: 전원 차단 릴레이 신호선은 SoC의 TrustZone 전용 하드웨어 핀에만 연결됨.
- **MMU 페이지 테이블 비매핑**: Linux 커널의 가상 메모리 공간에는 이 GPIO 제어 레지스터의 주소가 전혀 매핑되지 않음. 리눅스 루트 권한자나 루트킷이 `/dev/mem`을 조작하더라도 해당 핀을 조작하는 것은 하드웨어 버스 수준에서 원천 차단됨.
- **오직 S-EL0 TA만 제어 가능**: OP-TEE 내부의 신뢰 애플리케이션(`safety_killswitch_ta`)만이 릴레이를 ON/OFF할 수 있음.

---

## 3. 하드웨어 Secure Watchdog과 Safe Torque-Off (STO)

커널이 프리징되거나 해킹당해 정상적인 보고를 하지 못할 경우를 대비하여 **Secure Watchdog 타이머**가 동작함:

[![Safety Emergency Brake Sequence](/humanoid-sec-platform/diagrams/safety_emergency_brake.svg)](/humanoid-sec-platform/diagrams/safety_emergency_brake.html)
> 💡 *클릭 시 [Archify 인터랙티브 뷰어](/humanoid-sec-platform/diagrams/safety_emergency_brake.svg)로 이동하여 Watchdog 만료 및 클라우드 서명 E-Stop 비상 제동 시퀀스 확인 가능.*

### 3.1. 무결성 하트비트 핑 (100ms)
1. Linux 커널의 안전 데몬은 **100ms마다** Secure World로 SMC(Secure Monitor Call)를 호출함.
2. 이때 fTPM PCR 10의 최신 측정값과 정상 커널 서명을 담은 하트비트 증거를 제출함.
3. OP-TEE는 증거가 유효할 때만 Secure Watchdog 타이머를 200ms 후로 연장 리셋함.

### 3.2. 타임아웃 만료 및 FIQ 인터럽트 발생 (200ms)
- 커널이 해킹당해 무결성이 깨지거나, 프로세스가 프리징되어 200ms 동안 유효한 하트비트를 보내지 못하면:
  - **하드웨어 FIQ(Fast Interrupt)** 인터럽트가 TrustZone 내부에서 발생함.
  - S-EL0 TA가 릴레이 제어 핀을 `LOW`로 떨어뜨려 **모터 인버터 전원을 즉각 단선(Power Cutoff)**시킴.
  - 모터는 토크를 완전히 잃고 안전 제동 상태(Safe Torque-Off)로 진입하여 물리적 폭주를 방지함.
  - 동시에 PSCI 호출을 통해 오염된 Normal World CPU 코어를 영구 동결(Freeze) 조치함.

---

## 4. 클라우드 암호화 서명 비상 정지 (Cryptographic E-Stop)

외부 통신망을 통한 원격 비상 정지 명령 또한 스푸핑과 재전송 공격을 방어하기 위해 암호학적으로 보호됨:

### 4.1. Nonce와 디지털 서명 검증
- 관제 센터는 긴급 상황 시 단회용 난수(Nonce)와 관제 CA 비밀키로 서명된 E-Stop 패킷을 발송함.
- 로봇의 리눅스 네트워크 스택을 거치지 않고 Secure World가 직통으로 서명과 신선도를 검증함.
- 검증 통과 시 **50ms 이내에 물리 모터 릴레이가 차단**됨.
- 공격자가 이전에 전송된 정상 E-Stop 패킷을 캡처해 두었다가 다시 쏘더라도(Replay Attack), 이미 소비된 Nonce는 Secure World 메모리에서 즉시 기각됨.

---

## 5. 실습: 긴급 제동 킬스위치 및 공격 방어 검증

플랫폼 CLI 및 테스트 슈트를 통해 비상 정지 메커니즘을 직접 검증할 수 있음:

### 5.1. E-Stop 디스패처 시뮬레이션
```bash
# 서명 생성 및 모터 릴레이 비상 차단 테스트
python3 apps/safety_agent/cloud_estop.py --test-trip
```
- 출력 결과: `SAFE_TORQUE_OFF: Motor relay de-energized via Secure World (<50ms)` 확인.

### 5.2. ATK-12 액추에이터 탈취 공격 및 방어 단위 테스트
```bash
# ATK-12 전용 단위 검증
python3 -m unittest tests.test_attack_scenarios.TestRedBlueAttackScenarios.test_atk12_actuator_hijack_and_tee_killswitch_defense -v

# 전체 12종 통합 공격 시뮬레이션 일괄 실행
./humanoid.sh attack
```
- 결과: `12 / 12 Attacks Blocked (100% Defense)` 달성 확인.