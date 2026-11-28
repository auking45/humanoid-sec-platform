---
title: "06. 양자 내성 암호(PQC)와 하이브리드 전환: 내일의 양자 공격 대비"
description: "쇼어 알고리즘과 HNDL 위협, NIST FIPS 203 (ML-KEM-768) 하이브리드 키 교환, FIPS 204 (ML-DSA-65) 듀얼 서명"
---

> **문서 목적**: 양자 컴퓨팅(CRQC) 발전에 따른 기존 공개키 암호체계(RSA, ECC)의 붕괴 위협(Shor 알고리즘)과 Harvest Now, Decrypt Later(HNDL) 공격을 이해하고, 휴머노이드 로봇 플랫폼에 적용된 NIST 표준 양자 내성 암호(FIPS 203 ML-KEM-768, FIPS 204 ML-DSA-65)와 하이브리드(Hybrid) 보안 전환 아키텍처를 입문자 눈높이에서 알기 쉽게 설명함.  
> **대상 독자**: 시스템 보안 입문자, 로봇 소프트웨어 엔지니어, 임베디드 네트워크/인프라 설계자  
> **상태**: Production Guide  

> [!TIP] 📽️ **세미나 발표 슬라이드 (Reveal.js Presentation)**
> 본 기술 가이드의 핵심 내용을 시각화한 대화형 전체화면 세미나 발표 슬라이드를 제공함:
> 👉 **[인터랙티브 슬라이드 쇼 열기 (`guide_06_post_quantum_cryptography_pqc.html`)](/humanoid-sec-platform/presentations/guide_06_post_quantum_cryptography_pqc.html)** (새 창 전체화면) | [📊 전체 발표자료 허브](/humanoid-sec-platform/presentations/index.html)  

---

## 1. 양자 컴퓨터의 암호학적 위협: "내일의 컴퓨터가 오늘의 암호를 푼다"

휴머노이드 로봇은 고속 모션 제어, 영상 스트리밍, 관절 텔레메트리 등 민감한 실시간 데이터를 클라우드 관제 센터와 주고받음.  
현재 통신 보안(TLS 1.3, SSH) 및 펌웨어 검증(Secure Boot)에 널리 사용되는 암호 알고리즘은 **RSA(소인수분해 문제)**와 **ECC/ECDH(타원곡선 이산대수 문제)**임.

[![Quantum Threat & HNDL](/humanoid-sec-platform/diagrams/quantum_threat_hndl.svg)](/humanoid-sec-platform/diagrams/quantum_threat_hndl.html)
> 💡 *클릭 시 [Archify 인터랙티브 뷰어](/humanoid-sec-platform/diagrams/quantum_threat_hndl.html)로 이동하여 쇼어(Shor) 알고리즘 및 HNDL 스누핑 공격 위협 모델 확인 가능.*

### 1.1. 쇼어(Shor) 알고리즘에 의한 고전 공개키의 무력화
- **고전 컴퓨터**: 2048비트 RSA 키를 소인수분해하거나 256비트 타원곡선 개인키를 역산하려면 우주의 나이보다 긴 연산 시간이 필요함.
- **양자 컴퓨터 (CRQC, Cryptanalytically Relevant Quantum Computer)**: 양자 중첩과 양자 얽힘을 활용하는 **쇼어 알고리즘**을 구동하면, 다항 시간 $O((\log N)^3)$ 안에 RSA 소인수분해 및 ECDH 이산대수 문제를 완전히 해결함.
- **결과**: 양자 컴퓨터가 상용화되는 날, 현재 전 세계에서 사용 중인 RSA-3072, ECC P-256/X25519 기반 서명과 키 교환은 즉시 무력화됨.

