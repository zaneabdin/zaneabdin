#!/usr/bin/env python3
"""Generate authentic 2004 GTA San Andreas Pause Menu & HUD SVG cards."""

import base64
from datetime import datetime, timezone
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASSETS_DIR = os.path.join(ROOT, "assets")
os.makedirs(ASSETS_DIR, exist_ok=True)


def compute_stats(stats_json: dict) -> dict:
    user = stats_json["data"]["user"]
    repos = user["repositories"]["totalCount"]
    stars = sum(n["stargazerCount"] for n in user["repositories"]["nodes"])
    followers = user["followers"]["totalCount"]
    prs = user["pullRequests"]["totalCount"]
    cal = user["contributionsCollection"]["contributionCalendar"]
    contributions = cal["totalContributions"]

    days = [d for w in cal["weeks"] for d in w["contributionDays"]]
    today_str = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    non_future = [d for d in days if d["date"] <= today_str]

    best_streak = 0
    cur = 0
    for d in non_future:
        if d["contributionCount"] > 0:
            cur += 1
            best_streak = max(best_streak, cur)
        else:
            cur = 0

    current_streak = 0
    if non_future:
        idx = len(non_future) - 1
        if non_future[idx]["contributionCount"] == 0 and idx > 0:
            idx -= 1
        while idx >= 0 and non_future[idx]["contributionCount"] > 0:
            current_streak += 1
            idx -= 1

    return {
        "repos": repos,
        "stars": stars,
        "followers": followers,
        "prs": prs,
        "contributions": contributions,
        "current_streak": current_streak,
        "best_streak": best_streak,
        "weeks_26": cal["weeks"][-26:],
    }


