# Distribution

RC9 is a source-only experimental prerelease. The FULL ZIP contains the code, assets, reference data, documentation and tests; GitHub's automatic source archive is also suitable for source installation. No Windows installer or Linux executable is approved for redistribution in RC9.

Runtime: `python -m pip install -r requirements.txt`. For optional previews install Pillow; for optional frozen builds use `python -m pip install -r requirements-build.txt`. The existing `build.sh` / `build.ps1` and Inno Setup recipe are retained for local experiments. Build and run the native smoke test on each target before considering release. `install_desktop.sh` is optional and local only. Workflow files have manual dispatch only; repository Actions must stay disabled unless the maintainer explicitly changes policy.

Before distributing binaries, verify dependencies and full licence notices, reproducible build metadata, clean-system launch and installer/uninstaller, SHA-256 checksums, and platform-specific behaviour. Do not claim that a source test certifies a bundled executable. See [Third-party notices](THIRD_PARTY_NOTICES.md), [Testing](TESTING.md) and [Release Checklist](RELEASE_CHECKLIST.md).
