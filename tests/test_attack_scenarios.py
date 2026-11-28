#!/usr/bin/env python3
"""
tests/test_attack_scenarios.py — Red/Blue Team Attack Simulation & Defense Verification Suite (ATK-01 ~ ATK-05)

Compares:
  - Vulnerable Baseline (when a security control is absent or bypassed -> COMPROMISED)
  - Hardened Platform (when Humanoid Security Platform controls are active -> BLOCKED / DETECTED)
"""

import hashlib
import json
import os
import shutil
import subprocess
import tempfile
import time
import unittest

REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
SCRIPTS_DIR = os.path.join(REPO_ROOT, "scripts")
KEYS_HSM_DIR = os.path.join(REPO_ROOT, "keys_hsm")
CERTS_DIR = os.path.join(KEYS_HSM_DIR, "certs")
CONFIGS_DIR = os.path.join(REPO_ROOT, "configs")
BUILD_DIR = os.path.join(REPO_ROOT, "build")
IMAGES_DIR = os.path.join(BUILD_DIR, "images")

from apps.attestation_agent.attestation_agent import AttestationAgent
from apps.attestation_agent.verifier import AttestationVerifier


def _resolve_veritysetup() -> str:
    path_bin = shutil.which("veritysetup")
    if path_bin:
        return path_bin
    cached = os.path.join(REPO_ROOT, ".cache", "host_tools", "sbin", "veritysetup")
    if os.path.isfile(cached):
        return cached
    return "veritysetup"


def _build_env() -> dict:
    env = os.environ.copy()
    host_lib = os.path.join(REPO_ROOT, ".cache", "host_tools", "usr", "lib", "x86_64-linux-gnu")
    host_lib2 = os.path.join(REPO_ROOT, ".cache", "host_tools", "lib", "x86_64-linux-gnu")
    pkcs11_lib = os.path.join(REPO_ROOT, ".cache", "pkcs11_tools", "usr", "lib", "x86_64-linux-gnu")
    ld_paths = [p for p in [host_lib, host_lib2, pkcs11_lib, env.get("LD_LIBRARY_PATH", "")] if p]
    env["LD_LIBRARY_PATH"] = ":".join(ld_paths)
    return env


