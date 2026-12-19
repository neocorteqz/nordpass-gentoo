# Security and review

This independent overlay packages proprietary software. The packager cannot audit the complete client. Use the vendor-supported distribution if you require Snap confinement or automatic vendor refreshes.

## What changes outside Snap

The wrapper skips the Snap desktop scripts and their sandbox-disabling switch. It does not reproduce strict Snap filesystem, network or service restrictions. The Electron main process retains ordinary user access. Root ownership of the installed files protects the application directory from routine user writes. It does not isolate application data from other programs running as the same user.

Use a normal account with a working desktop keyring. Never start the client with sudo, add a sandbox bypass, or grant setuid to extracted executables. Keep the desktop, browser and overlay updated. Check the installed launcher whenever changing session or desktop.

## Review a release

1. Compare the stable amd64 Store identity, revision, size and SHA3-384 with the downloaded Snap. The updater trusts the HTTPS store response. Portage pins the bytes using independent Manifest algorithms. Neither step verifies a vendor signature.
2. Inspect the new launcher, requested interfaces, native modules and desktop URL scheme. Compare the staged ELF inventory with scripts/needed.txt. Review new providers in RDEPEND and test on a clean system before updating the baseline. Static analysis misses runtime-loaded libraries.
3. Test a disposable session first. Check login handoff, lock, unlock, restart, clipboard expiry and keyring prompts. Run bash scripts/verify.sh. A visible filter indicates filtering on that process only. The check cannot establish the renderer role when arguments are hidden, confirm key storage, or demonstrate full confinement.
4. Keep credentials out of terminal history and diagnostics. Report packaging problems with sanitized version and error details. Use GitHub private vulnerability reporting if enabled for sensitive overlay issues. Report client vulnerabilities directly to NordPass. Never put passwords, vault exports, browser callbacks, tokens or raw process arguments in an issue.

## Automation boundaries

PR checks have read-only repository access. The staging job uses an ephemeral Docker container without host mounts or privileged mode. No login or vault secrets are needed. The vendor GUI is never launched by the checks. The staged build pins both Gentoo images by digest. Refresh those pins together after reviewing upstream changes. The separate pkgcheck job tracks current packages. Only the manual draft job requests release write access. Review the exact commit and release notes before publishing.

The staged layout contract lives in scripts/required.txt. Review it alongside changes to the installed payload. The Portage Manifest hashes the compressed download and cannot identify missing files inside it. Revision 237 stages no symlinks under /opt/nordpass. Keep the allowlist empty until a real alias is reviewed, then record the exact path and target and rerun staging.
