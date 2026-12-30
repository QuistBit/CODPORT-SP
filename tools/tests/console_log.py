"""Locate a console log without modifying current or historical artifacts.

Fresh owned profiles write console.log. Older builds may write rtcwconsole.log;
when both are present the canonical file wins. Resolve again when polling.
"""
from pathlib import Path


def console_log_path(profile: Path) -> Path:
    canonical = Path(profile) / "main/console.log"
    legacy = Path(profile) / "main/rtcwconsole.log"
    return canonical if canonical.is_file() or not legacy.is_file() else legacy
