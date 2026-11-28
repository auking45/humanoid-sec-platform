---
title: "08. 보안 A/B 듀얼 슬롯 OTA와 eMMC RPMB 롤백 방지: 무중단 복원력"
description: "원격 펌웨어 업데이트 중 전원 차단 벽돌화 방어, A/B 슬롯 자동 롤백 및 eMMC RPMB 하드웨어 안티롤백"
---

> **문서 목적**: 원격지에서 운용되는 휴머노이드 로봇의 무선 펌웨어 업데이트(OTA) 중 발생할 수 있는 전원 차단 벽돌화(Bricking), 손상 슬롯 부팅 루프(Bootloop), 과거 취약 버전으로의 강제 다운그레이드(Rollback Attack) 위협을 분석하고, A/B 듀얼 파티션 무중단 플래싱, 3-Strike 자동 폴백, eMMC RPMB 하드웨어 모노토닉 보안 버전(SVN) 방어 메커니즘을 입문자 눈높이에서 알기 쉽게 설명함.  
> **대상 독자**: 임베디드 펌웨어 엔지니어, 로봇 함체 유지보수 인프라 아키텍트, 시스템 보안 입문자  
> **상태**: Production Guide  

> [!TIP] 📽️ **세미나 발표 슬라이드 (Reveal.js Presentation)**
> 본 기술 가이드의 핵심 내용을 시각화한 대화형 전체화면 세미나 발표 슬라이드를 제공함:
> 👉 **[인터랙티브 슬라이드 쇼 열기 (`guide_08_secure_ab_ota_and_anti_rollback.html`)](/humanoid-sec-platform/presentations/guide_08_secure_ab_ota_and_anti_rollback.html)** (새 창 전체화면) | [📊 전체 발표자료 허브](/humanoid-sec-platform/presentations/index.html)  

---

## 1. 펌웨어 무선 업데이트의 딜레마: "업데이트하다 로봇이 멈추면 누가 고치러 가는가?"

공장, 건설 현장, 재난 지역 등에서 원격 자율 작동하는 휴머노이드 로봇은 물리적 접근이 매우 제한적임.  
이때 무선(OTA, Over-The-Air)으로 OS나 커널을 업데이트할 때 다음과 같은 치명적 장애가 발생할 수 있음:

[![A/B Slot Fallback Sequence](/humanoid-sec-platform/diagrams/ota_ab_slot_fallback.svg)](/humanoid-sec-platform/diagrams/ota_ab_slot_fallback.html)
> 💡 *클릭 시 [Archify 인터랙티브 뷰어](/humanoid-sec-platform/diagrams/ota_ab_slot_fallback.svg)로 이동하여 A/B 슬롯 시험 부팅 카운터 차감 및 3회 실패 시 자동 복구 시퀀스 확인 가능.*

### 1.1. 단일 파티션 업데이트의 위험성
1. **플래시 도중 전원 차단 (Bricking)**: 단일 파티션 환경에서 롬 라이팅 도중 배터리가 방전되거나 통신이 끊기면 커널 이미지가 깨져 로봇이 영구 부팅 불능(Brick) 상태에 빠짐.
2. **신규 이미지 부팅 루프 (Bootloop)**: 업데이트된 커널의 하드웨어 드라이버 버그나 dm-verity 해시 불일치로 인해 부팅 직후 커널 패닉이 반복되어 원격 관제망에 다시는 접속하지 못함.

---

## 2. A/B 듀얼 슬롯 파티션 무중단 업데이트 (Hitless A/B Staging)

이 문제를 근본적으로 해결하기 위해 스토리지를 두 개의 대칭 파티션(`Slot A`와 `Slot B`)으로 분할 운용함:

### 2.1. 백그라운드 비활성 슬롯 기록
- 현재 로봇이 `Slot A`로 정상 동작 중이라면, 클라우드로부터 수신한 신규 펌웨어(v1.1)는 **가동을 멈추지 않고 비활성 상태인 `Slot B`에 기록**됨.
- 다운로드나 플래싱 과정에서 전원이 꺼지더라도 현재 동작 중인 `Slot A`는 전혀 영향받지 않으므로 벽돌화가 원천 배제됨.

