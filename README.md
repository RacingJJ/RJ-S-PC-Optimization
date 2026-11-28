# RJ PC Optimizer

A Windows desktop utility for understanding your PC, reviewing storage usage, and safely planning system maintenance.

## Stage 1 — Foundation

- Dark dashboard with a red accent
- Live CPU and memory monitoring
- Mounted-drive capacity overview
- Background largest-file scan scoped to the current user's folder
- Temporary-file cleanup preview (no deletion)
- Responsive UI while scans run

## Planned development

- 200 carefully reviewed optimization settings with explanations, risk labels, and rollback support
- Storage explorer with folder breakdowns and large-file filtering
- Cleanup categories with preview, explicit confirmation, and protected-path exclusions
- Startup application manager
- Gaming and Windows maintenance recommendations
- Restore points / exported settings snapshots where supported
- Windows EXE packaging and signed release workflow

## Safety approach

RJ PC Optimizer is designed to explain changes before applying them. It will not silently delete personal files, disable Windows security features, or indiscriminately turn off system services. Stage 1 is read-only: the cleanup page only previews candidates.

## Run locally

Requires Python 3.10+ and Windows 10/11 for the intended desktop experience.

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python main.py
```

## Build a standalone EXE

```powershell
py -m PyInstaller --noconfirm --clean --onefile --windowed --name "RJ PC Optimizer" main.py
```

The executable will be created in the `dist` folder.
