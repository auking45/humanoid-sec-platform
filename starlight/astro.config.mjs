import { defineConfig } from 'astro/config';
import starlight from '@astrojs/starlight';
import remarkMath from 'remark-math';
import rehypeKatex from 'rehype-katex';

const basePrefix = process.env.BASE_PATH ?? '/humanoid-sec-platform';

export default defineConfig({
  site: 'https://auking45.github.io',
  base: basePrefix,
  prefetch: {
    prefetchAll: true,
    defaultStrategy: 'hover',
  },
  markdown: {
    remarkPlugins: [remarkMath],
    rehypePlugins: [rehypeKatex],
  },
  integrations: [
    starlight({
      title: 'Humanoid Security Platform',
      tagline: 'QEMU & L4T Security Verification for NVIDIA Jetson Humanoid Robots',
      social: {
        github: 'https://github.com/auking45/humanoid-sec-platform',
      },
      defaultLocale: 'root',
      locales: {
        root: {
          label: '한국어',
          lang: 'ko',
        },
        en: {
          label: 'English',
          lang: 'en',
        },
      },
      customCss: ['./src/styles/custom.css'],
      head: [
        {
          tag: 'link',
          attrs: {
            rel: 'stylesheet',
            href: 'https://cdn.jsdelivr.net/gh/orioncactus/pretendard@v1.3.9/dist/web/variable/pretendardvariable-dynamic-subset.min.css',
          },
        },
        {
          tag: 'link',
          attrs: {
            rel: 'stylesheet',
            href: 'https://fonts.googleapis.com/css2?family=JetBrains+Mono:ital,wght@0,400..700;1,400..700&display=swap',
          },
        },
      ],
      sidebar: [
        {
          label: '시작하기',
          translations: { en: 'Getting Started' },
          items: [
            { label: '빠른 시작 가이드', translations: { en: 'Quick Start Guide' }, slug: 'quick-start' },
            { label: 'E2E 검증 & 공격 실습 가이드', translations: { en: 'E2E Verification & Attack Lab' }, slug: 'e2e-verification-guide' },
            { label: '공격 시나리오 및 다계층 방어 가이드', translations: { en: 'Attack Scenarios & Defense Guide' }, slug: 'attack-defense-guide' },
            { label: '물리 보드 배포 & 플래싱', translations: { en: 'Hardware Deployment & Flashing' }, slug: 'hardware-deployment-guide' },
          ],
        },
        {
          label: '마스터 로드맵',
          translations: { en: 'Master Roadmap' },
          items: [
            { label: '실행 체크리스트', translations: { en: 'Roadmap Checklist' }, slug: 'roadmap-checklist' },
          ],
        },
        {
          label: '보안 입문 & 핵심 기술 가이드',
          translations: { en: 'Beginner & Technology Guides' },
          items: [
            { label: '01. 키 관리와 PKCS#11 (Zero-Key)', translations: { en: '01. Key Management & PKCS#11' }, slug: 'guides/01-key-management-and-pkcs11' },
            { label: '02. ARM TrustZone & fTPM 2.0', translations: { en: '02. ARM TrustZone & fTPM 2.0' }, slug: 'guides/02-trustzone-and-ftpm' },
            { label: '03. 리눅스 커널 하드닝 (KSPP)', translations: { en: '03. Linux Kernel Hardening' }, slug: 'guides/03-linux-kernel-hardening' },
            { label: '04. 스토리지 무결성 (Merkle/verity)', translations: { en: '04. Storage Integrity (dm-verity)' }, slug: 'guides/04-storage-integrity-verity' },
            { label: '05. 런타임 원격 증명 & mTLS', translations: { en: '05. Runtime Attestation & mTLS' }, slug: 'guides/05-runtime-attestation-and-mtls' },
            { label: '06. 양자 내성 암호 (PQC/Hybrid)', translations: { en: '06. Post-Quantum Cryptography (PQC)' }, slug: 'guides/06-post-quantum-cryptography-pqc' },
            { label: '07. 기능 안전 & 긴급 제동 킬스위치', translations: { en: '07. Functional Safety & Kill-Switch' }, slug: 'guides/07-functional-safety-and-emergency-killswitch' },
            { label: '08. 보안 A/B OTA & 롤백 방지', translations: { en: '08. Secure A/B OTA & Anti-Rollback' }, slug: 'guides/08-secure-ab-ota-and-anti-rollback' },
            { label: '09. 물리 하드웨어 HIL 테스트베드', translations: { en: '09. Physical Hardware HIL Testbed' }, slug: 'guides/09-hil-testbed-and-hardware-ci' },
            { label: '10. 8대 보안 설정 오류 & 익스플로잇', translations: { en: '10. Security Misconfigurations & Exploits' }, slug: 'guides/10-common-security-misconfigurations-and-exploits' },
            { label: '11. 메모리 안전성 & 암호 오용 익스플로잇', translations: { en: '11. Memory Safety & Crypto Exploits' }, slug: 'guides/11-memory-safety-and-cryptographic-exploits' },
          ],
        },
        {
          label: '보안 설계 및 명세서',
          translations: { en: 'Design & Specifications' },
          items: [
            { label: '시스템 아키텍처', translations: { en: 'System Architecture' }, slug: 'architecture' },
            { label: '보안 요구사항 정의서 (SRD)', translations: { en: 'Security Requirements (SRD)' }, slug: 'requirements' },
            { label: '키 관리 및 HSM / mTLS', translations: { en: 'Key Management & HSM / mTLS' }, slug: 'key-management-hsm' },
            { label: '위협 모델링 (STRIDE)', translations: { en: 'Threat Modeling (STRIDE)' }, slug: 'threat-model' },
          ],
        },
        {
          label: '엔지니어링 상세 규격서 (Features)',
          translations: { en: 'Feature Deep-Dives' },
          items: [
            { label: '01. Secure Boot & UEFI db', translations: { en: '01. Secure Boot & UEFI db' }, slug: 'features/01-secure-boot-uefi' },
            { label: '02. TrustZone & fTPM 2.0', translations: { en: '02. TrustZone & fTPM 2.0' }, slug: 'features/02-trustzone-optee-ftpm' },
            { label: '03. Kernel Hardening & Module Sign', translations: { en: '03. Kernel Hardening & Module Sign' }, slug: 'features/03-kernel-hardening-kspp' },
            { label: '04. EROFS + dm-verity + OverlayFS', translations: { en: '04. EROFS + dm-verity + OverlayFS' }, slug: 'features/04-storage-integrity-verity' },
            { label: '05. IMA PCR 10 & Remote Attestation', translations: { en: '05. IMA PCR 10 & Remote Attestation' }, slug: 'features/05-runtime-attestation-ima' },
            { label: '06. Zero Key & TLS 1.3 mTLS', translations: { en: '06. Zero Key & TLS 1.3 mTLS' }, slug: 'features/06-zero-key-management-mtls' },
          ],
        },
        {
          label: '인터랙티브 다이어그램',
          translations: { en: 'Archify Diagrams' },
          items: [
            { label: '다이어그램 갤러리', translations: { en: 'Diagrams Gallery' }, slug: 'diagrams' },
          ],
        },
        {
          label: '세미나 발표 슬라이드 (Reveal.js)',
          translations: { en: 'Seminar Slides (Reveal.js)' },
          items: [
            { label: '📊 전체 발표자료 허브 포털', translations: { en: '📊 Presentation Hub' }, link: '/humanoid-sec-platform/presentations/index.html', attrs: { target: '_blank' } },
            { label: '01. 키 관리와 PKCS#11 슬라이드', translations: { en: '01. Key Management & PKCS#11 Slides' }, link: '/humanoid-sec-platform/presentations/guide_01_key_management_and_pkcs11.html', attrs: { target: '_blank' } },
            { label: '02. ARM TrustZone & fTPM 슬라이드', translations: { en: '02. ARM TrustZone & fTPM Slides' }, link: '/humanoid-sec-platform/presentations/guide_02_trustzone_and_ftpm.html', attrs: { target: '_blank' } },
            { label: '03. 리눅스 커널 하드닝 슬라이드', translations: { en: '03. Linux Kernel Hardening Slides' }, link: '/humanoid-sec-platform/presentations/guide_03_linux_kernel_hardening.html', attrs: { target: '_blank' } },
            { label: '04. 스토리지 무결성 & dm-verity 슬라이드', translations: { en: '04. Storage Integrity Slides' }, link: '/humanoid-sec-platform/presentations/guide_04_storage_integrity_verity.html', attrs: { target: '_blank' } },
            { label: '05. 원격 증명 & TLS 1.3 mTLS 슬라이드', translations: { en: '05. Remote Attestation Slides' }, link: '/humanoid-sec-platform/presentations/guide_05_runtime_attestation_and_mtls.html', attrs: { target: '_blank' } },
            { label: '06. 양자 내성 암호 & 하이브리드 슬라이드', translations: { en: '06. Post-Quantum Cryptography Slides' }, link: '/humanoid-sec-platform/presentations/guide_06_post_quantum_cryptography_pqc.html', attrs: { target: '_blank' } },
            { label: '07. 기능 안전 & 긴급 제동 킬스위치 슬라이드', translations: { en: '07. Safety Kill-Switch Slides' }, link: '/humanoid-sec-platform/presentations/guide_07_functional_safety_and_emergency_killswitch.html', attrs: { target: '_blank' } },
            { label: '08. 보안 A/B OTA & 롤백 방지 슬라이드', translations: { en: '08. Secure A/B OTA & Anti-Rollback Slides' }, link: '/humanoid-sec-platform/presentations/guide_08_secure_ab_ota_and_anti_rollback.html', attrs: { target: '_blank' } },
            { label: '09. 물리 하드웨어 HIL 테스트베드 슬라이드', translations: { en: '09. Physical Hardware HIL Slides' }, link: '/humanoid-sec-platform/presentations/guide_09_hil_testbed_and_hardware_ci.html', attrs: { target: '_blank' } },
            { label: '10. 8대 보안 설정 오류 & 익스플로잇 슬라이드', translations: { en: '10. Misconfigurations & Exploits Slides' }, link: '/humanoid-sec-platform/presentations/guide_10_common_security_misconfigurations_and_exploits.html', attrs: { target: '_blank' } },
            { label: '11. 메모리 안전성 & 암호 오용 슬라이드', translations: { en: '11. Memory Safety & Crypto Misuse Slides' }, link: '/humanoid-sec-platform/presentations/guide_11_memory_safety_and_cryptographic_exploits.html', attrs: { target: '_blank' } },
          ],
        },
      ],
    }),
  ],
});