### 2.2. 3-Strike 시험 부팅 (Trial Countdown) 및 자동 롤백 (Fallback)
1. 기록이 완료되면 부트로더에게 *"다음 부팅 타겟은 Slot B이며, 시험 횟수는 3회"*라는 메타데이터를 전달하고 재부팅함.
2. `Slot B`로 부팅을 시도할 때마다 시험 카운터가 `3 -> 2 -> 1`로 차감됨.
3. 만약 dm-verity 해시 오류나 커널 패닉으로 3회 연속 정상 부팅 신호(`mark_successful`)를 찍지 못하면:
   - **부트로더가 개입하여 활성 슬롯을 이전 정상 상태인 `Slot A`로 즉각 롤백**함.
   - 로봇은 30초 이내에 이전 버전으로 안전 복구되어 관제 센터에 *"업데이트 실패 및 슬롯 롤백 완료"* 텔레메트리를 보고함.

---

## 3. 취약한 구버전으로의 다운그레이드 공격 (Rollback Attack)

서명 검증만으로는 완벽한 보안을 달성할 수 없음. 공격자들은 **"공식 서명된 과거의 취약한 펌웨어"**를 악용함:

[![eMMC RPMB Anti-Rollback Pipeline](/humanoid-sec-platform/diagrams/ota_rpmb_anti_rollback.svg)](/humanoid-sec-platform/diagrams/ota_rpmb_anti_rollback.html)
> 💡 *클릭 시 [Archify 인터랙티브 뷰어](/humanoid-sec-platform/diagrams/ota_rpmb_anti_rollback.svg)로 이동하여 eMMC RPMB 모노토닉 SVN 카운터 검증 및 다운그레이드 차단 파이프라인 확인 가능.*

### 3.1. 다운그레이드 공격의 원리
- 제조사가 1년 전 배포했던 펌웨어 v1.0은 치명적인 권한 상승 버그가 존재하여 패치된 상태임.
- 공격자는 패치된 최신 로봇(v2.0)에 과거 공식 펌웨어 v1.0 패키지를 주입함.
- Secure Boot 검증기는 v1.0의 제조사 서명이 진본이므로 통과시키게 됨.
- 결과적으로 시스템은 이미 해결된 과거의 제로데이 취약점에 다시 노출됨.

---

## 4. eMMC RPMB 하드웨어 모노토닉 보안 버전(SVN) 방어

본 플랫폼은 소프트웨어 파일이 아닌 **플래시 칩 내부의 하드웨어 보안 영역(eMMC RPMB)**을 통해 다운그레이드를 방어함:

### 4.1. Replay-Protected Memory Block (RPMB)
- eMMC/UFS 칩 내부에는 출하 시 공장에서 퓨징된 비밀키로 HMAC-SHA256 인증을 거쳐야만 쓸 수 있는 RPMB 영역이 존재함.
- 일반적인 리눅스 파일시스템 포맷이나 eMMC 칩오프 파티션 덮어쓰기로도 RPMB 내부 카운터는 조작할 수 없음.

### 4.2. 모노토닉 SVN 카운터 검증 규칙
- 모든 펌웨어 패키지 헤더에는 **Security Version Number (SVN)**가 기표됨.
- OP-TEE S-EL0 안티롤백 엔진(`rpmb_rollback_engine.py`)은 다음 검증을 강제함:
  - $\text{SVN}_{\text{package}} < \text{SVN}_{\text{RPMB}} \implies$ **다운그레이드 공격 탐지 (`ROLLBACK_DETECTED`), 플래시 쓰기 전면 거절** (`ATK-13`).
  - $\text{SVN}_{\text{package}} \ge \text{SVN}_{\text{RPMB}} \implies$ 갱신 인가 및 성공적 부팅 후 RPMB 하드웨어 카운터 단조 증가(Increment).

---

## 5. 실습: A/B 슬롯 폴백 및 RPMB 안티롤백 검증

플랫폼 CLI 및 테스트 슈트를 통해 A/B 슬롯 전환과 다운그레이드 방어를 직접 검증할 수 있음:

### 5.1. 현재 A/B 슬롯 상태 및 하드웨어 SVN 확인
```bash
python3 apps/ota_agent/ota_package_verifier.py --status
```
- 출력 결과: `Active Slot: slot_a`, `Hardware RPMB SVN: 2` 및 각 슬롯 상세 메타데이터 확인.

### 5.2. ATK-13 다운그레이드 및 A/B 롤백 복구 단위 테스트
```bash
# ATK-13 전용 단위 검증
python3 -m unittest tests.test_attack_scenarios.TestRedBlueAttackScenarios.test_atk13_firmware_downgrade_and_ab_fallback_defense -v

# 전체 13종 통합 공격 시뮬레이션 일괄 실행
./humanoid.sh attack
```
- 결과: `13 / 13 Attacks Blocked (100% Defense)` 달성 확인.