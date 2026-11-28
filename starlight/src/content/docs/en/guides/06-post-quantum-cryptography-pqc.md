---
title: "06. Post-Quantum Cryptography & Hybrid Migration: Preparing for Quantum Threats"
description: "Shor's algorithm and HNDL threats, NIST FIPS 203 (ML-KEM-768) hybrid key exchange, and FIPS 204 (ML-DSA-65) dual signatures"
---

> **Purpose**: Explain the cryptographic threats posed by Cryptanalytically Relevant Quantum Computers (CRQCs), Shor's algorithm, and Harvest Now, Decrypt Later (HNDL) attacks against classical public-key cryptography (RSA, ECC), and introduce NIST standardized Post-Quantum Cryptography (FIPS 203 ML-KEM-768, FIPS 204 ML-DSA-65) and the hybrid migration architecture implemented in the Humanoid Security Platform.  
> **Target Audience**: Security beginners, robot software engineers, embedded networking and infrastructure architects.  
> **Status**: Production Guide  

> [!TIP] 📽️ **Seminar Presentation Slides (Reveal.js)**
> An interactive full-screen seminar slide deck visualizing the core concepts of this guide is available:
> 👉 **[Open Interactive Slide Deck (`guide_06_post_quantum_cryptography_pqc.html`)](/humanoid-sec-platform/presentations/guide_06_post_quantum_cryptography_pqc.html)** (New Window Fullscreen) | [📊 Presentation Hub](/humanoid-sec-platform/presentations/index.html)  

---

## 1. The Quantum Threat: "Tomorrow's Computer Breaking Today's Secrets"

Humanoid robots continuously exchange sensitive real-time data with cloud fleet management centers, including high-speed motion commands, video feeds, and joint actuator telemetry.  
Currently, communication security (TLS 1.3, SSH) and firmware authentication (Secure Boot) rely on **RSA (Integer Factorization Problem)** and **ECC/ECDH (Elliptic Curve Discrete Logarithm Problem)**.

[![Quantum Threat & HNDL](/humanoid-sec-platform/diagrams/quantum_threat_hndl.svg)](/humanoid-sec-platform/diagrams/quantum_threat_hndl.html)
> 💡 *Click to open the [Archify Interactive Viewer](/humanoid-sec-platform/diagrams/quantum_threat_hndl.html) for Shor's algorithm and HNDL snooping threat models.*

### 1.1. Invalidation of Classical Public-Key Cryptography by Shor's Algorithm
- **Classical Computers**: Factoring a 2048-bit RSA key or solving a 256-bit elliptic curve discrete logarithm requires computation time exceeding the age of the universe.
- **Quantum Computers (CRQC)**: Using quantum superposition and entanglement, **Shor's algorithm** solves both integer factorization and discrete logarithms in polynomial time $O((\log N)^3)$.
- **Consequence**: When scalable quantum computers become operational, all RSA-3072 and ECC P-256/X25519 signatures and key exchanges across the globe will be broken immediately.

### 1.2. The Immediate Threat: Harvest Now, Decrypt Later (HNDL)
Many engineers ask, *"If quantum computers are still years away, why act today?"* Adversaries are already exploiting this transition window:
1. **Packet Interception & Storage (Harvest Now)**: Adversaries eavesdrop on all encrypted TLS 1.3 traffic between humanoid robots and clouds today, archiving the ciphertext indefinitely.
2. **Future Quantum Decryption (Decrypt Later)**: Once CRQCs with sufficient qubits emerge, adversaries run Shor's algorithm to compute the ephemeral private keys, decrypting historical telemetry, intellectual property, motion trajectories, and safety logs.

> **Takeaway**: Because humanoid robots operate over a 10–15 year lifespan, **data transmitted today must be secured with post-quantum cryptography immediately**.

---

## 2. NIST Standardized Lattice-Based PQC

Post-Quantum Cryptography relies on mathematical problems that quantum computers cannot solve efficiently, primarily the Learning With Errors (LWE) and Shortest Vector Problem (SVP) on high-dimensional lattices. In August 2024, NIST officially standardized **FIPS 203 and FIPS 204**:

