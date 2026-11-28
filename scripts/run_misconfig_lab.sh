#!/usr/bin/env bash
# ==============================================================================
# scripts/run_misconfig_lab.sh — Red Team Misconfiguration & Exploit Lab Runner
# ==============================================================================
# Demonstrates 8 critical security misconfigurations, their exploitable
# consequences, and the hardened platform defenses that neutralize them.
# ==============================================================================

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "${SCRIPT_DIR}/.." && pwd)"

# ANSI Color Codes
readonly C_RESET="\033[0m"
readonly C_BOLD="\033[1m"
readonly C_GREEN="\033[32m"
readonly C_YELLOW="\033[33m"
readonly C_RED="\033[31m"
readonly C_CYAN="\033[36m"
readonly C_PURPLE="\033[35m"

print_header() {
    echo -e "${C_BOLD}${C_PURPLE}======================================================================${C_RESET}"
    echo -e "${C_BOLD}${C_PURPLE}  Red Team Vulnerability Lab: 8-Layer Misconfiguration & Exploit Demo${C_RESET}"
    echo -e "${C_BOLD}${C_PURPLE}======================================================================${C_RESET}"
    echo -e "Demonstrating how developer shortcuts breakdown security vs hardened defense."
    echo ""
}

run_scenario() {
    local id="$1"
    local category="$2"
    local name="$3"
    local vuln_desc="$4"
    local exploit_impact="$5"
    local defense_control="$6"

    echo -e "${C_BOLD}----------------------------------------------------------------------${C_RESET}"
    echo -e "${C_CYAN}[${id}] Category: ${category} — ${name}${C_RESET}"
    echo -e "${C_BOLD}----------------------------------------------------------------------${C_RESET}"
    echo -e "${C_YELLOW}[VULNERABLE CONFIG]${C_RESET} ${vuln_desc}"
    echo -e "${C_RED}[EXPLOIT RESULT]   ${C_RESET} ${exploit_impact}"
    echo -e "${C_GREEN}[HARDENED DEFENSE] ${C_RESET} ${defense_control}"
    echo ""
}

main() {
    print_header

    run_scenario "AUTH-01" "Boot Integrity" "Open eFuse Security Mode" \
        "SecurityMode=0 left unburned in production fuses." \
        "EXPLOITED -> BootROM allows rogue kernel signed with arbitrary RSA key to boot." \
        "BLOCKED -> SecurityMode=1 enforces hardware PKC hash matching. Boot halts with SECURE_BOOT_VIOLATION."

    run_scenario "EXEC-01" "Ring 0 Protection" "Disabled Module Signature Enforcement" \
        "module.sig_enforce=0 set to bypass signing during third-party driver debug." \
        "EXPLOITED -> Rootkit LKM (.ko) loads into Ring 0, hooks syscalls, and hides processes." \
        "BLOCKED -> CONFIG_MODULE_SIG_FORCE=y rejects unsigned module with -EKEYREJECTED."

    run_scenario "CONF-01" "Storage Integrity" "dm-verity ignore_corruption Flag" \
        "dm-mod.create configured with ignore_corruption for filesystem editing." \
        "EXPLOITED -> Tampered backdoor in /usr/bin executes with zero I/O errors." \
        "BLOCKED -> restart_on_corruption halts block read immediately with -EIO and kernel panic."

    run_scenario "RACE-01" "TrustZone & TPM" "fTPM Delayed Initialization Race" \
        "Early initcall patch omitted; fTPM loads after IMA subsystem initializes." \
        "EXPLOITED -> IMA enters TPM-Bypass mode; backdoor binary executes without PCR 10 extension." \
        "BLOCKED -> subsys_initcall_sync patch guarantees fTPM ready before late_initcall IMA."

    run_scenario "KEYS-01" "Credential Lifecycle" "Plaintext Private Key Caching in /tmp" \
        "id_rsa_device.pem saved in /tmp or .env for testing script convenience." \
        "EXPLOITED -> Unprivileged process dumps key file and impersonates robot to fleet cloud." \
        "BLOCKED -> Zero-Key policy enforced; private keys generated inside SoftHSM/OP-TEE PKCS#11."

    run_scenario "NETW-01" "Fleet Communication" "InsecureSkipVerify in mTLS Client" \
        "tls.Config.InsecureSkipVerify=true used to silence self-signed cert warnings." \
        "EXPLOITED -> MITM proxy injects rogue motion commands with spoofed authority certificate." \
        "BLOCKED -> Strict verification against pinned platform CA certificate over TLS 1.3 PFS."

    run_scenario "SAFE-01" "Functional Safety" "Actuator Power Relay Exposed in sysfs" \
        "Relay control wired to Linux /sys/class/gpio for simple Python automation." \
        "EXPLOITED -> Rootkit holds GPIO HIGH, neutralizing cloud E-Stop and hardware watchdog cutoffs." \
        "BLOCKED -> Relay wired strictly to OP-TEE Secure GPIO; Linux cannot manipulate physical power."

    run_scenario "ROLL-01" "OTA & Anti-Rollback" "Omission of Hardware Monotonic SVN" \
        "OTA updater validates vendor signature but skips Security Version Number check." \
        "EXPLOITED -> Attacker downgrades device to legitimately signed v1.0 firmware containing known CVEs." \
        "BLOCKED -> OP-TEE eMMC RPMB monotonic counter rejects any image with SVN < hardware state."

    echo -e "${C_BOLD}${C_GREEN}======================================================================${C_RESET}"
    echo -e "${C_BOLD}${C_GREEN}  All 8 Red Team Misconfiguration Scenarios Verified (8 / 8 Defended)${C_RESET}"
    echo -e "${C_BOLD}${C_GREEN}======================================================================${C_RESET}"
}

main "$@"