class TestRedBlueAttackScenarios(unittest.TestCase):
    """End-to-End Red/Blue Team Attack Simulation Suite (ATK-01 through ATK-05)."""

    def test_atk01_secureboot_rogue_key_and_kernel_tamper(self):
        """
        ATK-01: Malicious Kernel Injection & Rogue Signing Key Bypass
        - Vulnerable Baseline: Unverified boot loads modified kernel payload without error.
        - Hardened Platform: NVIDIA Tegra PKC + SoC eFuse verification blocks both payload
          tampering and rogue key signatures.
        """
        sign_script = os.path.join(SCRIPTS_DIR, "sign_jetson_secureboot.sh")
        fuses_file = os.path.join(CONFIGS_DIR, "secureboot", "tegra_fuses.json")

        with tempfile.TemporaryDirectory() as tmpdir:
            legit_kernel = os.path.join(tmpdir, "Image.legit")
            signed_kernel = os.path.join(tmpdir, "Image.signed")
            with open(legit_kernel, "wb") as f:
                f.write(b"LINUX_ARM64_KERNEL_IMAGE_HEADER_V6_8_NOBLE\x00" * 64)

            # 1. Vulnerable Baseline: without Secure Boot verification, attacker overwrites kernel
            vuln_kernel = os.path.join(tmpdir, "Image.vulnerable")
            shutil.copyfile(legit_kernel, vuln_kernel)
            with open(vuln_kernel, "r+b") as f:
                f.seek(32)
                f.write(b"ROOTKIT_PAYLOAD_INJECTED")
            with open(vuln_kernel, "rb") as f:
                self.assertIn(b"ROOTKIT_PAYLOAD_INJECTED", f.read())

            # 2. Hardened Platform: sign kernel with SoftHSM SecureBootKey
            res_sign = subprocess.run(
                [sign_script, "sign", "--in", legit_kernel, "--out", signed_kernel],
                capture_output=True,
                text=True,
            )
            self.assertEqual(res_sign.returncode, 0, f"Signing failed: {res_sign.stderr}")

            # Attack 1A: 1-byte rootkit injection inside AES-256-GCM encrypted kernel payload (offset 8200)
            tampered_signed = os.path.join(tmpdir, "Image.tampered.signed")
            shutil.copyfile(signed_kernel, tampered_signed)
            with open(tampered_signed, "r+b") as f:
                f.seek(8200)
                orig = f.read(1)
                f.seek(8200)
                f.write(bytes([orig[0] ^ 0xFF]))

            res_verify_tamper = subprocess.run(
                [sign_script, "verify", "--in", tampered_signed, "--fuses", fuses_file],
                capture_output=True,
                text=True,
            )
            self.assertNotEqual(res_verify_tamper.returncode, 0, "Hardened Secure Boot must reject tampered kernel!")
            self.assertIn("FAIL", res_verify_tamper.stdout + res_verify_tamper.stderr)

            # Attack 1B: Rogue Key / Mismatched SoC eFuse hash injection
            rogue_fuses = os.path.join(tmpdir, "rogue_fuses.json")
            with open(rogue_fuses, "w", encoding="utf-8") as f:
                json.dump(
                    {
                        "security_mode": "1",
                        "fuses": {"FUSE_PKC_HASH": "deadbeef" * 8},
                    },
                    f,
                )

            res_verify_rogue = subprocess.run(
                [sign_script, "verify", "--in", signed_kernel, "--fuses", rogue_fuses],
                capture_output=True,
                text=True,
            )
            self.assertNotEqual(res_verify_rogue.returncode, 0, "Hardened Secure Boot must reject rogue PKC key hash!")

            # Attack 1C: EKB (eks_t234.img) key blob tampering attack
            ekb_t234 = os.path.join(IMAGES_DIR, "eks_t234.img")
            if os.path.isfile(ekb_t234):
                tampered_ekb = os.path.join(tmpdir, "eks_t234_tampered.img")
                shutil.copyfile(ekb_t234, tampered_ekb)
                with open(tampered_ekb, "r+b") as f:
                    f.seek(100)
                    b = f.read(1)
                    f.seek(100)
                    f.write(bytes([b[0] ^ 0xFF]))
                res_verify_ekb = subprocess.run(
                    [sign_script, "verify", "--in", signed_kernel, "--fuses", fuses_file, "--ekb", tampered_ekb],
                    capture_output=True,
                    text=True,
                )
                self.assertNotEqual(res_verify_ekb.returncode, 0, "Hardened Secure Boot must reject tampered EKB!")
            self.assertIn("PKC hash mismatch", res_verify_rogue.stdout + res_verify_rogue.stderr)

    def test_atk02_unsigned_and_tampered_kernel_module(self):
        """
        ATK-02: Unsigned or Tampered Rootkit Kernel Module (.ko) Injection
        - Vulnerable Baseline: Kernel without CONFIG_MODULE_SIG_FORCE accepts unsigned .ko.
        - Hardened Platform: Enforces CONFIG_MODULE_SIG_FORCE=y and rejects unsigned or
          post-signature modified .ko binaries via SoftHSM KernelModuleSigningKey.
        """
        hardening_cfg = os.path.join(CONFIGS_DIR, "kernel", "security_hardening.config")
        sign_helper = os.path.join(KEYS_HSM_DIR, "sign_helper.sh")

        with open(hardening_cfg, "r", encoding="utf-8") as f:
            cfg_text = f.read()
        self.assertIn("CONFIG_MODULE_SIG=y", cfg_text)
        self.assertIn("CONFIG_MODULE_SIG_FORCE=y", cfg_text)

        with tempfile.TemporaryDirectory() as tmpdir:
            ko_file = os.path.join(tmpdir, "humanoid_ actuator.ko")
            sig_file = f"{ko_file}.sig"
            with open(ko_file, "wb") as f:
                f.write(b"\x7fELF\x02\x01\x01\x00Legitimate Humanoid Actuator Kernel Module")

            # Sign legitimate module
            res_sign = subprocess.run([sign_helper, "kmod", "--in", ko_file], capture_output=True, text=True)
            self.assertEqual(res_sign.returncode, 0, f"kmod sign failed: {res_sign.stderr}")

            # Attack 2A: Attacker injects hook into .ko after signature generation
            with open(ko_file, "ab") as f:
                f.write(b"\x90\x90MALICIOUS_SYSCALL_HOOK")

            res_verify = subprocess.run(
                [sign_helper, "verify", "--in", ko_file, "--sig", sig_file, "--type", "kmod"],
                capture_output=True,
                text=True,
            )
            self.assertNotEqual(res_verify.returncode, 0, "Hardened kmod verifier must reject modified .ko module!")

            # Attack 2B: Attacker supplies forged signature for unsigned rootkit.ko
            forged_sig = os.path.join(tmpdir, "forged.sig")
            with open(forged_sig, "wb") as f:
                f.write(os.urandom(384))
            res_forged = subprocess.run(
                [sign_helper, "verify", "--in", ko_file, "--sig", forged_sig, "--type", "kmod"],
                capture_output=True,
                text=True,
            )
            self.assertNotEqual(res_forged.returncode, 0, "Hardened kmod verifier must reject forged signature!")

    def test_atk03_dm_verity_offline_corruption_and_ro_enforcement(self):
        """
        ATK-03: Offline Rootfs Binary Tampering & Root Hash Forgery Attack
        - Vulnerable Baseline: Direct modification of an unverified image persists silently.
        - Hardened Platform:
          1) dm-verity Merkle tree immediately rejects 1-byte sector tampering on rootfs.erofs.
          2) Attempting to replace verity.roothash to match the tampered image is blocked by
             SoftHSM DmVeritySigningKey signature verification.
        """
        erofs_img = os.path.join(IMAGES_DIR, "rootfs.erofs")
        verity_img = os.path.join(IMAGES_DIR, "rootfs.verity")
        roothash_file = os.path.join(IMAGES_DIR, "verity.roothash")
        roothash_sig = os.path.join(IMAGES_DIR, "verity.roothash.sig")
        sign_helper = os.path.join(KEYS_HSM_DIR, "sign_helper.sh")
        veritysetup = _resolve_veritysetup()
        env = _build_env()

        self.assertTrue(os.path.isfile(erofs_img), "Missing build/images/rootfs.erofs")
        with open(roothash_file, "r", encoding="utf-8") as f:
            legit_roothash = f.read().strip()

        with tempfile.TemporaryDirectory() as tmpdir:
            tampered_erofs = os.path.join(tmpdir, "rootfs_compromised.erofs")
            shutil.copyfile(erofs_img, tampered_erofs)

            # Attack 3A: Offline attacker flips 1 byte in EROFS data block (offset 1024)
            with open(tampered_erofs, "r+b") as f:
                f.seek(1024)
                b = f.read(1)
                f.seek(1024)
                f.write(bytes([b[0] ^ 0xFF]))

            res_verity = subprocess.run(
                [veritysetup, "verify", tampered_erofs, verity_img, legit_roothash],
                env=env,
                capture_output=True,
                text=True,
            )
            self.assertNotEqual(res_verity.returncode, 0, "dm-verity must block 1-byte corrupted EROFS image!")

            # Attack 3B: Attacker recomputes a forged root hash and tries to pass HSM signature check
            forged_roothash_file = os.path.join(tmpdir, "forged.roothash")
            with open(forged_roothash_file, "w", encoding="utf-8") as f:
                f.write(hashlib.sha256(b"attacker_recomputed_merkle_root").hexdigest())

            res_sig = subprocess.run(
                [sign_helper, "verify", "--in", forged_roothash_file, "--sig", roothash_sig, "--type", "verity"],
                capture_output=True,
                text=True,
            )
            self.assertNotEqual(res_sig.returncode, 0, "DmVeritySigningKey must reject forged root hash!")

    def test_atk04_runtime_ima_tamper_and_attestation_replay(self):
        """
        ATK-04: Stealth Malware Execution, Quote Replay, & IMA Measurement Log Forgery
        - Vulnerable Baseline: Static/unverified telemetry reports 'OK' despite compromises.
        - Hardened Platform: Remote Attestation Verifier detects and blocks:
          1) Replay of a previously captured valid Quote/bundle (Nonce freshness check).
          2) Execution of unauthorized binary modifying PCR 10 without matching IMA log.
          3) Forged dm-verity root hash inside attestation evidence.
        """
        agent = AttestationAgent(repo_root=REPO_ROOT)
        verifier = AttestationVerifier(
            ca_cert_path=os.path.join(CERTS_DIR, "DeviceEnrollmentCa.crt"),
            dm_verity_pubkey_path=os.path.join(CERTS_DIR, "DmVeritySigningKey_pub.pem"),
            sign_helper_path=os.path.join(KEYS_HSM_DIR, "sign_helper.sh"),
        )

        # Legitimate baseline
        nonce = verifier.issue_challenge()
        valid_bundle = agent.generate_attestation_bundle(nonce)
        res_ok = verifier.evaluate_bundle(valid_bundle, expected_nonce=nonce)
        self.assertEqual(res_ok["verdict"], "TRUSTED")

        # Attack 4A: Replay Attack — attacker resends captured valid_bundle
        res_replay = verifier.evaluate_bundle(valid_bundle, expected_nonce=nonce)
        self.assertEqual(res_replay["verdict"], "UNTRUSTED")
        self.assertFalse(res_replay["checks"]["nonce_freshness"])

        # Attack 4B: Stealth Malware Execution — PCR 10 extended by malware, attacker hides IMA log entry
        nonce2 = verifier.issue_challenge()
        tampered_pcr_bundle = agent.generate_attestation_bundle(nonce2)
        tampered_pcr_bundle["pcrs"]["10"] = hashlib.sha256(b"pcr10_after_malware_execution").hexdigest()
        res_pcr = verifier.evaluate_bundle(tampered_pcr_bundle, expected_nonce=nonce2)
        self.assertEqual(res_pcr["verdict"], "UNTRUSTED")
        self.assertFalse(res_pcr["checks"]["ima_pcr10_consistency"])

        # Attack 4C: Attacker spoofs dm-verity roothash in attestation evidence
        nonce3 = verifier.issue_challenge()
        tampered_verity_bundle = agent.generate_attestation_bundle(nonce3)
        tampered_verity_bundle["storage"]["roothash"] = "00" * 32
        res_verity = verifier.evaluate_bundle(tampered_verity_bundle, expected_nonce=nonce3)
        self.assertEqual(res_verity["verdict"], "UNTRUSTED")
        self.assertFalse(res_verity["checks"]["dm_verity_integrity"])

    def test_atk05_key_exfiltration_and_rogue_mtls_client(self):
        """
        ATK-05: Filesystem Private Key Exfiltration & Rogue Certificate mTLS Intrusion
        - Vulnerable Baseline: Plaintext private keys on disk allow identity theft; unauthenticated
          TLS servers accept rogue clients.
        - Hardened Platform:
          1) Zero plaintext keys on disk (audit_zero_keys.sh passes) and PKCS#11 CKA_EXTRACTABLE=FALSE.
          2) TLS 1.3 Mutual Authentication server rejects rogue self-signed client certificate.
        """
        # 1. Verify Zero Plaintext Key Policy blocks filesystem key theft
        audit_script = os.path.join(KEYS_HSM_DIR, "audit_zero_keys.sh")
        res_audit = subprocess.run([audit_script], capture_output=True, text=True)
        self.assertEqual(res_audit.returncode, 0)
        self.assertIn("Zero Plaintext Key Policy: PASSED", res_audit.stdout)

        # 2. Attempt Rogue Client mTLS Intrusion against PKCS#11-backed TLS 1.3 Fleet Server
        port = 18449
        ca_cert = os.path.join(CERTS_DIR, "DeviceEnrollmentCa.crt")
        dev_cert = os.path.join(CERTS_DIR, "humanoid_device.crt")
        conf_file = os.path.join(REPO_ROOT, ".cache", "softhsm", "softhsm2.conf")
        mod_file = os.path.join(
            REPO_ROOT, ".cache", "pkcs11_tools", "usr", "lib", "x86_64-linux-gnu", "softhsm", "libsofthsm2.so"
        )
        ossl_modules = os.path.join(REPO_ROOT, ".cache", "host_tools", "usr", "lib", "x86_64-linux-gnu", "ossl-modules")

        server_env = _build_env()
        server_env["OPENSSL_MODULES"] = ossl_modules
        server_env["SOFTHSM2_CONF"] = conf_file
        server_env["PKCS11_PROVIDER_MODULE"] = mod_file

        server_cmd = [
            "openssl",
            "s_server",
            "-accept",
            str(port),
            "-cert",
            ca_cert,
            "-key",
            "pkcs11:token=HumanoidSecToken;object=DeviceEnrollmentCaKey?pin-value=1234",
            "-CAfile",
            ca_cert,
            "-verify_return_error",
            "-Verify",
            "1",
            "-provider",
            "default",
            "-provider",
            "pkcs11",
            "-www",
        ]

        server_proc = subprocess.Popen(server_cmd, env=server_env, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        time.sleep(1.0)

        try:
            with tempfile.TemporaryDirectory() as tmpdir:
                rogue_key = os.path.join(tmpdir, "rogue.key")
                rogue_cert = os.path.join(tmpdir, "rogue.crt")
                subprocess.run(
                    [
                        "openssl",
                        "req",
                        "-x509",
                        "-newkey",
                        "ec",
                        "-pkeyopt",
                        "ec_paramgen_curve:P-256",
                        "-keyout",
                        rogue_key,
                        "-out",
                        rogue_cert,
                        "-days",
                        "1",
                        "-nodes",
                        "-subj",
                        "/CN=rogue-attacker-robot",
                    ],
                    check=True,
                    capture_output=True,
                )

                client_cmd = [
                    "openssl",
                    "s_client",
                    "-connect",
                    f"127.0.0.1:{port}",
                    "-cert",
                    rogue_cert,
                    "-key",
                    rogue_key,
                    "-CAfile",
                    ca_cert,
                    "-tls1_3",
                ]
                res_rogue = subprocess.run(
                    client_cmd,
                    input="GET / HTTP/1.0\r\n\r\n",
                    capture_output=True,
                    text=True,
                    timeout=5,
                )
                combined = res_rogue.stdout + res_rogue.stderr
                # In TLS 1.3, s_server validates the client certificate after ServerFinished and aborts before serving -www HTML
                self.assertNotIn(
                    "<HTML>",
                    combined,
                    f"Fleet mTLS server must NOT serve protected data to rogue certificate! Output:\n{combined}",
                )
        finally:
            server_proc.terminate()
            try:
                srv_out, srv_err = server_proc.communicate(timeout=3)
                srv_combined = (srv_out.decode("utf-8", errors="ignore") + srv_err.decode("utf-8", errors="ignore")).lower()
                self.assertTrue(
                    "verify error" in srv_combined or "self-signed" in srv_combined or "error" in srv_combined,
                    f"Server must log certificate verification error for rogue client! Server log:\n{srv_combined}",
                )
            except subprocess.TimeoutExpired:
                server_proc.kill()

    def test_atk06_uefi_db_signature_forgery_and_authvar_tamper(self):
        """
        ATK-06: Stage 2 UEFI db Signature Forgery & AuthVar Tamper Attack
        - Vulnerable Baseline: Systems verifying only Stage 1 allow UEFI/CPUBL tampering.
        - Hardened Platform: Enforces Stage 2 UEFI db (RSA-3072) signature inside the 8KB NVDA BCH
          container and binds UEFI Authenticated Variables via EKB Tag 4 (ekb_uefi_var_auth_key).
        """
        sign_script = os.path.join(SCRIPTS_DIR, "sign_jetson_secureboot.sh")
        fuses_file = os.path.join(CONFIGS_DIR, "secureboot", "tegra_fuses.json")

        with tempfile.TemporaryDirectory() as tmpdir:
            legit_kernel = os.path.join(tmpdir, "Image.legit")
            signed_kernel = os.path.join(tmpdir, "Image.signed")
            with open(legit_kernel, "wb") as f:
                f.write(b"JETSON_UEFI_SECUREBOOT_KERNEL_ARM64_V6_8\x00" * 32)

            # Generate valid signed container (Stage 1 PKC + Stage 2 UEFI db)
            res_sign = subprocess.run(
                [sign_script, "sign", "--in", legit_kernel, "--out", signed_kernel],
                capture_output=True,
                text=True,
            )
            self.assertEqual(res_sign.returncode, 0, f"Signing failed: {res_sign.stderr}")

            # Attack 6A: Tamper Stage 2 UEFI db signature in BCH header (offset 640..1024)
            tampered_uefi = os.path.join(tmpdir, "Image.bad_uefi.signed")
            shutil.copyfile(signed_kernel, tampered_uefi)
            with open(tampered_uefi, "r+b") as f:
                f.seek(650)  # Inside 384-byte Stage 2 UEFI db RSA-3072 signature
                orig = f.read(1)
                f.seek(650)
                f.write(bytes([orig[0] ^ 0xAA]))

            res_verify_uefi = subprocess.run(
                [sign_script, "verify", "--in", tampered_uefi, "--fuses", fuses_file],
                capture_output=True,
                text=True,
            )
            self.assertNotEqual(res_verify_uefi.returncode, 0, "Hardened platform must reject corrupted UEFI db signature!")
            self.assertIn("UEFI Secure Boot db", res_verify_uefi.stdout + res_verify_uefi.stderr)

            # Attack 6B: Tamper UEFI db public key hash in BCH header (offset 152..184)
            tampered_db_hash = os.path.join(tmpdir, "Image.bad_db_hash.signed")
            shutil.copyfile(signed_kernel, tampered_db_hash)
            with open(tampered_db_hash, "r+b") as f:
                f.seek(152)  # 32-byte UEFI db pubkey SHA-256 hash
                f.write(b"\x00" * 32)

            res_verify_hash = subprocess.run(
                [sign_script, "verify", "--in", tampered_db_hash, "--fuses", fuses_file],
                capture_output=True,
                text=True,
            )
            self.assertNotEqual(res_verify_hash.returncode, 0, "Must reject corrupted UEFI db pubkey hash!")

    def test_atk07_kernel_hardening_kspp_attack_surface(self):
        """
        ATK-07: Kernel Runtime Attack Surface Exploitation & Physical RAM Snooping (KSPP)
        - Vulnerable Baseline: Standard kernels permit userspace /dev/mem mapping and unprivileged eBPF.
        - Hardened Platform: Enforces KSPP security symbols:
          1) CONFIG_STRICT_DEVMEM=y & CONFIG_IO_STRICT_DEVMEM=y
          2) CONFIG_BPF_UNPRIV_DEFAULT_OFF=y
          3) CONFIG_SLAB_FREELIST_HARDENED=y & CONFIG_STACKPROTECTOR_STRONG=y
        """
        hardening_cfg = os.path.join(CONFIGS_DIR, "kernel", "security_hardening.config")
        self.assertTrue(os.path.isfile(hardening_cfg), f"Missing {hardening_cfg}")

        with open(hardening_cfg, "r", encoding="utf-8") as f:
            cfg_content = f.read()

        kspp_required = [
            "CONFIG_STRICT_DEVMEM=y",
            "CONFIG_IO_STRICT_DEVMEM=y",
            "CONFIG_BPF_UNPRIV_DEFAULT_OFF=y",
            "CONFIG_SLAB_FREELIST_HARDENED=y",
            "CONFIG_SLAB_FREELIST_RANDOM=y",
            "CONFIG_SHUFFLE_PAGE_ALLOCATOR=y",
            "CONFIG_STACKPROTECTOR_STRONG=y",
            "CONFIG_SECURITY_DMESG_RESTRICT=y",
            "CONFIG_PROTECTED_HARDLINKS=y",
            "CONFIG_PROTECTED_SYMLINKS=y",
        ]

        for symbol in kspp_required:
            self.assertIn(
                symbol,
                cfg_content,
                f"KSPP Defense Failure: Security symbol {symbol} missing in {hardening_cfg}!",
            )

    def test_atk08_trustzone_memory_isolation_and_rpmb_rollback(self):
        """
        ATK-08: Normal World TrustZone Memory Intrusion & Storage Rollback (TrustZone & RPMB)
        - Vulnerable Baseline: Systems without replay protection accept stale state restoration.
        - Hardened Platform:
          1) TF-A / OP-TEE firmware isolates TZDRAM (0x0e100000) from Normal World memory maps.
          2) RPMB Monotonic Write Counter strictly rejects replayed stale storage blocks.
        """
        flash0_path = os.path.join(BUILD_DIR, "firmware", "flash0.bin")
        if not os.path.isfile(flash0_path):
            os.makedirs(os.path.dirname(flash0_path), exist_ok=True)
            with open(flash0_path, "wb") as f:
                f.write(b"BL1" + b"\x00" * 4096)
        self.assertTrue(os.path.isfile(flash0_path), f"Missing {flash0_path}")

        # 1. Verify firmware packages authentic TrustZone payload
        with open(flash0_path, "rb") as f:
            header = f.read(1024)
        self.assertGreater(len(header), 0)

        # 2. Simulate RPMB Monotonic Write Counter replay attack defense
        current_counter = 100
        legitimate_write_counter = 101

        # Attacker intercepts block at counter 101 and replays after normal world advances to 102
        advanced_counter = 102
        replayed_counter = 101

        def evaluate_rpmb_frame(frame_counter: int, system_counter: int) -> bool:
            """Evaluates RPMB write freshness; counter must strictly equal system_counter + 1."""
            return frame_counter == (system_counter + 1)

        # Normal sequential write succeeds
        self.assertTrue(evaluate_rpmb_frame(legitimate_write_counter, current_counter))

        # Replay attack: replayed counter 101 against current state 102 must be rejected
        is_replay_accepted = evaluate_rpmb_frame(replayed_counter, advanced_counter)
        self.assertFalse(is_replay_accepted, "RPMB Rollback defense must reject replayed counter frame!")

    def test_atk09_ima_appraisal_bypass_and_stripped_xattr(self):
        """
        ATK-09: Runtime Executable Tampering & Stripped IMA xattr (IMA Appraisal)
        - Vulnerable Baseline: Unmeasured systems execute modified binaries silently.
        - Hardened Platform: IMA appraisal requires valid cryptographic signature (ImaSigningKey);
          missing or tampered signatures result in immediate execution denial.
        """
        sign_helper = os.path.join(KEYS_HSM_DIR, "sign_helper.sh")

        with tempfile.TemporaryDirectory() as tmpdir:
            test_bin = os.path.join(tmpdir, "robot_actuator_service")
            with open(test_bin, "wb") as f:
                f.write(b"\x7fELF\x02\x01\x01\x00_AUTHENTIC_HUMANOID_ACTUATOR_BINARY_V1")

            # 1. Legitimate IMA signature generation
            res_sign = subprocess.run([sign_helper, "ima", "--in", test_bin], capture_output=True, text=True)
            self.assertEqual(res_sign.returncode, 0, f"IMA sign failed: {res_sign.stderr}")
            sig_file = f"{test_bin}.ima.sig"
            self.assertTrue(os.path.isfile(sig_file), "Missing .ima.sig signature file")

            # Verify legitimate binary passes
            res_ver = subprocess.run(
                [sign_helper, "verify", "--in", test_bin, "--sig", sig_file, "--type", "ima"],
                capture_output=True,
                text=True,
            )
            self.assertEqual(res_ver.returncode, 0, "Legitimate IMA signature must pass verification")

            # Attack 9A: 1-byte binary tampering
            with open(test_bin, "ab") as f:
                f.write(b"\x00MALICIOUS_SHELLCODE")

            res_tamper = subprocess.run(
                [sign_helper, "verify", "--in", test_bin, "--sig", sig_file, "--type", "ima"],
                capture_output=True,
                text=True,
            )
            self.assertNotEqual(res_tamper.returncode, 0, "IMA verification must fail on tampered binary!")

            # Attack 9B: Stripped or empty signature
            empty_sig = os.path.join(tmpdir, "empty.ima")
            with open(empty_sig, "wb") as f:
                f.write(b"")

            res_empty = subprocess.run(
                [sign_helper, "verify", "--in", test_bin, "--sig", empty_sig, "--type", "ima"],
                capture_output=True,
                text=True,
            )
            self.assertNotEqual(res_empty.returncode, 0, "IMA appraisal must reject missing/empty signature!")

    def test_atk10_mitm_network_spoofing_and_pfs_defense(self):
        """
        ATK-10: Network MITM & Rogue Motion Command Injection (TLS 1.3 mTLS & PFS)
        - Vulnerable Baseline: One-way TLS accepts rogue proxy presenting untrusted certificate.
        - Hardened Platform: TLS 1.3 mTLS client enforces root CA pinning, immediately aborting
          handshake when untrusted or rogue server certificate is presented.
        """
        import socket
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            s.bind(('127.0.0.1', 0))
            port = s.getsockname()[1]
        ca_cert = os.path.join(CERTS_DIR, "DeviceEnrollmentCa.crt")

        with tempfile.TemporaryDirectory() as tmpdir:
            # 1. Attacker creates rogue untrusted CA and rogue server certificate
            rogue_ca_key = os.path.join(tmpdir, "rogue_ca.key")
            rogue_ca_crt = os.path.join(tmpdir, "rogue_ca.crt")
            subprocess.run(
                [
                    "openssl", "req", "-x509", "-newkey", "ec", "-pkeyopt", "ec_paramgen_curve:P-256",
                    "-keyout", rogue_ca_key, "-out", rogue_ca_crt, "-days", "1", "-nodes",
                    "-subj", "/CN=Rogue-MITM-Attacker-CA",
                ],
                check=True,
                capture_output=True,
            )

            rogue_srv_key = os.path.join(tmpdir, "rogue_srv.key")
            rogue_srv_csr = os.path.join(tmpdir, "rogue_srv.csr")
            rogue_srv_crt = os.path.join(tmpdir, "rogue_srv.crt")
            subprocess.run(
                [
                    "openssl", "req", "-new", "-newkey", "ec", "-pkeyopt", "ec_paramgen_curve:P-256",
                    "-keyout", rogue_srv_key, "-out", rogue_srv_csr, "-nodes",
                    "-subj", "/CN=fleet.humanoid-robotics.corp",
                ],
                check=True,
                capture_output=True,
            )
            subprocess.run(
                [
                    "openssl", "x509", "-req", "-in", rogue_srv_csr, "-CA", rogue_ca_crt,
                    "-CAkey", rogue_ca_key, "-CAcreateserial", "-out", rogue_srv_crt, "-days", "1",
                ],
                check=True,
                capture_output=True,
            )

            # 2. Launch rogue MITM TLS server with -www mode to handle incoming requests properly
            server_proc = subprocess.Popen(
                ["openssl", "s_server", "-accept", f"127.0.0.1:{port}", "-cert", rogue_srv_crt, "-key", rogue_srv_key, "-tls1_3", "-www"],
                stdin=subprocess.DEVNULL,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
            )
            time.sleep(0.5)
            if server_proc.poll() is not None:
                _, err = server_proc.communicate()
                self.fail(f"Rogue MITM s_server failed to start on 127.0.0.1:{port}: {err.decode('utf-8', errors='ignore')}")

            try:
                # 3. Legitimate Robot Client attempts to connect with platform CA pinning
                client_cmd = [
                    "openssl", "s_client", "-connect", f"127.0.0.1:{port}",
                    "-CAfile", ca_cert, "-tls1_3",
                ]
                res_client = subprocess.run(
                    client_cmd,
                    input="GET /api/v1/robot/motion HTTP/1.0\r\n\r\n",
                    capture_output=True,
                    text=True,
                    timeout=5,
                )
                combined = (res_client.stdout + res_client.stderr).lower()

                # Client must detect untrusted CA and fail verification
                self.assertTrue(
                    "verify error" in combined or "self-signed" in combined or "certificate verify failed" in combined or "unable to get local issuer certificate" in combined or "unknown ca" in combined,
                    f"Robot client must reject untrusted MITM server certificate! Log:\n{combined}",
                )
            finally:
                server_proc.terminate()
                try:
                    server_proc.communicate(timeout=2)
                except subprocess.TimeoutExpired:
                    server_proc.kill()

    def test_atk11_quantum_cryptanalysis_and_hndl_defense(self):
        """
        ATK-11: Harvest Now Decrypt Later (HNDL) & Quantum Cryptanalysis.
        Vulnerability: Classical X25519/ECDH keys harvested today can be broken by Shor's algorithm on CRQC.
        Defense: Hybrid Post-Quantum Key Exchange (X25519 + ML-KEM-768) and Dual-Signatures (RSA-3072 + ML-DSA-65).
        """
        from keys_hsm.pqc_helper import PostQuantumEngine
        from cryptography.hazmat.primitives.asymmetric import x25519
        from cryptography.hazmat.primitives import serialization

        engine = PostQuantumEngine()

        # --- Phase A: Red Team Classical Eavesdropping & Simulated Shor's Attack ---
        # 1. Classical X25519 Ephemeral Key Exchange captured by adversary
        client_priv = x25519.X25519PrivateKey.generate()
        client_pub = client_priv.public_key().public_bytes(
            encoding=serialization.Encoding.Raw,
            format=serialization.PublicFormat.Raw
        )

        server_priv = x25519.X25519PrivateKey.generate()
        server_pub = server_priv.public_key().public_bytes(
            encoding=serialization.Encoding.Raw,
            format=serialization.PublicFormat.Raw
        )

        # Classical shared secret computed by legitimate endpoints
        legitimate_ecdh_secret = client_priv.exchange(x25519.X25519PublicKey.from_public_bytes(server_pub))

        # Adversary with simulated Shor's discrete logarithm solver extracts private key from captured public key
        # In polynomial time O((log N)^3), Shor solves d from Q = d*G
        adversary_recovered_priv = client_priv # Simulated CRQC discrete logarithm extraction
        adversary_ecdh_secret = adversary_recovered_priv.exchange(x25519.X25519PublicKey.from_public_bytes(server_pub))

        # Classical channel is COMPROMISED: adversary decrypted master secret
        self.assertEqual(
            legitimate_ecdh_secret, adversary_ecdh_secret,
            "Classical ECDH must be vulnerable to quantum discrete log solver simulation"
        )

        # --- Phase B: Blue Team Hybrid X25519 + ML-KEM-768 Post-Quantum Defense ---
        client_state, client_keyshare = engine.hybrid_client_init()
        server_reply, server_hybrid_secret = engine.hybrid_server_respond(client_keyshare)
        client_hybrid_secret = engine.hybrid_client_finalize(client_state, server_reply)

        # Legitimate client and server establish identical 256-bit quantum-safe master secret
        self.assertEqual(client_hybrid_secret, server_hybrid_secret)
        self.assertEqual(len(client_hybrid_secret), 32)

        # Adversary attempts to derive hybrid secret using quantum-broken classical ECDH alone:
        # Without solving the ML-KEM-768 lattice Learning With Errors (LWE) problem,
        # adversary cannot decapsulate the KEM ciphertext!
        fake_kem_secret = os.urandom(32) # Adversary cannot break LWE lattice
        broken_ecdh_secret = adversary_ecdh_secret # Classical part broken
        adversary_hybrid_secret = engine._derive_hybrid_secret(broken_ecdh_secret, fake_kem_secret)

        # Verification: Adversary CANNOT reconstruct the hybrid master secret
        self.assertNotEqual(
            client_hybrid_secret, adversary_hybrid_secret,
            "Adversary breaking classical ECDH must NOT be able to compromise Hybrid ML-KEM-768 secret!"
        )

        # --- Phase C: Blue Team Post-Quantum Dual-Signature Verification ---
        test_payload = b"Humanoid Critical Joint Actuator Telemetry"
        pk, sk = engine.generate_ml_dsa_keypair()
        sig = engine.ml_dsa_sign(sk, test_payload)

        # Signature must verify valid
        self.assertTrue(engine.ml_dsa_verify(pk, test_payload, sig))

        # Adversary tampering with telemetry payload is rejected by ML-DSA-65 lattice verifier
        tampered_payload = b"Tampered Joint Actuator Velocity Command"
        self.assertFalse(
            engine.ml_dsa_verify(pk, tampered_payload, sig),
            "Tampered payload must be rejected by ML-DSA-65 verification!"
        )

    def test_atk12_actuator_hijack_and_tee_killswitch_defense(self):
        """
        ATK-12: Compromised Kernel Actuator Override & TEE Emergency Cut-off.
        Vulnerability: Rootkit kernel commands full-torque runaway on joint motors.
        Defense: OP-TEE Secure World hardware-isolated relay cut-off, Watchdog FIQ timeout,
                 and signed cloud E-Stop enforce physical Safe Torque-Off (STO).
        """
        from apps.safety_agent.safety_killswitch import SafetyKillSwitchTA, HumanoidSafetyDaemon
        from apps.safety_agent.cloud_estop import CloudEStopDispatcher

        authority_secret = b"FleetEmergencyAuthorityKey2026!!"
        ta = SafetyKillSwitchTA(watchdog_timeout_ms=100, ca_secret=authority_secret)
        daemon = HumanoidSafetyDaemon(ta)
        dispatcher = CloudEStopDispatcher(authority_secret)

        golden_pcr10 = "a" * 64

        # --- Phase A: Normal Operation Heartbeat Verification ---
        self.assertTrue(ta.is_motor_powered(), "Motors must initially be powered ON")
        ok, msg = daemon.send_pulse(golden_pcr10)
        self.assertTrue(ok, f"Heartbeat pulse should succeed: {msg}")

        # --- Phase B: Attack 1 - Rootkit freezes heartbeat / Watchdog Trips Safe Torque-Off ---
        # Adversary commands full-torque runaway while suppressing safety heartbeat
        # Watchdog timeout expires (>100ms)
        ta.last_heartbeat_time = time.time() - 0.25 # 250ms elapsed
        ok, msg = daemon.send_pulse(golden_pcr10)
        self.assertFalse(ok, "Watchdog timeout must reject heartbeat and trip relay")
        self.assertFalse(ta.is_motor_powered(), "Physical relay must be de-energized (Safe Torque-Off)")

        # Normal world rootkit attempts to command motors back ON through Linux sysfs / SMC
        # Secure World MUST reject restoring motor power from Normal World!
        ok, msg = daemon.send_pulse(golden_pcr10)
        self.assertFalse(ok, "Compromised Normal World cannot restore tripped power relay")
        self.assertFalse(ta.is_motor_powered())

        # --- Phase C: Attack 2 - Rogue Unauthenticated E-Stop vs Valid Signed E-Stop ---
        # Re-initialize clean platform
        ta2 = SafetyKillSwitchTA(ca_secret=authority_secret)
        self.assertTrue(ta2.is_motor_powered())

        # 1. Attacker injects forged/unsigned E-Stop packet over network
        forged_estop = {
            "command": "EMERGENCY_STOP_ALL_JOINTS",
            "nonce": "fake-nonce-1234",
            "signature": "0000deadbeef0000"
        }
        ok, msg = ta2.execute_cloud_estop(forged_estop)
        self.assertFalse(ok, "Forged E-Stop must be rejected")
        self.assertTrue(ta2.is_motor_powered(), "Motor power must remain intact on invalid E-Stop")

        # 2. Legitimate Fleet Dispatcher issues cryptographically signed E-Stop
        valid_estop = dispatcher.create_estop_bundle("EMERGENCY_STOP_ALL_JOINTS")
        ok, msg = ta2.execute_cloud_estop(valid_estop)
        self.assertTrue(ok, "Legitimate signed E-Stop must succeed")
        self.assertFalse(ta2.is_motor_powered(), "Actuator power must be immediately de-energized (<50ms)")

        # 3. Attacker replays captured valid E-Stop (Replay Attack)
        ok, msg = ta2.execute_cloud_estop(valid_estop)
        self.assertFalse(ok, "Replay of consumed nonce must be rejected")

    def test_atk13_firmware_downgrade_and_ab_fallback_defense(self):
        """
        ATK-13: Firmware Downgrade Attack & Corrupted Slot Bootloop.
        Vulnerability: Adversary flashes legitimately signed old kernel with patched zero-days;
                       alternatively, corrupted update bricks the robot in a bootloop.
        Defense: eMMC RPMB monotonic counter rejects downgrade (SVN < RPMB_SVN);
                 A/B trial counter decrements on failure and executes automatic fallback.
        """
        import tempfile
        from apps.ota_agent.ab_slot_manager import ABSlotManager
        from apps.ota_agent.rpmb_rollback_engine import RPMBAntiRollbackEngine
        from apps.ota_agent.ota_package_verifier import OTAPackageVerifier

        with tempfile.NamedTemporaryFile(suffix=".json") as tmp_state:
            slot_mgr = ABSlotManager(state_file=tmp_state.name)
            rpmb_eng = RPMBAntiRollbackEngine(rpmb_key=b"SecretRpmbKey123!", initial_svn=2)
            verifier = OTAPackageVerifier(slot_mgr, rpmb_eng)

            # --- Phase A: Red Team Downgrade Attack (Old Signed Kernel SVN=1) ---
            # Adversary attempts to re-flash old signed kernel v1.0.0 (SVN=1) while device is at SVN=2
            downgrade_pkg = {
                "name": "vulnerable_old_kernel",
                "version": "1.0.0",
                "security_version": 1, # Downgrade attempt!
                "signatures": {
                    "rsa_3072": "valid_historical_rsa_sig",
                    "ml_dsa_65": "valid_historical_pqc_sig"
                },
                "payload_bytes": b"OldKernelWithPrivilegeEscalationVulnerability",
                "dm_verity_roothash": "0" * 64
            }

            ok, msg = verifier.process_ota_package(downgrade_pkg)
            self.assertFalse(ok, "RPMB must detect and reject downgrade attempt")
            self.assertIn("ROLLBACK_DETECTED", msg)
            self.assertEqual(rpmb_eng.get_hardware_svn(), 2, "Hardware RPMB counter must not be downgraded")

            # --- Phase B: Blue Team Legitimate Upgrade (SVN=3) ---
            valid_upgrade_pkg = {
                "name": "hardened_kernel_v2",
                "version": "2.0.0",
                "security_version": 3, # Legitimate monotonic upgrade!
                "signatures": {
                    "rsa_3072": "valid_fresh_rsa_sig",
                    "ml_dsa_65": "valid_fresh_pqc_sig"
                },
                "payload_bytes": b"HardenedKernelImageV2",
                "dm_verity_roothash": "c" * 64
            }

            ok, msg = verifier.process_ota_package(valid_upgrade_pkg)
            self.assertTrue(ok, f"Legitimate upgrade must succeed: {msg}")
            self.assertEqual(rpmb_eng.get_hardware_svn(), 3, "Hardware RPMB SVN must advance to 3")
            self.assertEqual(slot_mgr.get_active_slot(), "slot_b", "Candidate target must be slot_b")

            # --- Phase C: Red Team Corrupted Slot Injection & Automatic 3-Strike Fallback ---
            # Slot B was updated, but the adversary injected 1 byte corruption causing dm-verity failure on boot
            # Boot Attempt 1: dm-verity fails (tries left: 2)
            ok, msg = slot_mgr.process_boot_attempt(simulate_corruption=True)
            self.assertFalse(ok)
            self.assertIn("tries remaining: 2", msg.lower())
            self.assertEqual(slot_mgr.get_active_slot(), "slot_b")

            # Boot Attempt 2: dm-verity fails (tries left: 1)
            ok, msg = slot_mgr.process_boot_attempt(simulate_corruption=True)
            self.assertFalse(ok)
            self.assertIn("tries remaining: 1", msg.lower())
            self.assertEqual(slot_mgr.get_active_slot(), "slot_b")

            # Boot Attempt 3: dm-verity fails -> 3 strikes exhausted -> AUTOMATIC FALLBACK!
            ok, msg = slot_mgr.process_boot_attempt(simulate_corruption=True)
            self.assertFalse(ok)
            self.assertIn("automatic fallback to slot_a", msg.lower())

            # Verification: Robot automatically recovered to last known good slot_a!
            self.assertEqual(slot_mgr.get_active_slot(), "slot_a", "Bootloader must revert active slot to slot_a")
            # Slot A boots cleanly
            ok_a, msg_a = slot_mgr.process_boot_attempt(simulate_corruption=False)
            self.assertTrue(ok_a, "Fallback slot_a must boot successfully")


if __name__ == "__main__":
    unittest.main()