### 1.2. 당장 직면한 위험: Harvest Now, Decrypt Later (HNDL)
많은 엔지니어들이 *"양자 컴퓨터는 10년 뒤에나 나올 텐데 지금 당장 걱정할 필요가 있는가?"*라고 반문함. 그러나 공격자들은 이미 행동을 개시함:
1. **패킷 도청 및 저장 (Harvest Now)**: 공격자는 오늘 휴머노이드 로봇과 클라우드가 주고받는 모든 암호화된 TLS 1.3 트래픽을 네트워크 스니퍼로 가로채 대용량 스토리지에 그대로 저장함.
2. **미래 양자 해독 (Decrypt Later)**: 수년 후 충분한 큐비트(Qubit)를 갖춘 양자 컴퓨터가 등장하면, 과거에 캡처해 둔 트래픽 속 X25519 키 교환을 복호화하여 로봇의 과거 설계 기밀, 공장 모션 궤적, 안전 통신 기록을 전부 평문으로 복원함.

> **결론**: 휴머노이드 로봇의 수명 주기(10~15년)를 고려할 때, **데이터가 전송되는 "지금 이 순간" 양자 내성 암호로 보호**되어야 함.

---

## 2. NIST 표준 격자 기반 양자 내성 암호 (PQC)

양자 컴퓨터도 효율적으로 풀 수 없는 수학적 난제(고차원 격자 상의 최단 벡터 문제, LWE: Learning With Errors)를 기반으로 미국 국립표준기술연구원(NIST)이 2024년 8월 공식 제정한 알고리즘이 바로 **FIPS 203 및 FIPS 204**임.

| 표준 규격 | 알고리즘 명칭 | 주요 용도 | 키 및 암호문 크기 특징 | 본 플랫폼 적용처 |
| :--- | :--- | :--- | :--- | :--- |
| **FIPS 203** | **ML-KEM-768** (Module-Lattice KEM) | 키 교환 및 캡슐화 (KEM) | 공개키 1,184B / 암호문 1,088B / 비밀키 2,400B | TLS 1.3 관제 세션 마스터키 교환 |
| **FIPS 204** | **ML-DSA-65** (Module-Lattice DSA) | 전자서명 및 무결성 검증 | 공개키 1,952B / 서명 3,309B / 비밀키 4,032B | 펌웨어/커널/스토리지 듀얼 서명 |

---

## 3. 하이브리드 TLS 1.3 키 교환: X25519 + ML-KEM-768

휴머노이드 플랫폼은 기존 검증된 타원곡선 디피-헬만(X25519)과 양자 내성 KEM(ML-KEM-768)을 결합한 **하이브리드 키 교환(Hybrid Key Exchange)**을 구현함:

[![PQC Hybrid mTLS Handshake](/humanoid-sec-platform/diagrams/pqc_hybrid_mtls.svg)](/humanoid-sec-platform/diagrams/pqc_hybrid_mtls.html)
> 💡 *클릭 시 [Archify 인터랙티브 뷰어](/humanoid-sec-platform/diagrams/pqc_hybrid_mtls.html)로 이동하여 하이브리드 키 교환 및 HKDF-Extract-and-Expand 시퀀스 확인 가능.*

### 3.1. 하이브리드 결합 방식의 원리
신규 알고리즘인 PQC만을 단독으로 신뢰하는 것은 암호 분석상의 미지의 취약점 위험이 존재함. 따라서 두 알고리즘의 비밀을 결합함:
1. 클라이언트(로봇)는 임시 X25519 공개키와 임시 ML-KEM-768 공개키를 함께 담아 서버에 전송함.
2. 서버는 클라이언트의 공개키를 이용해 X25519 공유 비밀 $SS_{\text{classic}}$과 ML-KEM-768 캡슐화 공유 비밀 $SS_{\text{pqc}}$를 각각 계산함.
3. 두 개의 비밀값을 하나로 연결(Concatenate)한 후 **HKDF-SHA384**를 통해 최종 TLS 세션 마스터 키를 도출함:

$$\text{Master Secret} = \text{HKDF-Extract-and-Expand}(SS_{\text{classic}} \parallel SS_{\text{pqc}})$$

- **보안성 보장 (Both-or-Nothing)**: 공격자가 양자 컴퓨터로 고전 X25519를 풀어도 ML-KEM-768을 풀지 못하면 마스터 키를 얻을 수 없음. 반대로 만약 미래에 격자 암호에 수학적 결함이 발견되더라도 고전 X25519가 뚫리지 않는 한 세션 보안이 유지됨.