| Standard | Algorithm | Function | Key / Ciphertext Sizes | Implementation Target |
| :--- | :--- | :--- | :--- | :--- |
| **FIPS 203** | **ML-KEM-768** (Module-Lattice KEM) | Key Encapsulation & Exchange | PK: 1,184B / CT: 1,088B / SK: 2,400B | TLS 1.3 Control Session Master Key |
| **FIPS 204** | **ML-DSA-65** (Module-Lattice DSA) | Digital Signatures | PK: 1,952B / Sig: 3,309B / SK: 4,032B | Firmware, Kernel, and dm-verity Dual Signatures |

---

## 3. Hybrid TLS 1.3 Key Exchange: X25519 + ML-KEM-768

The platform implements a **Hybrid Key Exchange** mechanism combining classical X25519 with lattice-based ML-KEM-768:

[![PQC Hybrid mTLS Handshake](/humanoid-sec-platform/diagrams/pqc_hybrid_mtls.svg)](/humanoid-sec-platform/diagrams/pqc_hybrid_mtls.html)
> 💡 *Click to open the [Archify Interactive Viewer](/humanoid-sec-platform/diagrams/pqc_hybrid_mtls.html) for hybrid key exchange and HKDF-Extract-and-Expand sequences.*

### 3.1. How the Hybrid Combination Works
Relying solely on novel PQC algorithms carries potential cryptanalytic risk. Combining classical and quantum-safe algorithms eliminates this:
1. The robot client sends an ephemeral X25519 public key alongside an ephemeral ML-KEM-768 public key to the fleet server.
2. The server derives the classical shared secret $SS_{\text{classic}}$ and encapsulates the PQC shared secret $SS_{\text{pqc}}$.
3. Both secrets are concatenated and passed through **HKDF-SHA384** to derive the final TLS master key:

$$\text{Master Secret} = \text{HKDF-Extract-and-Expand}(SS_{\text{classic}} \parallel SS_{\text{pqc}})$$

- **Both-or-Nothing Security**: If an adversary breaks classical X25519 using a quantum computer, they still cannot derive the master key without solving the lattice LWE problem of ML-KEM-768. Conversely, if a future flaw is found in lattice math, classical ECDH ensures communication remains secure.

---

## 4. Dual-Signature Verification Mechanism

The platform enforces a **Dual-Signature Container** standard for boot firmware, kernel images, and dm-verity hash trees:

[![PQC Dual Signature Verification](/humanoid-sec-platform/diagrams/pqc_dual_signature.svg)](/humanoid-sec-platform/diagrams/pqc_dual_signature.html)
> 💡 *Click to open the [Archify Interactive Viewer](/humanoid-sec-platform/diagrams/pqc_dual_signature.html) for container parsing and dual AND-gate verification.*

### 4.1. Dual-Signature Container Format
The signature file (`.dual.sig`) consists of a 16-byte binary header followed by concatenated signatures:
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

### 4.2. Strict Logical AND Verification
The platform signature verification helper (`sign_helper.sh pqc-verify`) enforces:
$$\text{Result} = \text{Verify}_{\text{RSA3072}}(M, \sigma_c) \land \text{Verify}_{\text{ML-DSA-65}}(M, \sigma_q)$$
If either signature is corrupted or missing, execution is halted immediately (Kernel Panic / Boot Halt), defending against both current key theft and future quantum forgery.

---

## 5. Hands-on: Running PQC Dual Signing & Hybrid Handshakes

You can verify PQC operations using the platform CLI tools:

### 5.1. Key Initialization
```bash
# Initialize NIST FIPS 203 / 204 Keypairs
python3 keys_hsm/pqc_helper.py init-keys
```

### 5.2. Dual Signing and Verification
```bash
# Sign arbitrary payload with RSA-3072 + ML-DSA-65
./keys_hsm/sign_helper.sh pqc-sign --in /tmp/motion_plan.bin --out /tmp/motion_plan.bin.dual.sig

# Verify dual signature container
./keys_hsm/sign_helper.sh pqc-verify --in /tmp/motion_plan.bin --sig /tmp/motion_plan.bin.dual.sig
```

### 5.3. ATK-11 Attack Scenario Automated Verification
```bash
# Run unit test for ATK-11 HNDL defense
python3 -m unittest tests.test_attack_scenarios.TestRedBlueAttackScenarios.test_atk11_quantum_cryptanalysis_and_hndl_defense -v

# Run full 11-attack test suite
./humanoid.sh attack
```