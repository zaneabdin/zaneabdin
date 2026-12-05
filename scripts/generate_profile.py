#!/usr/bin/env python3
"""Generate GTA San Andreas HUD & Pause-Menu SVG cards for zaneabdin's GitHub profile."""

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
    w, h = 900, 168
    with open(avatar_jpg_path, "rb") as f:
        b64 = base64.b64encode(f.read()).decode("ascii")

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="Player Info - Zane Abdin">
  <style>
    .hdr {{ font-family: "Arial Black", Impact, system-ui, sans-serif; font-size: 13px; fill: #f0b429; letter-spacing: 1.5px; }}
    .name {{ font-family: Impact, "Arial Black", system-ui, sans-serif; font-size: 28px; fill: #ffffff; letter-spacing: 0.8px; }}
    .bio {{ font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Helvetica, Arial, sans-serif; font-size: 14px; fill: #d1d5db; }}
    .meta {{ font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace; font-size: 12.5px; fill: #4e9a51; font-weight: 700; }}
  </style>

  <rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="10" fill="#0a0a0a" stroke="#262626"/>
  <text x="32" y="36" class="hdr">PLAYER INFO // LOS SANTOS</text>
  <text x="32" y="72" class="name">ZANE ABDIN</text>
  <text x="32" y="99" class="bio">Creative Director &amp; Product Designer | Founder @ or/bit. | Media @ gloopmeme</text>
  <text x="32" y="121" class="bio">Current Mission: b2b-ai-outreach-engine (sheetmail)</text>
  <text x="32" y="146" class="meta">RESPECT +  ·  {stats["followers"]} FOLLOWERS  ·  {stats["repos"]} REPOS  ·  ★ {stats["stars"]} STARS</text>

  <!-- PS2 GTA SA Luffy Portrait -->
  <rect x="748" y="20" width="128" height="128" rx="6" fill="#141414" stroke="#f0b429" stroke-width="2.5"/>
  <image href="data:image/jpeg;base64,{b64}" x="752" y="24" width="120" height="120" preserveAspectRatio="xMidYMid slice"/>
</svg>
"""


def build_stats_svg(stats: dict) -> str:
    w, h = 900, 98
    cash = f'${stats["contributions"]:08d}'
    wanted_count = min(5, max(1, stats["best_streak"]))
    stars_svg = []
    for i in range(5):
        sx = 290 + i * 28
        fill = "#f0b429" if i < wanted_count else "#262626"
        stars_svg.append(
            f'<polygon points="{sx},26 {sx+4},34 {sx+13},35 {sx+6},41 {sx+8},50 {sx},45 {sx-8},50 {sx-6},41 {sx-13},35 {sx-4},34" fill="{fill}"/>'
        )

    def bar(x: int, y: int, label: str, val: str, pct: float, color: str) -> str:
        bw = 170
        fill_w = max(14, int(bw * min(1.0, pct)))
        return (
            f'<text x="{x}" y="{y}" fill="#9ca3af" font-family="ui-monospace, SFMono-Regular, Menlo, monospace" font-size="11" font-weight="700">{label}: {val}</text>'
            f'<rect x="{x}" y="{y + 6}" width="{bw}" height="10" fill="#1f2937" stroke="#000" stroke-width="1"/>'
            f'<rect x="{x + 1}" y="{y + 7}" width="{fill_w}" height="8" fill="{color}"/>'
        )

    bars = (
        bar(485, 34, "REPOS", str(stats["repos"]), stats["repos"] / 10.0, "#4e9a51")
        + bar(685, 34, "STARS", str(stats["stars"]), max(0.08, stats["stars"] / 50.0), "#e5e7eb")
        + bar(485, 68, "PULL REQS", str(stats["prs"]), max(0.08, stats["prs"] / 10.0), "#f0b429")
        + bar(685, 68, "STREAK", f'{stats["best_streak"]}D', stats["best_streak"] / 30.0, "#38bdf8")
    )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="GTA San Andreas HUD Stats">
  <rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="10" fill="#0a0a0a" stroke="#262626"/>

  <!-- GTA SA Green Cash Counter -->
  <text x="32" y="54" font-family="Impact, 'Arial Black', system-ui, sans-serif" font-size="36" fill="#4e9a51" stroke="#000000" stroke-width="1.5" letter-spacing="1.5">{cash}</text>
  <text x="34" y="76" font-family="ui-monospace, SFMono-Regular, Menlo, monospace" font-size="11" fill="#9ca3af" letter-spacing="1">CONTRIBUTIONS EARNED</text>

  <!-- Wanted Level -->
  {"".join(stars_svg)}
  <text x="278" y="76" font-family="ui-monospace, SFMono-Regular, Menlo, monospace" font-size="11" fill="#9ca3af" letter-spacing="1">WANTED LEVEL (STREAK)</text>

  <!-- Health / Armor / Respect Bars -->
  {bars}
</svg>
"""


def build_projects_svg(stars: int) -> str:
    w, h = 900, 195
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="GTA San Andreas Missions">
  <style>
    .hdr {{ font-family: Impact, "Arial Black", system-ui, sans-serif; font-size: 16px; fill: #f0b429; letter-spacing: 1.5px; }}
    .tag {{ font-family: ui-monospace, SFMono-Regular, Menlo, monospace; font-size: 11px; font-weight: 700; fill: #4e9a51; }}
    .title {{ font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Helvetica, Arial, sans-serif; font-size: 16px; font-weight: 700; fill: #ffffff; }}
    .desc {{ font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Helvetica, Arial, sans-serif; font-size: 12.5px; fill: #9ca3af; }}
    .meta {{ font-family: ui-monospace, SFMono-Regular, Menlo, monospace; font-size: 12px; fill: #d1d5db; }}
  </style>

  <text x="6" y="24" class="hdr">ACTIVE MISSIONS // GROVE STREET</text>
  <line x1="278" y1="18" x2="{w - 6}" y2="18" stroke="#262626" stroke-dasharray="4 4"/>

  <!-- Mission 1 -->
  <rect x="16" y="42" width="426" height="136" rx="10" fill="#0a0a0a" stroke="#262626"/>
  <rect x="16" y="42" width="6" height="136" rx="3" fill="#4e9a51"/>
  <text x="38" y="68" class="tag">MISSION PASSED!  ·  RESPECT +</text>
  <text x="38" y="94" class="title">b2b-ai-outreach-engine (sheetmail)</text>
  <text x="38" y="118" class="desc">Serverless $0/mo AI email &amp; follow-up engine</text>
  <text x="38" y="135" class="desc">inside Google Sheets, Gmail, Telegram &amp; Gemini.</text>
  <text x="38" y="162" class="meta">★ {stars}</text>
  <rect x="308" y="151" width="11" height="11" rx="2" fill="#f1e05a"/>
  <text x="325" y="162" class="meta">JavaScript</text>

  <!-- Mission 2 -->
  <rect x="458" y="42" width="426" height="136" rx="10" fill="#0a0a0a" stroke="#262626"/>
  <rect x="458" y="42" width="6" height="136" rx="3" fill="#f0b429"/>
  <text x="480" y="68" class="tag" fill="#f0b429">SIDE MISSION  ·  AUTO-UPDATED</text>
  <text x="480" y="94" class="title">zaneabdin</text>
  <text x="480" y="118" class="desc">Rainy Los Santos GTA San Andreas GitHub profile</text>
  <text x="480" y="135" class="desc">powered by Python + GitHub Actions.</text>
  <text x="480" y="162" class="meta">★ 0</text>
  <circle cx="776" cy="157" r="5" fill="#3572a5"/>
  <text x="788" y="162" class="meta">Python</text>
</svg>
"""


def build_activity_svg(stats: dict) -> str:
    w, h = 900, 205
    weeks = stats["weeks_26"]
    cells = []
    gx0, gy0 = 32, 62
    step = 18
    for wi, week in enumerate(weeks):
        for di, day in enumerate(week["contributionDays"]):
            cnt = day["contributionCount"]
            if cnt == 0:
                fill = "#141414"
            elif cnt == 1:
                fill = "#1f4d24"
            elif cnt <= 3:
                fill = "#2f7535"
            elif cnt <= 6:
                fill = "#4e9a51"
            else:
                fill = "#65c768"
            cells.append(
                f'<rect x="{gx0 + wi * step}" y="{gy0 + di * step}" width="14" height="14" rx="2" fill="{fill}" stroke="#262626" stroke-width="0.6"/>'
            )

    rx = 560
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="Los Santos Radar Activity">
  <style>
    .hdr {{ font-family: Impact, "Arial Black", system-ui, sans-serif; font-size: 15px; fill: #4e9a51; letter-spacing: 1.5px; }}
    .lbl {{ font-family: ui-monospace, SFMono-Regular, Menlo, monospace; font-size: 11px; fill: #9ca3af; letter-spacing: 0.8px; }}
    .val {{ font-family: Impact, "Arial Black", system-ui, sans-serif; font-size: 18px; fill: #ffffff; letter-spacing: 0.6px; }}
  </style>

  <rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="10" fill="#0a0a0a" stroke="#262626"/>
  <text x="32" y="38" class="hdr">LOS SANTOS RADAR // ACTIVITY</text>
  {"".join(cells)}

  <text x="{rx}" y="70" class="lbl">CURRENT STREAK</text>
  <text x="{rx}" y="92" class="val">{stats["current_streak"]} DAY{"S" if stats["current_streak"] != 1 else ""}</text>

  <text x="{rx}" y="122" class="lbl">BEST STREAK</text>
  <text x="{rx}" y="144" class="val">{stats["best_streak"]} DAY{"S" if stats["best_streak"] != 1 else ""}</text>

  <text x="{rx}" y="172" class="lbl">THIS YEAR</text>
  <text x="{rx}" y="192" class="val">{stats["contributions"]} CONTRIBUTIONS</text>
</svg>
"""


def main() -> None:
    stats_path = sys.argv[1]
    avatar_jpg = sys.argv[2]
    with open(stats_path, "r", encoding="utf-8") as f:
        stats_json = json.load(f)
    stats = compute_stats(stats_json)

    outputs = {
        "gta-about.svg": build_about_svg(stats, avatar_jpg),
        "gta-stats.svg": build_stats_svg(stats),
        "gta-projects.svg": build_projects_svg(stats["stars"]),
        "gta-activity.svg": build_activity_svg(stats),
    }
    for name, content in outputs.items():
        with open(os.path.join(ASSETS_DIR, name), "w", encoding="utf-8") as f:
            f.write(content)
    print("Generated all 4 GTA SA HUD SVGs")


if __name__ == "__main__":
    main()
