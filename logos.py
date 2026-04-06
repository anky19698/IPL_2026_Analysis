"""
IPL Team Logos — actual franchise logos loaded from logos/ folder as base64 PNGs.
"""

import base64, os

_LOGO_DIR = os.path.join(os.path.dirname(__file__), "logos")
_CACHE: dict[str, str] = {}

TEAM_CODES = ["CSK", "MI", "RCB", "KKR", "SRH", "DC", "PBKS", "RR", "LSG", "GT"]


def _load_b64(team_code: str) -> str:
    """Read the PNG file and return its base64 string, cached in memory."""
    if team_code in _CACHE:
        return _CACHE[team_code]
    path = os.path.join(_LOGO_DIR, f"{team_code}.png")
    if not os.path.isfile(path):
        _CACHE[team_code] = ""
        return ""
    with open(path, "rb") as f:
        b64 = base64.b64encode(f.read()).decode("utf-8")
    _CACHE[team_code] = b64
    return b64


def get_logo_svg(team_code: str, size: int = 80) -> str:
    """Return an HTML img tag with the team logo embedded as a base64 data URI."""
    b64 = _load_b64(team_code)
    if not b64:
        return ""
    return (
        f'<img src="data:image/png;base64,{b64}" '
        f'width="{size}" height="{size}" '
        f'style="vertical-align:middle; object-fit:contain;" />'
    )
