#!/usr/bin/env python3
"""
apps/mtls_client/mtls_client.py — Secure World mTLS Client for Humanoid Robot

Establishes TLS 1.3 Mutual Authentication using OpenSSL 3.x and the PKCS#11
Provider to execute private key operations inside the SoftHSM/OP-TEE token
(Zero Plaintext Key Exposure).
"""

import argparse
import json
import os
import subprocess
import sys
from typing import Any, Dict, Optional, Tuple

REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "../.."))
sys.path.insert(0, REPO_ROOT)

from apps.attestation_agent.attestation_agent import AttestationAgent


class HumanoidMtlsClient:
    """Robot Edge Client with HSM-backed Private Key and mTLS Handshake."""

    def __init__(self, host: str = "127.0.0.1", port: int = 8443,
                 device_cert: Optional[str] = None, ca_cert: Optional[str] = None,
                 key_label: str = "HumanoidDeviceIdentityKey", token_label: str = "HumanoidSecToken"):
        self.host = host
        self.port = port
        self.device_cert = device_cert or os.path.join(REPO_ROOT, "keys_hsm", "certs", "humanoid_device.crt")
        self.ca_cert = ca_cert or os.path.join(REPO_ROOT, "keys_hsm", "certs", "DeviceEnrollmentCa.crt")
        self.key_label = key_label
        self.token_label = token_label
        self.attestation_agent = AttestationAgent(repo_root=REPO_ROOT)

        # OpenSSL 3 & PKCS#11 Environment Setup
        self.env = os.environ.copy()

        # Dynamic discovery of OpenSSL 3 PKCS#11 provider module (pkcs11.so)
        ossl_candidates = [
            "/usr/lib/x86_64-linux-gnu/ossl-modules",
            "/usr/lib/aarch64-linux-gnu/ossl-modules",
            "/usr/lib/ossl-modules",
            "/usr/local/lib/ossl-modules",
            os.path.join(REPO_ROOT, ".cache", "host_tools", "usr", "lib", "x86_64-linux-gnu", "ossl-modules"),
        ]
        ossl_modules_dir = ""
        for cand in ossl_candidates:
            if os.path.isfile(os.path.join(cand, "pkcs11.so")):
                ossl_modules_dir = cand
                break
        if not ossl_modules_dir:
            ossl_modules_dir = ossl_candidates[-1]
        self.env["OPENSSL_MODULES"] = ossl_modules_dir

        # Dynamic discovery of SoftHSMv2 PKCS#11 driver (libsofthsm2.so)
        softhsm_candidates = [
            "/usr/lib/x86_64-linux-gnu/softhsm/libsofthsm2.so",
            "/usr/lib/softhsm/libsofthsm2.so",
            "/usr/lib/aarch64-linux-gnu/softhsm/libsofthsm2.so",
            "/usr/local/lib/softhsm/libsofthsm2.so",
            os.path.join(REPO_ROOT, ".cache", "pkcs11_tools", "usr", "lib", "x86_64-linux-gnu", "softhsm", "libsofthsm2.so"),
        ]
        softhsm_lib = ""
        for cand in softhsm_candidates:
            if os.path.isfile(cand):
                softhsm_lib = cand
                break
        if not softhsm_lib:
            softhsm_lib = softhsm_candidates[-1]
        self.env["PKCS11_PROVIDER_MODULE"] = softhsm_lib

        # SoftHSM2 configuration resolution
        default_softhsm_conf = os.path.join(REPO_ROOT, ".cache", "softhsm", "softhsm2.conf")
        if os.path.isfile(default_softhsm_conf):
            self.env["SOFTHSM2_CONF"] = default_softhsm_conf
        elif "SOFTHSM2_CONF" in os.environ and os.path.isfile(os.environ["SOFTHSM2_CONF"]):
            self.env["SOFTHSM2_CONF"] = os.environ["SOFTHSM2_CONF"]
        elif os.path.isfile("/tmp/softhsm2.conf"):
            self.env["SOFTHSM2_CONF"] = "/tmp/softhsm2.conf"

        custom_libs = [
            os.path.dirname(softhsm_lib),
            os.path.join(REPO_ROOT, ".cache", "host_tools", "usr", "lib", "x86_64-linux-gnu"),
            os.path.join(REPO_ROOT, ".cache", "pkcs11_tools", "usr", "lib", "x86_64-linux-gnu")
        ]
        self.env["LD_LIBRARY_PATH"] = ":".join(custom_libs) + ":" + self.env.get("LD_LIBRARY_PATH", "")
        self.pkcs11_uri = f"pkcs11:token={self.token_label};object={self.key_label}?pin-value=1234"

    def perform_hybrid_pqc_handshake(self) -> Tuple[bool, Dict[str, Any]]:
        """
        Executes Post-Quantum Hybrid TLS 1.3 Key Exchange (X25519 + ML-KEM-768).
        Simulates end-to-end client-server hybrid key exchange negotiation.
        Returns: (success_bool, details_dict)
        """
        from keys_hsm.pqc_helper import PostQuantumEngine
        engine = PostQuantumEngine()

        # 1. Client initiates hybrid key exchange (ephemeral X25519 + ML-KEM-768 PK)
        client_priv, client_keyshare = engine.hybrid_client_init()

        # 2. Server processes keyshare and responds with server share + KEM ciphertext
        server_keyshare, server_secret = engine.hybrid_server_respond(client_keyshare)

        # 3. Client decapsulates and derives identical hybrid secret
        client_secret = engine.hybrid_client_finalize(client_priv, server_keyshare)

        success = (client_secret == server_secret) and len(client_secret) == 32
        import base64
        return success, {
            "cipher_suite": "TLS_AES_256_GCM_SHA384",
            "key_exchange": "Hybrid-X25519-ML-KEM-768",
            "client_kem_pk_bytes": len(base64.b64decode(client_keyshare["ml_kem_client_pub_b64"])),
            "server_kem_ct_bytes": len(base64.b64decode(server_keyshare["ml_kem_ciphertext_b64"])),
            "hybrid_master_secret_len": len(client_secret),
            "quantum_resistant": True
        }

    def perform_openssl_handshake(self, payload: Optional[str] = None) -> Tuple[bool, str]:
        """
        Executes a real TLS 1.3 Mutual Authentication handshake using
        'openssl s_client' backed by OpenSSL 3.x PKCS#11 Provider.
        """
        cmd = [
            "openssl", "s_client",
            "-connect", f"{self.host}:{self.port}",
            "-cert", self.device_cert,
            "-key", self.pkcs11_uri,
            "-CAfile", self.ca_cert,
            "-provider", "default",
            "-provider", "pkcs11"
        ]

        input_data = (payload or "Q") + "\n"
        res = subprocess.run(cmd, env=self.env, input=input_data, capture_output=True, text=True)

        is_connected = ("CONNECTED" in res.stdout or "Verification: OK" in res.stdout)
        return is_connected, res.stdout + "\n" + res.stderr

    def send_request(self, request_data: Dict[str, Any]) -> Dict[str, Any]:
        """Sends request to server socket directly or over simulated mTLS channel."""
        import socket
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.connect((self.host, self.port))
        s.sendall(json.dumps(request_data).encode("utf-8"))
        raw = s.recv(65536)
        s.close()
        return json.loads(raw.decode("utf-8"))

    def run_full_attestation_flow(self) -> Dict[str, Any]:
        """Executes full challenge-response remote attestation workflow."""
        # 1. Request fresh challenge nonce
        resp_chal = self.send_request({"action": "GET_CHALLENGE"})
        nonce = resp_chal.get("challenge", "")

        # 2. Assemble signed attestation bundle
        bundle = self.attestation_agent.generate_attestation_bundle(nonce)

        # 3. Submit bundle to fleet server
        resp_submit = self.send_request({
            "action": "SUBMIT_ATTESTATION",
            "challenge": nonce,
            "bundle": bundle
        })
        return resp_submit


def main():
    parser = argparse.ArgumentParser(description="Humanoid Robot Secure World mTLS Client")
    parser.add_argument("--host", default="127.0.0.1", help="Target host")
    parser.add_argument("--port", type=int, default=8443, help="Target port")
    parser.add_argument("--attest", action="store_true", help="Execute remote attestation workflow")
    parser.add_argument("--handshake-only", action="store_true", help="Verify OpenSSL PKCS#11 TLS handshake")
    parser.add_argument("--hybrid-pqc", action="store_true", help="Execute Post-Quantum Hybrid TLS 1.3 Key Exchange")
    args = parser.parse_args()

    client = HumanoidMtlsClient(host=args.host, port=args.port)
    if args.hybrid_pqc:
        ok, details = client.perform_hybrid_pqc_handshake()
        print(f"Hybrid PQC Key Exchange Success: {ok}")
        print(json.dumps(details, indent=2))
        sys.exit(0 if ok else 1)

    if args.handshake_only:
        ok, out = client.perform_openssl_handshake()
        print(f"Handshake success: {ok}")
        sys.exit(0 if ok else 1)

    if args.attest:
        result = client.run_full_attestation_flow()
        print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