---

## 4. 듀얼 서명(Dual-Signature) 검증 메커니즘

부팅 펌웨어, L4T 커널 이미지, dm-verity 해시 테이블에 대해 고전 서명(RSA-3072)과 PQC 서명(ML-DSA-65)을 동시에 검증하는 **듀얼 서명 컨테이너** 구조를 적용함:

[![PQC Dual Signature Verification](/humanoid-sec-platform/diagrams/pqc_dual_signature.svg)](/humanoid-sec-platform/diagrams/pqc_dual_signature.html)
> 💡 *클릭 시 [Archify 인터랙티브 뷰어](/humanoid-sec-platform/diagrams/pqc_dual_signature.html)로 이동하여 듀얼 서명 파싱 및 AND 게이트 검증 파이프라인 확인 가능.*

### 4.1. 듀얼 서명 컨테이너 규격
서명 파일(`.dual.sig`)은 16바이트 표준 바이너리 헤더와 가변 길이 페이로드로 구성됨:
```text
+-----------------------+-----------------------+-----------------------+
| Magic (4B): "PQDS"    | Version (2B): 0x0001  | Flags (2B): 0x0003    |
+-----------------------+-----------------------+-----------------------+
| Classical Len (4B)    | PQC Sig Len (4B)      | Reserved (0B)         |
+-----------------------+-----------------------+-----------------------+
| Classical RSA-3072 Signature (384 bytes)                              |
+-----------------------------------------------------------------------+
| PQC ML-DSA-65 Signature (3,309 bytes)                                 |
+-----------------------------------------------------------------------+
```

### 4.2. 무조건적 AND 게이트 검증
로봇의 부트로더 및 커널 서명 검증 헬퍼(`sign_helper.sh pqc-verify`)는 다음 논리 규칙을 강제함:
- **검증 규칙**: $\text{Result} = \text{Verify}_{\text{RSA3072}}(M, \sigma_c) \land \text{Verify}_{\text{ML-DSA-65}}(M, \sigma_q)$
- 두 서명 중 **단 하나라도 불일치하거나 손상되면 시스템 부팅 또는 모듈 적재가 즉각 차단(Kernel Panic / Boot Halt)**됨.
- 고전 키 탈취 공격과 미래 양자 서명 위조 공격을 동시에 방어함.

---

## 5. 실습: PQC 듀얼 서명 및 하이브리드 핸드셰이크 실행

플랫폼 CLI 환경에서 PQC 명령어를 직접 테스트할 수 있음:

### 5.1. PQC 키 생성 및 상태 확인
```bash
# NIST FIPS 203 / 204 키쌍 초기화
python3 keys_hsm/pqc_helper.py init-keys
```
- 공개키는 `keys_hsm/certs/pqc/`에 저장되어 git 형상 관리에 포함됨.
- 비밀키는 `.cache/pqc_keys/`에 0600 권한으로 안전하게 격리되어 평문 노출이 원천 차단됨.

### 5.2. 듀얼 서명 생성 및 검증
```bash
# 대상 파일 서명 (RSA-3072 + ML-DSA-65)
./keys_hsm/sign_helper.sh pqc-sign --in /tmp/motion_plan.bin --out /tmp/motion_plan.bin.dual.sig

# 서명 검증
./keys_hsm/sign_helper.sh pqc-verify --in /tmp/motion_plan.bin --sig /tmp/motion_plan.bin.dual.sig
```

### 5.3. 양자 공격 시나리오(ATK-11) 자동 검증
```bash
# ATK-11 HNDL 양자 도청 및 격자 방어 단위 검증
python3 -m unittest tests.test_attack_scenarios.TestRedBlueAttackScenarios.test_atk11_quantum_cryptanalysis_and_hndl_defense -v

# 전체 11종 레드/블루 팀 공격-방어 시뮬레이션 일괄 구동
./humanoid.sh attack
```
- 고전 X25519가 가상 양자 컴퓨터에 의해 풀리더라도, 하이브리드 ML-KEM-768 캡슐화로 인해 텔레메트리 복호화가 완벽히 차단(`BLOCKED`)됨을 확인 가능함.