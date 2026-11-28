"""
apps/redteam_lab/memory_crypto_scenarios.py — Deep Memory Safety & Cryptographic Misuse Lab

Simulates 6 critical low-level vulnerabilities across robotics C/C++ runtimes and cryptographic stacks:
1. MEM-01: Heap Use-After-Free (Dangling Pointer vtable/payload hijacking)
2. MEM-02: Stack Buffer Overflow (Canary guard corruption vs stack-protector trap)
3. MEM-03: Double Free (Heap chunk metadata corruption vs safe nulling)
4. CRYP-01: AES-ECB Structural Leak (Block-preserving visual/LiDAR contour exposure)
5. CRYP-02: AES-GCM Nonce Reuse Catastrophe (Keystream Delta XOR & GHASH authentication loss)
6. CRYP-03: Timing Attack on MAC Comparison (Variable-time memcmp vs constant-time digest)
"""

import os
import sys
import hmac
import hashlib
import time
import struct
import logging
from typing import Dict, Any, Tuple, List
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger("MemoryCryptoLab")

class MemoryCryptoLab:
    """Simulation engine for low-level memory corruption and cryptographic misuses."""

    # =========================================================================
    # 1. MEM-01: Heap Use-After-Free (UAF)
    # =========================================================================
    @staticmethod
    def simulate_mem01_heap_uaf(payload: bytes, init_on_free: bool) -> Tuple[bool, str, Dict[str, Any]]:
        """
        MEM-01: Heap Use-After-Free simulation.
        - Dangling pointer accesses memory chunk after free().
        - If init_on_free=False (vulnerable): Previous pointer reads malicious data sprayed into the chunk.
        - If init_on_free=True (hardened): Allocator wipes memory to 0x00 on free, neutralizing stale data.
        """
        # Emulate heap memory buffer
        heap_chunk = bytearray(b"JOINT_CMD:ARM_STABLE;TRAJ=DEFAULT")
        # Attacker frees chunk
        freed = True

        if not init_on_free:
            # Vulnerable: Pointer still points to chunk, attacker sprays new data
            heap_chunk[:len(payload)] = payload
            stale_read = bytes(heap_chunk)
            is_exploited = (payload in stale_read)
            return is_exploited, f"EXPLOITED: Heap UAF hijacked control! Stale pointer read forged payload: {stale_read[:32]}", {
                "init_on_free": False,
                "dangling_content": stale_read.hex()
            }
        else:
            # Hardened: KSPP init_on_free=1 zeroes out chunk immediately
            heap_chunk[:] = b"\x00" * len(heap_chunk)
            stale_read = bytes(heap_chunk)
            is_exploited = False
            return False, "BLOCKED: KSPP init_on_free=1 zeroed heap chunk on deallocation! Stale pointer reads NULL.", {
                "init_on_free": True,
                "dangling_content": stale_read.hex()
            }

    # =========================================================================
    # 2. MEM-02: Stack Buffer Overflow & Stack Canary Trap
    # =========================================================================
    @staticmethod
    def simulate_mem02_stack_overflow(input_data: bytes, buffer_size: int = 64, stack_protector: bool = True) -> Tuple[bool, str, Dict[str, Any]]:
        """
        MEM-02: Stack Buffer Overflow & Stack Protector simulation.
        - Buffer of size `buffer_size` placed before canary guard (8 bytes) and return address (8 bytes).
        - If input_data > buffer_size and stack_protector=False: Return address overwritten (control hijacked).
        - If stack_protector=True: Mismatch in __stack_chk_guard triggers instant __stack_chk_fail abort.
        """
        CANARY_SECRET = b"\xde\xad\xbe\xef\xca\xfe\xba\xbe"
        ORIGINAL_RET = b"\x00\x00\x00\x00\x00\x40\x10\x00" # Normal caller address

        # Virtual stack frame layout: [buffer (64B)] [canary (8B)] [saved_ret (8B)]
        stack_frame = bytearray(buffer_size + 8 + 8)
        stack_frame[buffer_size:buffer_size+8] = CANARY_SECRET
        stack_frame[buffer_size+8:buffer_size+16] = ORIGINAL_RET

        # Unchecked copy (e.g. strcpy / sprintf)
        overflow_len = min(len(input_data), len(stack_frame))
        stack_frame[:overflow_len] = input_data[:overflow_len]

        current_canary = bytes(stack_frame[buffer_size:buffer_size+8])
        current_ret = bytes(stack_frame[buffer_size+8:buffer_size+16])

        if len(input_data) > buffer_size:
            if stack_protector:
                if current_canary != CANARY_SECRET:
                    return False, "BLOCKED: *** stack smashing detected ***: terminated by __stack_chk_fail! Process safely halted.", {
                        "canary_corrupted": True,
                        "hijacked": False
                    }
            else:
                # Vulnerable without canary: Function epilogue jumps to overwritten return address
                return True, f"EXPLOITED: Return address overwritten with {current_ret.hex()}! Control flow hijacked.", {
                    "canary_corrupted": True,
                    "hijacked": True
                }

        return True, "NORMAL: Input within buffer bounds.", {"canary_corrupted": False, "hijacked": False}

    # =========================================================================
    # 3. MEM-03: Double Free
    # =========================================================================
    @staticmethod
    def simulate_mem03_double_free(safe_free_pattern: bool) -> Tuple[bool, str, Dict[str, Any]]:
        """
        MEM-03: Double Free simulation.
        - Attempting to free an already freed object.
        - safe_free_pattern=False: glibc heap metadata corruption / crash or tcache poisoning.
        - safe_free_pattern=True: Pointer is set to NULL immediately upon first free (free(NULL) is safe no-op).
        """
        class PointerWrapper:
            def __init__(self, addr: int):
                self.addr = addr
                self.is_freed = False

        ptr = PointerWrapper(0x5555_a000)

        # 1st Free
        ptr.is_freed = True
        if safe_free_pattern:
            ptr.addr = 0 # SAFE_FREE sets pointer to NULL (0)

        # 2nd Free attempt
        if not safe_free_pattern:
            # Vulnerable: Pointer retains address 0x5555_a000
            return True, "EXPLOITED: free(): double free detected in tcache 2! Fastbin/tcache metadata corrupted.", {
                "safe_free": False,
                "corrupted": True
            }
        else:
            # Hardened: free(NULL) is a standard safe no-op in C99/POSIX
            return False, "BLOCKED: SAFE_FREE pattern guarded double deallocation! free(NULL) executed as safe no-op.", {
                "safe_free": True,
                "corrupted": False
            }

    # =========================================================================
    # 4. CRYP-01: AES-ECB Structural Pattern Leak
    # =========================================================================
    @staticmethod
    def simulate_cryp01_aes_ecb_leak(image_blocks: List[bytes], use_gcm: bool) -> Tuple[bool, str, Dict[str, Any]]:
        """
        CRYP-01: AES-ECB vs AES-GCM on repetitive spatial/sensor data.
        - If use_gcm=False (ECB mode): Identical 16-byte plaintext blocks produce identical ciphertexts,
          leaking object contours (e.g. LiDAR obstacles or camera patterns).
        - If use_gcm=True (GCM mode): Semantic security + randomized IV ensure identical blocks yield unique ciphertexts.
        """
        key = b"0123456789abcdef0123456789abcdef" # 256-bit key

        if not use_gcm:
            # ECB Mode (Vulnerable)
            cipher = Cipher(algorithms.AES(key), modes.ECB(), backend=default_backend())
            encryptor = cipher.encryptor()
            cipher_blocks = [encryptor.update(blk) for blk in image_blocks]
            # Check if block 0 == block 1 (identical plaintext yielded identical ciphertext)
            is_pattern_leaked = (cipher_blocks[0] == cipher_blocks[1])
            return is_pattern_leaked, "EXPLOITED: AES-ECB mode preserved spatial patterns! Identical sensor blocks yielded identical ciphertext.", {
                "mode": "ECB",
                "blocks_identical": is_pattern_leaked,
                "unique_cipher_blocks": len(set(cipher_blocks))
            }
        else:
            # GCM Mode (Hardened)
            iv = os.urandom(12)
            cipher = Cipher(algorithms.AES(key), modes.GCM(iv), backend=default_backend())
            encryptor = cipher.encryptor()
            # GCM encrypts as a single stream with authenticated tag
            full_plain = b"".join(image_blocks)
            ciphertext = encryptor.update(full_plain) + encryptor.finalize()
            tag = encryptor.tag
            return False, "BLOCKED: AES-GCM provided semantic security and authentication! Structural patterns completely randomized.", {
                "mode": "GCM",
                "ciphertext_len": len(ciphertext),
                "tag": tag.hex()
            }

    # =========================================================================
    # 5. CRYP-02: AES-GCM Nonce Reuse Catastrophe
    # =========================================================================
    @staticmethod
    def simulate_cryp02_gcm_nonce_reuse(plain1: bytes, plain2: bytes, reuse_nonce: bool) -> Tuple[bool, str, Dict[str, Any]]:
        """
        CRYP-02: AES-GCM Nonce Reuse Catastrophe.
        - If reuse_nonce=True: Reusing (Key, IV) across two messages allows adversary to XOR ciphertexts:
          C1 ^ C2 = P1 ^ P2. If P1 is known, P2 is immediately recovered without the key!
        - If reuse_nonce=False: Each encryption utilizes a fresh cryptographically random 96-bit nonce.
        """
        key = b"SECURE_ROBOT_AES256_KEY_00000000"

        if reuse_nonce:
            static_iv = b"STATIC_IV_96" # 12 bytes static IV
            c1_obj = Cipher(algorithms.AES(key), modes.GCM(static_iv), backend=default_backend()).encryptor()
            c2_obj = Cipher(algorithms.AES(key), modes.GCM(static_iv), backend=default_backend()).encryptor()

            c1 = c1_obj.update(plain1) + c1_obj.finalize()
            c2 = c2_obj.update(plain2) + c2_obj.finalize()

            # Attacker XORs ciphertexts: C1 ^ C2 == P1 ^ P2
            min_len = min(len(c1), len(c2))
            c_xor = bytes(a ^ b for a, b in zip(c1[:min_len], c2[:min_len]))
            # If plain1 is known telemetry header: recovered_p2 = c_xor ^ plain1
            recovered_p2 = bytes(x ^ p for x, p in zip(c_xor, plain1[:min_len]))
            is_recovered = (recovered_p2 == plain2[:min_len])

            return is_recovered, f"EXPLOITED: AES-GCM Nonce Reuse Catastrophe! Plaintext recovered via ciphertext XOR: {recovered_p2}", {
                "recovered_plaintext": recovered_p2.decode(errors="ignore"),
                "nonce_reused": True
            }
        else:
            # Hardened: Fresh CSPRNG nonce per message
            iv1 = os.urandom(12)
            iv2 = os.urandom(12)
            c1_obj = Cipher(algorithms.AES(key), modes.GCM(iv1), backend=default_backend()).encryptor()
            c2_obj = Cipher(algorithms.AES(key), modes.GCM(iv2), backend=default_backend()).encryptor()

            c1 = c1_obj.update(plain1) + c1_obj.finalize()
            c2 = c2_obj.update(plain2) + c2_obj.finalize()

            min_len = min(len(c1), len(c2))
            c_xor = bytes(a ^ b for a, b in zip(c1[:min_len], c2[:min_len]))
            blind_guess = bytes(x ^ p for x, p in zip(c_xor, plain1[:min_len]))
            is_recovered = (blind_guess == plain2[:min_len])

            return False, "BLOCKED: CSPRNG one-time nonces enforced! Ciphertext XOR reveals only pseudorandom noise.", {
                "nonce_reused": False,
                "recovered": False
            }

    # =========================================================================
    # 6. CRYP-03: Timing Side-Channel in MAC Verification
    # =========================================================================
    @staticmethod
    def simulate_cryp03_mac_timing(expected_mac: bytes, test_mac: bytes, constant_time: bool) -> Tuple[bool, str, Dict[str, Any]]:
        """
        CRYP-03: Variable-Time (Early Exit) vs Constant-Time MAC Comparison.
        - If constant_time=False: Loop exits on first non-matching byte, leaking index of mismatch via execution time.
        - If constant_time=True: Uses hmac.compare_digest / CRYPTO_memcmp, checking all bytes regardless of mismatches.
        """
        if not constant_time:
            # Variable-time comparison (vulnerable memcmp)
            matched_bytes = 0
            for b1, b2 in zip(expected_mac, test_mac):
                if b1 != b2:
                    break
                matched_bytes += 1
            is_valid = (expected_mac == test_mac)
            return True, f"EXPLOITED: Early-exit comparison leaked prefix length ({matched_bytes} bytes matched)! Susceptible to timing attack.", {
                "matched_bytes": matched_bytes,
                "constant_time": False
            }
        else:
            # Constant-time comparison (hardened)
            is_valid = hmac.compare_digest(expected_mac, test_mac)
            return False, "BLOCKED: Constant-time comparison (hmac.compare_digest) verified all bytes uniformly with zero timing delta.", {
                "constant_time": True,
                "is_valid": is_valid
            }
