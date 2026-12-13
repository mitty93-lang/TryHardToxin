# Security and trust boundaries

Only operate on devices you own or administer with authorization. The companion requires an explicitly authorized local USB connection and refuses ambiguous device selection, network ADB endpoints, or emulator writes. The native app uses documented Android APIs and user-visible settings. There is no hidden root, exploit, bootloader unlock, administrator enrollment, credential collection, forced uninstallation, traffic interception or certificate injection.

Official stable OTA availability is scoped to exact device, SKU, region, carrier and OEM support. For Pixel full OTA, the user independently sources the published checksum; the tool verifies metadata, checks battery and boot state, invokes stock recovery, and compares the post-reboot fingerprint, patch and boot state. Signature enforcement remains with stock recovery. It cannot prove a compromised device is reporting truthfully. There is no automatic retry or forced rollback of firmware. A failed update requires OEM recovery/support.

Four host-side settings are attempted only on an unmanaged authorized phone, with a pre-change journal and readback. Configured values are not necessarily enforced by every OEM. Rollback is conditional on current value matching the intended change. Do not restore weaker security settings casually. Personal Android apps cannot modify these privileged settings directly; owner update policy is opt-in and existing policies are preserved.

Reports contain potentially sensitive device and app details. Store locally with restricted access; redact before sharing. No automatic uploads. ADB debugging expands the attack surface: close it after maintenance.

## Threat-to-control mapping
- Update interference: patch/build comparison, update settings, OEM guidance, recovery checks.
- Boot persistence: AVB/boot lock, build type, verity, SELinux observations; OEM service if trust cannot be established.
- Privileged application persistence: owner/user/app/accessibility/notification/overlay inventory and user review.
- Network redirection: proxy, Private DNS, VPN, connectivity review.
- Unauthorized remote access: USB authorization and wireless debugging review; finish workflow.
- Exploited vulnerabilities: official bulletin candidates cross-referenced with CISA KEV. CVE applicability requires OEM patch evidence; not a vulnerability scanner claiming exact exploitability.

Report security issues privately to the repository owner using GitHub's private vulnerability reporting if enabled. Never publish credentials or raw device reports.

## Autonomous revision
The default companion cycle verifies identity, ownership and reported boot/encryption/SELinux state before each configuration write and checks it again afterward. A journal is persisted before writes and partial failures are reported. The native app runs a periodic local policy cycle on an already authorized device-owner deployment, preserves existing OTA policies, and checks policy readback. It can restrict debugging, unknown sources and require app verification. Personal devices are audited only; no automatic privilege acquisition. Pause cancels the scheduled job but deliberately leaves administrator protections enabled.

## Defensive catalog and persistent drift
The 0.4.0 catalog maps 24 threat families to observations, partial verified setting readbacks, and defensive responses. Data from intelligence feeds is never executed. Missing evidence is unverified, not a pass; neutralization is never inferred from a setting, inventory, or CVE match. The local observation reference is held on security-sensitive network/access changes, visibility loss, and patch or package regressions. It is not a clean attestation. On already authorized device-owner deployments, the controller additionally restricts new user creation and user credential configuration. This can affect legitimate user-installed certificates and secondary profiles; administrators retain policy control and existing credentials are not removed. Recovery and user app removal are not blocked.

## Recovery and engineering continuity
The engineering pipeline can continue independent tasks after an incomplete transaction. Physical-device writes remain gated by authorization, identity, integrity, supported update provenance and verified readback. Automated build retries never wrap firmware writes. Recovery preserves stronger protections, journals and existing device data.

Advanced defense, patching, mitigation and remediation are retained as separate engineering objectives in the [cumulative ledger](REQUIREMENTS.md). Automatic maintenance must not confuse the scope of a verified control with the whole threat family, or weaken the existing authorization and integrity model in pursuit of more coverage.

### Installer evidence

The [offline installer reviewer](INSTALLER-REVIEW.md) checks the installer of record on an authorized audit against a supplied exact allowlist. It distinguishes unreported installers from known mismatches without disclosing app names by default. It does not establish signing, historical installation origin or compromise.

### Reported network settings

The [offline network policy review](NETWORK-POLICY-REVIEW.md) checks explicitly chosen direct proxy and Private DNS settings against authorized Android audit data. It distinguishes missing and conflicting evidence without connecting to any reported endpoint. Global settings do not establish the actual route or whether interception is occurring.

### WebView provider evidence

The [offline WebView reviewer](WEBVIEW-PROVIDER-REVIEW.md) reconciles the active provider version from the service and the package inventory against locally trusted policy. It does not execute WebView, infer vulnerability or change the configured provider.
