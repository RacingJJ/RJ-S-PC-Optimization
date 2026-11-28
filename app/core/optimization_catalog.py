"""Reviewed per-user Windows tweaks. Only HKCU settings are used in this starter catalog."""
from __future__ import annotations

OPTIMIZATIONS: list[dict[str, object]] = [
    {
        "id": "show_file_extensions", "title": "Show file extensions", "category": "safe",
        "description": "Shows .exe, .png, .txt and other file endings in File Explorer. Makes file types easier to identify.",
        "impact": "Explorer preference", "actions": [
            {"path": r"Software\\Microsoft\\Windows\\CurrentVersion\\Explorer\\Advanced", "name": "HideFileExt", "type": "DWORD", "value": 0},
        ],
    },
    {
        "id": "show_hidden_files", "title": "Show hidden files", "category": "safe",
        "description": "Shows files and folders marked hidden in File Explorer. Protected operating-system files remain separately protected by Windows settings.",
        "impact": "Explorer preference", "actions": [
            {"path": r"Software\\Microsoft\\Windows\\CurrentVersion\\Explorer\\Advanced", "name": "Hidden", "type": "DWORD", "value": 1},
        ],
    },
    {
        "id": "disable_transparency", "title": "Turn off transparency effects", "category": "safe",
        "description": "Disables Windows interface transparency for the current user. This is mainly a visual preference; performance gains may be small or unnoticeable.",
        "impact": "Visual preference", "actions": [
            {"path": r"Software\\Microsoft\\Windows\\CurrentVersion\\Themes\\Personalize", "name": "EnableTransparency", "type": "DWORD", "value": 0},
        ],
    },
    {
        "id": "disable_tips", "title": "Reduce Windows tips and suggestions", "category": "safe",
        "description": "Turns off selected Windows consumer tips and suggested-content prompts for the current user. Does not disable security notifications.",
        "impact": "Fewer suggestions", "actions": [
            {"path": r"Software\\Microsoft\\Windows\\CurrentVersion\\ContentDeliveryManager", "name": "SubscribedContent-338389Enabled", "type": "DWORD", "value": 0},
            {"path": r"Software\\Microsoft\\Windows\\CurrentVersion\\ContentDeliveryManager", "name": "SystemPaneSuggestionsEnabled", "type": "DWORD", "value": 0},
        ],
    },
    {
        "id": "disable_game_dvr", "title": "Disable background game recording", "category": "safe",
        "description": "Turns off Xbox Game DVR background capture for the current user. Manual recording features may be affected. It does not uninstall Xbox Game Bar.",
        "impact": "Recording preference", "actions": [
            {"path": r"Software\\Microsoft\\Windows\\CurrentVersion\\GameDVR", "name": "AppCaptureEnabled", "type": "DWORD", "value": 0},
            {"path": r"System\\GameConfigStore", "name": "GameDVR_Enabled", "type": "DWORD", "value": 0},
        ],
    },
    {
        "id": "disable_background_apps", "title": "Restrict background app activity", "category": "advanced",
        "description": "Sets the current-user background-app policy to restricted. Some apps may stop refreshing, syncing, or sending timely notifications. Review your apps before enabling.",
        "impact": "May affect notifications and sync", "actions": [
            {"path": r"Software\\Microsoft\\Windows\\CurrentVersion\\BackgroundAccessApplications", "name": "GlobalUserDisabled", "type": "DWORD", "value": 1},
        ],
    },
    {
        "id": "disable_fast_startup", "title": "Turn off Fast Startup", "category": "advanced",
        "description": "Disables Windows Fast Startup. Shutdown/startup behavior changes and booting may take longer. Useful only for specific dual-boot or driver troubleshooting cases; not a general FPS boost.",
        "impact": "May increase boot time", "actions": [
            {"path": r"System\\CurrentControlSet\\Control\\Session Manager\\Power", "name": "HiberbootEnabled", "type": "DWORD", "value": 0},
        ],
    },
    {
        "id": "hide_widgets", "title": "Hide the Widgets taskbar button", "category": "advanced",
        "description": "Hides the Windows 11 Widgets button for the current user. This is a taskbar preference and does not remove the Widgets component.",
        "impact": "Windows 11 UI preference", "actions": [
            {"path": r"Software\\Microsoft\\Windows\\CurrentVersion\\Explorer\\Advanced", "name": "TaskbarDa", "type": "DWORD", "value": 0},
        ],
    },
]


def get_optimizations(category: str | None = None) -> list[dict[str, object]]:
    if category is None:
        return list(OPTIMIZATIONS)
    return [item for item in OPTIMIZATIONS if item["category"] == category]