def build_about_svg(stats: dict, avatar_jpg_path: str) -> str:
    w, h = 900, 185
    with open(avatar_jpg_path, "rb") as f:
        b64 = base64.b64encode(f.read()).decode("ascii")

    # Authentic GTA SA Pause Menu: pure black, sharp 0px corners, #7293a6/#b4cbe0 menu rows, #c8a86b gold title
    rows = [
        ("PLAYER", "ZANE ABDIN"),
        ("CREW", "OR/BIT.  ·  GLOOPMEME"),
        ("ROLE", "CREATIVE DIRECTOR & PRODUCT DESIGNER"),
        ("MISSION", "B2B-AI-OUTREACH-ENGINE (SHEETMAIL)"),
        ("REPUTATION", f'{stats["followers"]} FOLLOWERS  ·  {stats["repos"]} REPOS  ·  {stats["stars"]} STARS'),
    ]
    row_svg = []
    ry = 68
    for idx, (k, v) in enumerate(rows):
        val_col = "#ffffff" if idx == 0 else "#b4cbe0"
        row_svg.append(
            f'<text x="28" y="{ry}" class="lbl">{k}</text>'
            f'<text x="165" y="{ry}" class="val" fill="{val_col}">{v}</text>'
        )
        ry += 23

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="GTA San Andreas Pause Menu - Zane Abdin">
  <style>
    .title {{ font-family: Impact, "Arial Black", sans-serif; font-size: 24px; fill: #c8a86b; letter-spacing: 2px; }}
    .sub {{ font-family: "Arial Narrow", "Helvetica Neue", Arial, sans-serif; font-size: 12px; font-weight: 700; fill: #7293a6; letter-spacing: 2px; }}
    .lbl {{ font-family: "Arial Narrow", "Helvetica Neue", Arial, sans-serif; font-size: 13px; font-weight: 700; fill: #7293a6; letter-spacing: 1px; }}
    .val {{ font-family: "Arial Narrow", "Helvetica Neue", Arial, sans-serif; font-size: 14px; font-weight: 700; letter-spacing: 0.8px; }}
  </style>

  <rect x="1" y="1" width="{w - 2}" height="{h - 2}" fill="#000000" stroke="#3a454d" stroke-width="2"/>
  <rect x="1" y="1" width="{w - 2}" height="40" fill="#0b0e11"/>
  <line x1="1" y1="41" x2="{w - 1}" y2="41" stroke="#3a454d" stroke-width="1.5"/>

  <text x="28" y="30" class="title">STATS</text>
  <text x="115" y="28" class="sub">LOS SANTOS  //  PAUSE MENU</text>

  {"".join(row_svg)}

  <!-- Sharp PS2 Mugshot Frame -->
  <rect x="742" y="52" width="122" height="122" fill="#000000" stroke="#b4cbe0" stroke-width="2"/>
  <image href="data:image/jpeg;base64,{b64}" x="745" y="55" width="116" height="116" preserveAspectRatio="xMidYMid slice"/>
</svg>
"""


def build_stats_svg(stats: dict) -> str:
    w, h = 900, 108
    cash = f'${stats["contributions"]:08d}'
    wanted_count = min(6, max(1, stats["best_streak"]))
    stars_svg = []
    for i in range(6):
        sx = 296 + i * 28
        fill = "#e8c67a" if i < wanted_count else "#1c1c1c"
        stroke = "#000000" if i < wanted_count else "#333333"
        stars_svg.append(
            f'<polygon points="{sx},26 {sx+4},34 {sx+13},35 {sx+6},41 {sx+8},50 {sx},45 {sx-8},50 {sx-6},41 {sx-13},35 {sx-4},34" fill="{fill}" stroke="{stroke}" stroke-width="1.2"/>'
        )

    def gta_bar(x: int, y: int, label: str, val: str, pct: float, fg: str, bg: str) -> str:
        bw = 165
        fill_w = max(12, int(bw * min(1.0, pct)))
        return (
            f'<text x="{x}" y="{y}" fill="#b4cbe0" font-family="Arial Narrow, Helvetica, sans-serif" font-size="11.5" font-weight="700" letter-spacing="1">{label}  {val}</text>'
            f'<rect x="{x}" y="{y + 6}" width="{bw}" height="12" fill="{bg}" stroke="#000000" stroke-width="2"/>'
            f'<rect x="{x + 2}" y="{y + 8}" width="{fill_w - 4}" height="8" fill="{fg}"/>'
        )

    bars = (
        gta_bar(498, 34, "HEALTH (REPOS)", str(stats["repos"]), stats["repos"] / 10.0, "#b82626", "#421111")
        + gta_bar(695, 34, "ARMOR (STARS)", str(stats["stars"]), max(0.1, stats["stars"] / 50.0), "#e5e7eb", "#333333")
        + gta_bar(498, 72, "RESPECT (PRS)", str(stats["prs"]), max(0.1, stats["prs"] / 10.0), "#57a347", "#1a3315")
        + gta_bar(695, 72, "STAMINA (STREAK)", f'{stats["best_streak"]}D', stats["best_streak"] / 30.0, "#e8c67a", "#3d331a")
    )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="GTA San Andreas HUD">
  <rect x="1" y="1" width="{w - 2}" height="{h - 2}" fill="#000000" stroke="#3a454d" stroke-width="2"/>

  <!-- Classic GTA SA Green Cash -->
  <text x="28" y="56" font-family="Impact, 'Arial Black', sans-serif" font-size="40" fill="#4f9442" stroke="#000000" stroke-width="2" letter-spacing="1.5">{cash}</text>
  <text x="30" y="82" font-family="Arial Narrow, Helvetica, sans-serif" font-size="11.5" font-weight="700" fill="#7293a6" letter-spacing="1.2">TOTAL CONTRIBUTIONS</text>

  <!-- 6-Star Wanted Level -->
  {"".join(stars_svg)}
  <text x="283" y="82" font-family="Arial Narrow, Helvetica, sans-serif" font-size="11.5" font-weight="700" fill="#7293a6" letter-spacing="1.2">WANTED LEVEL</text>

  {bars}
</svg>
"""


def build_projects_svg(stars: int) -> str:
    w, h = 900, 190
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="GTA San Andreas Missions">
  <style>
    .hdr {{ font-family: Impact, "Arial Black", sans-serif; font-size: 20px; fill: #c8a86b; letter-spacing: 2px; }}
    .passed {{ font-family: Impact, "Arial Black", sans-serif; font-size: 16px; fill: #e8c67a; letter-spacing: 1px; }}
    .respect {{ font-family: Impact, "Arial Black", sans-serif; font-size: 14px; fill: #ffffff; letter-spacing: 1px; }}
    .title {{ font-family: "Arial Narrow", Helvetica, Arial, sans-serif; font-size: 16px; font-weight: 700; fill: #ffffff; letter-spacing: 0.6px; }}
    .desc {{ font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Helvetica, Arial, sans-serif; font-size: 12.5px; fill: #b4cbe0; }}
    .meta {{ font-family: "Arial Narrow", Helvetica, Arial, sans-serif; font-size: 12px; font-weight: 700; fill: #7293a6; letter-spacing: 0.8px; }}
  </style>

  <rect x="1" y="1" width="{w - 2}" height="{h - 2}" fill="#000000" stroke="#3a454d" stroke-width="2"/>
  <rect x="1" y="1" width="{w - 2}" height="38" fill="#0b0e11"/>
  <line x1="1" y1="39" x2="{w - 1}" y2="39" stroke="#3a454d" stroke-width="1.5"/>
  <text x="28" y="28" class="hdr">MISSIONS</text>

  <!-- Mission 1 -->
  <rect x="24" y="54" width="416" height="118" fill="#090c0f" stroke="#3a454d" stroke-width="1.5"/>
  <text x="40" y="78" class="passed">MISSION PASSED!</text>
  <text x="296" y="78" class="respect">RESPECT +</text>
  <text x="40" y="104" class="title">b2b-ai-outreach-engine (sheetmail)</text>
  <text x="40" y="126" class="desc">Serverless $0/mo AI email &amp; follow-up engine</text>
  <text x="40" y="143" class="desc">inside Google Sheets, Gmail, Telegram &amp; Gemini.</text>
  <text x="40" y="162" class="meta">JAVASCRIPT  ·  MIT  ·  STARS: {stars}</text>

  <!-- Mission 2 -->
  <rect x="460" y="54" width="416" height="118" fill="#090c0f" stroke="#3a454d" stroke-width="1.5"/>
  <text x="476" y="78" class="passed" fill="#7293a6">CURRENT OBJECTIVE</text>
  <text x="748" y="78" class="respect" fill="#4f9442">ACTIVE</text>
  <text x="476" y="104" class="title">zaneabdin</text>
  <text x="476" y="126" class="desc">Rainy Los Santos GTA San Andreas GitHub profile</text>
  <text x="476" y="143" class="desc">auto-updated daily via GitHub Actions.</text>
  <text x="476" y="162" class="meta">PYTHON  ·  AUTO-SYNC</text>
</svg>
"""


def build_activity_svg(stats: dict) -> str:
    w, h = 900, 195
    weeks = stats["weeks_26"]
    cells = []
    gx0, gy0 = 28, 56
    step = 18
    for wi, week in enumerate(weeks):
        for di, day in enumerate(week["contributionDays"]):
            cnt = day["contributionCount"]
            if cnt == 0:
                fill = "#11161b"
            elif cnt == 1:
                fill = "#24471e"
            elif cnt <= 3:
                fill = "#36682c"
            elif cnt <= 6:
                fill = "#4f9442"
            else:
                fill = "#6bc45b"
            cells.append(
                f'<rect x="{gx0 + wi * step}" y="{gy0 + di * step}" width="14" height="14" fill="{fill}" stroke="#000000" stroke-width="1"/>'
            )

    rx = 550
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="Los Santos Radar Activity">
  <style>
    .hdr {{ font-family: Impact, "Arial Black", sans-serif; font-size: 20px; fill: #c8a86b; letter-spacing: 2px; }}
    .lbl {{ font-family: "Arial Narrow", Helvetica, Arial, sans-serif; font-size: 12px; font-weight: 700; fill: #7293a6; letter-spacing: 1.2px; }}
    .val {{ font-family: Impact, "Arial Black", sans-serif; font-size: 20px; fill: #ffffff; letter-spacing: 1px; }}
  </style>

  <rect x="1" y="1" width="{w - 2}" height="{h - 2}" fill="#000000" stroke="#3a454d" stroke-width="2"/>
  <rect x="1" y="1" width="{w - 2}" height="38" fill="#0b0e11"/>
  <line x1="1" y1="39" x2="{w - 1}" y2="39" stroke="#3a454d" stroke-width="1.5"/>
  <text x="28" y="28" class="hdr">RADAR  //  GROVE STREET</text>

  <!-- GTA SA North Blip -->
  <rect x="854" y="10" width="20" height="20" fill="#000000" stroke="#ffffff" stroke-width="1.5"/>
  <text x="864" y="25" text-anchor="middle" fill="#ffffff" font-family="Arial Black, sans-serif" font-size="12">N</text>

  {"".join(cells)}

  <text x="{rx}" y="74" class="lbl">CURRENT STREAK</text>
  <text x="{rx}" y="97" class="val">{stats["current_streak"]} DAY{"S" if stats["current_streak"] != 1 else ""}</text>

  <text x="{rx}" y="126" class="lbl">BEST STREAK</text>
  <text x="{rx}" y="149" class="val">{stats["best_streak"]} DAY{"S" if stats["best_streak"] != 1 else ""}</text>

  <text x="{rx}" y="176" class="lbl">THIS YEAR</text>
  <text x="{rx + 120}" y="176" class="val" fill="#4f9442">{stats["contributions"]}</text>
</svg>
"""


def main() -> None:
    stats_path = sys.argv[1]
    avatar_jpg = sys.argv[2]
    with open(stats_path, "r", encoding="utf-8") as f:
        stats_json = json.load(f)
    stats = compute_stats(stats_json)

    outputs = {
        "sa-about.svg": build_about_svg(stats, avatar_jpg),
        "sa-stats.svg": build_stats_svg(stats),
        "sa-projects.svg": build_projects_svg(stats["stars"]),
        "sa-activity.svg": build_activity_svg(stats),
    }
    for name, content in outputs.items():
        with open(os.path.join(ASSETS_DIR, name), "w", encoding="utf-8") as f:
            f.write(content)
    print("Generated authentic GTA SA Pause Menu & HUD SVGs")


if __name__ == "__main__":
    main()
