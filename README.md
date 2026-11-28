# RJ PC Optimizer

A Windows desktop utility for understanding your PC, reviewing storage usage, and changing selected Windows settings with clear risk labels and rollback support.

## Current features

- Dark dashboard with a red accent
- Live CPU and memory monitoring
- Mounted-drive capacity overview
- Background largest-file scan scoped to the current user's folder
- Temporary-file cleanup preview (no deletion yet)
- Safe and advanced optimization switches
- Per-user registry changes with saved original values and an undo action
- Individual confirmation for advanced changes
- Windows installer EXE build using PyInstaller + Inno Setup

## Optimization switches included so far

**Safe / low-risk:** show file extensions, show hidden files, disable transparency effects, reduce selected Windows tips, and disable background Xbox Game DVR capture.

**Advanced / use caution:** restrict background app activity, turn off Fast Startup, and hide the Windows 11 Widgets taskbar button.

Every tweak is applied separately. Original registry values are saved before changes so the app can restore them. The catalog does not include disabling Microsoft Defender, Windows Update, Firewall, or critical Windows services. The catalog is intentionally growing in reviewed batches rather than claiming 200 untested tweaks.

## Run locally

Requires Windows 10/11 and Python 3.10+.

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python main.py
```

## Build the installer EXE on your PC

1. Install Python 3.10+.
2. Install <https://jrsoftware.org/isinfo.php> (Inno Setup 6).
3. Double-click `build_installer.bat`.
4. The installer will be created at `dist\installer\RJ-PC-Optimizer-Setup.exe`.

The installer is per-user and does not require administrator privileges. It creates a Start Menu shortcut and offers an optional desktop shortcut.

## Download a cloud-built installer

Every push to `main` starts the Windows installer workflow. When it finishes, open the repository's **Actions** tab, select **Build Windows installer**, open the latest successful run, and download the `RJ-PC-Optimizer-Windows-Installer` artifact. To publish a permanent GitHub Release with the installer attached, create and push a version tag such as `v0.2.0`.

## Safety notes

- Cleanup remains preview-only; it does not delete files.
- Registry tweaks are limited to the current Windows user (HKCU).
- Advanced changes require an additional confirmation.
- Switches are not bulk-applied.
- No optimizer can promise FPS gains from cosmetic or preference changes; descriptions explain when a setting is not a performance tweak.
