#!/usr/bin/env python3
"""Generate clean GTA San Andreas PLAYER INFO & ACTIVE MISSIONS SVG cards."""

import base64
import html
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASSETS_DIR = os.path.join(ROOT, "assets")
os.makedirs(ASSETS_DIR, exist_ok=True)


def build_player_svg(avatar_jpg_path: str) -> str:
    w, h = 900, 224
    with open(avatar_jpg_path, "rb") as f:
        b64 = base64.b64encode(f.read()).decode("ascii")

    def stat_bar(x: int, y: int, label: str, pct: int, color: str) -> str:
        bw = 280
        fill_w = int(bw * (pct / 100.0))
        return (
            f'<text x="{x}" y="{y}" fill="#9CA3AF" font-family="ui-monospace, SFMono-Regular, Menlo, monospace" font-size="11.5" font-weight="700" letter-spacing="1">{label}</text>'
            f'<text x="{x + bw}" y="{y}" text-anchor="end" fill="#E5E7EB" font-family="ui-monospace, SFMono-Regular, Menlo, monospace" font-size="11.5" font-weight="700">{pct}%</text>'
            f'<rect x="{x}" y="{y + 8}" width="{bw}" height="9" rx="2" fill="#1A1F29" stroke="#22262C" stroke-width="1"/>'
            f'<rect x="{x}" y="{y + 8}" width="{fill_w}" height="9" rx="2" fill="{color}"/>'
        )

    bars = (
        stat_bar(28, 134, "PRODUCT DESIGN", 92, "#EAB308")
        + stat_bar(356, 134, "AI &amp; AUTOMATION", 88, "#4F9442")
        + stat_bar(28, 178, "3D &amp; MOTION", 80, "#60A5FA")
        + stat_bar(356, 178, "DISTRIBUTION", 90, "#F59E0B")
    )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="PLAYER INFO - ZANE ABDIN">
  <style>
    .eyebrow {{ font-family: ui-monospace, SFMono-Regular, Menlo, monospace; font-size: 12px; font-weight: 700; fill: #EAB308; letter-spacing: 1.6px; }}
    .name {{ font-family: Impact, "Arial Black", system-ui, sans-serif; font-size: 30px; fill: #F9FAFB; letter-spacing: 1px; }}
    .sub {{ font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Helvetica, Arial, sans-serif; font-size: 14.5px; fill: #9CA3AF; }}
  </style>

  <rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="8" fill="#0D1117" stroke="#22262C" stroke-width="1.2"/>

  <text x="28" y="38" class="eyebrow">PLAYER INFO // JEDDAH</text>
  <text x="28" y="76" class="name">ZANE ABDIN</text>
  <text x="28" y="102" class="sub">Creative Director &amp; Product Designer</text>

  {bars}

  <!-- Framed Avatar Slot -->
  <rect x="708" y="28" width="164" height="164" rx="6" fill="#111318" stroke="#22262C" stroke-width="2"/>
  <image href="data:image/jpeg;base64,{b64}" x="712" y="32" width="156" height="156" preserveAspectRatio="xMidYMid slice"/>
</svg>
"""


def build_missions_svg() -> str:
    w, h = 900, 212
    # 3 evenly spaced cards: left=0..288, mid=306..594, right=612..900 (18px gap)
    cards = [
        {
            "x": 0,
            "tag": "MISSION PASSED!",
            "tag_color": "#4F9442",
            "title": "sheetmail",
            "line1": "Serverless $0/mo AI email",
            "line2": "& follow-up engine in Sheets.",
            "footer": "JAVASCRIPT · MIT",
        },
        {
            "x": 306,
            "tag": "ACTIVE MISSION",
            "tag_color": "#EAB308",
            "title": "or/bit.",
            "line1": "Software, AI automation",
            "line2": "& product systems studio.",
            "footer": "FOUNDER · PRODUCT & AI",
        },
        {
            "x": 612,
            "tag": "ACTIVE MISSION",
            "tag_color": "#EAB308",
            "title": "gloopmeme",
            "line1": "Media, creative direction",
            "line2": "& internet distribution.",
            "footer": "MEDIA · CONTENT",
        },
    ]

    card_svgs = []
    for c in cards:
        x = c["x"]
        card_svgs.append(
            f'<rect x="{x + 0.5}" y="44.5" width="287" height="167" rx="8" fill="#111318" stroke="#22262C" stroke-width="1.2"/>'
            f'<text x="{x + 24}" y="76" font-family="ui-monospace, SFMono-Regular, Menlo, monospace" font-size="11" font-weight="700" fill="{c["tag_color"]}" letter-spacing="1.2">{html.escape(c["tag"])}</text>'
            f'<text x="{x + 24}" y="106" font-family="Impact, \'Arial Black\', system-ui, sans-serif" font-size="21" fill="#F9FAFB" letter-spacing="0.6">{html.escape(c["title"])}</text>'
            f'<text x="{x + 24}" y="134" font-family="-apple-system, BlinkMacSystemFont, \'Segoe UI\', Helvetica, sans-serif" font-size="13" fill="#9CA3AF">{html.escape(c["line1"])}</text>'
            f'<text x="{x + 24}" y="153" font-family="-apple-system, BlinkMacSystemFont, \'Segoe UI\', Helvetica, sans-serif" font-size="13" fill="#9CA3AF">{html.escape(c["line2"])}</text>'
            f'<text x="{x + 24}" y="188" font-family="ui-monospace, SFMono-Regular, Menlo, monospace" font-size="11" font-weight="700" fill="#6B7280" letter-spacing="1">{html.escape(c["footer"])}</text>'
        )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="ACTIVE MISSIONS">
  <text x="2" y="22" font-family="ui-monospace, SFMono-Regular, Menlo, monospace" font-size="13" font-weight="700" fill="#EAB308" letter-spacing="1.8">ACTIVE MISSIONS</text>
  <line x1="152" y1="17" x2="{w - 2}" y2="17" stroke="#22262C" stroke-width="1"/>
  {"".join(card_svgs)}
</svg>
"""


def main() -> None:
    avatar_jpg = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ASSETS_DIR, "avatar_gta.jpg")
    with open(os.path.join(ASSETS_DIR, "gta-player.svg"), "w", encoding="utf-8") as f:
        f.write(build_player_svg(avatar_jpg))
    with open(os.path.join(ASSETS_DIR, "gta-missions.svg"), "w", encoding="utf-8") as f:
        f.write(build_missions_svg())
    print("Generated assets/gta-player.svg and assets/gta-missions.svg")


if __name__ == "__main__":
    main()
