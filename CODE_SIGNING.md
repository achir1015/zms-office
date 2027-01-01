# Code signing policy

**Status: application in preparation. No Windows release has been code signed so far.**
目前狀態：準備申請中，到目前為止的 Windows 安裝檔都沒有數位簽章。

Once the project is accepted, the following applies:

> Free code signing provided by [SignPath.io](https://about.signpath.io), certificate by [SignPath Foundation](https://signpath.org).

## Team roles

| Role | Members |
| --- | --- |
| Authors (committers) | [achir1015](https://github.com/achir1015) |
| Reviewers | [achir1015](https://github.com/achir1015) |
| Approvers | [achir1015](https://github.com/achir1015) |

Changes proposed by anyone else are reviewed by a team member before they are merged. Every signing request is approved manually. Code in this repository is written with the help of an AI assistant (Claude) and published by the author.

## What is signed

- Only files built from this repository: `ZMSOffice.exe`, `ZMSOfficeMCP.exe` and the installer `ZMSOffice-Setup-<version>.exe`.
- Files from other projects (Python, MariaDB, ONLYOFFICE editors, draw.io, pywebview and others) are included and are not signed under this project. See [THIRD-PARTY.md](THIRD-PARTY.md).
- Builds run on GitHub-hosted runners: [windows.yml](.github/workflows/windows.yml).

## Privacy

See the [privacy policy](PRIVACY.md).

## Uninstalling

Windows: Settings → Apps → Installed apps, or the uninstall shortcut in the Start menu. Your data stays in `%LOCALAPPDATA%\ZMSOffice` until you delete it.
