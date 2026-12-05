#!/usr/bin/env python3
"""Generate Pixel Studio SVG cards for zaneabdin's GitHub profile README."""

from datetime import datetime, timezone
import html
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASSETS_DIR = os.path.join(ROOT, "assets")
os.makedirs(ASSETS_DIR, exist_ok=True)

# 5x7 pixel font for crisp retro headers/digits
PIXEL_FONT = {
    "0": ["01110", "10001", "10011", "10101", "11001", "10001", "01110"],
    "1": ["00100", "01100", "00100", "00100", "00100", "00100", "01110"],
    "2": ["01110", "10001", "00001", "00110", "01000", "10000", "11111"],
    "3": ["11110", "00001", "00001", "01110", "00001", "00001", "11110"],
    "4": ["00010", "00110", "01010", "10010", "11111", "00010", "00010"],
    "5": ["11111", "10000", "11110", "00001", "00001", "10001", "01110"],
    "6": ["01110", "10000", "11110", "10001", "10001", "10001", "01110"],
    "7": ["11111", "00001", "00010", "00100", "01000", "01000", "01000"],
    "8": ["01110", "10001", "10001", "01110", "10001", "10001", "01110"],
    "9": ["01110", "10001", "10001", "01111", "00001", "00001", "01110"],
    "A": ["01110", "10001", "10001", "11111", "10001", "10001", "10001"],
    "B": ["11110", "10001", "10001", "11110", "10001", "10001", "11110"],
    "C": ["01110", "10001", "10000", "10000", "10000", "10001", "01110"],
    "D": ["11100", "10010", "10001", "10001", "10001", "10010", "11100"],
    "E": ["11111", "10000", "10000", "11110", "10000", "10000", "11111"],
    "I": ["01110", "00100", "00100", "00100", "00100", "00100", "01110"],
    "N": ["10001", "11001", "10101", "10011", "10001", "10001", "10001"],
    "Z": ["11111", "00001", "00010", "00100", "01000", "10000", "11111"],
    " ": ["00000", "00000", "00000", "00000", "00000", "00000", "00000"],
}


def render_pixel_text(text: str, x: float, y: float, size: float, color: str) -> str:
    rects = []
    cx = x
    for ch in text.upper():
        glyph = PIXEL_FONT.get(ch, PIXEL_FONT[" "])
        for r, row in enumerate(glyph):
            for c, bit in enumerate(row):
                if bit == "1":
                    rects.append(
                        f'<rect x="{cx + c * size:.1f}" y="{y + r * size:.1f}" width="{size:.1f}" height="{size:.1f}" fill="{color}"/>'
                    )
        cx += 6 * size
    return "".join(rects)


def read_ppm_pixels(ppm_path: str) -> tuple[int, int, list[tuple[int, int, int]]]:
    with open(ppm_path, "rb") as f:
        data = f.read()
    tokens = []
    idx = 0
    n = len(data)
    while len(tokens) < 4 and idx < n:
        while idx < n and data[idx] in b" \t\r\n":
            idx += 1
        if idx < n and data[idx] == ord("#"):
            while idx < n and data[idx] != ord("\n"):
                idx += 1
            continue
        start = idx
        while idx < n and data[idx] not in b" \t\r\n":
            idx += 1
        tokens.append(data[start:idx].decode("ascii"))
    idx += 1
    w, h = int(tokens[1]), int(tokens[2])
    raw = data[idx : idx + w * h * 3]
    pixels = [(raw[i], raw[i + 1], raw[i + 2]) for i in range(0, len(raw), 3)]
    return w, h, pixels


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

    # Last 26 weeks for activity heatmap
    weeks_26 = cal["weeks"][-26:]

    return {
        "repos": repos,
        "stars": stars,
        "followers": followers,
        "prs": prs,
        "contributions": contributions,
        "current_streak": current_streak,
        "best_streak": best_streak,
        "weeks_26": weeks_26,
    }


def build_hero_studio_svg() -> str:
    w, h = 900, 410
    # Subtle vertical wallpaper stripes
    stripes = "".join(
        f'<rect x="{x}" y="0" width="22" height="330" fill="#182232"/>'
        for x in range(0, w, 44)
    )
    # Floorboards
    planks = "".join(
        f'<rect x="0" y="{y}" width="{w}" height="2" fill="#2f2013"/>'
        for y in range(330, h, 26)
    )
    plaque_text = render_pixel_text("ZANE ABDIN", 342, 46, 3.5, "#1a2230")

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="Zane Abdin Pixel Studio">
  <style>
    .mono {{ font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace; font-size: 11px; }}
    @keyframes blink {{ 0%, 49% {{ opacity: 1; }} 50%, 100% {{ opacity: 0; }} }}
    @keyframes floatZ {{ 0%, 100% {{ transform: translateY(0px); opacity: 0.7; }} 50% {{ transform: translateY(-5px); opacity: 0.25; }} }}
    @keyframes steam {{ 0%, 100% {{ transform: translateY(0px); opacity: 0.6; }} 50% {{ transform: translateY(-4px); opacity: 0.15; }} }}
    .cursor {{ animation: blink 1s step-end infinite; }}
    .zzz {{ animation: floatZ 2.6s ease-in-out infinite; }}
    .steam {{ animation: steam 2.2s ease-in-out infinite; }}
  </style>

  <defs>
    <clipPath id="winClip">
      <rect x="0" y="0" width="{w}" height="{h}" rx="12"/>
    </clipPath>
    <clipPath id="screenClip">
      <rect x="336" y="108" width="228" height="134"/>
    </clipPath>
  </defs>

  <g clip-path="url(#winClip)">
    <!-- Wall & Stripes -->
    <rect width="{w}" height="330" fill="#131c2b"/>
    {stripes}

    <!-- Wooden Floor -->
    <rect x="0" y="330" width="{w}" height="80" fill="#47311e"/>
    <rect x="0" y="328" width="{w}" height="4" fill="#25190f"/>
    {planks}

    <!-- Left Window -->
    <rect x="52" y="42" width="188" height="146" fill="#2c3545"/>
    <rect x="60" y="50" width="82" height="62" fill="#63b3ff"/>
    <rect x="148" y="50" width="84" height="62" fill="#63b3ff"/>
    <rect x="60" y="118" width="82" height="62" fill="#63b3ff"/>
    <rect x="148" y="118" width="84" height="62" fill="#63b3ff"/>
    <!-- Pixel Sun & Cloud -->
    <rect x="178" y="64" width="26" height="26" fill="#f7c948"/>
    <rect x="174" y="68" width="34" height="18" fill="#f7c948"/>
    <rect x="196" y="66" width="30" height="12" fill="#ffffff"/>
    <rect x="202" y="60" width="18" height="8" fill="#ffffff"/>
    <!-- Window Sill -->
    <rect x="44" y="188" width="204" height="10" fill="#5e3e22"/>

    <!-- Potted Plant -->
    <rect x="164" y="294" width="34" height="34" fill="#8b532f"/>
    <rect x="160" y="288" width="42" height="8" fill="#a2643b"/>
    <rect x="178" y="232" width="6" height="56" fill="#238636"/>
    <rect x="154" y="256" width="24" height="10" fill="#39d353"/>
    <rect x="184" y="242" width="26" height="10" fill="#39d353"/>
    <rect x="162" y="226" width="22" height="10" fill="#39d353"/>

    <!-- Name Plaque -->
    <rect x="316" y="34" width="268" height="48" fill="#1d2636" stroke="#30363d" stroke-width="3"/>
    <rect x="322" y="40" width="256" height="36" fill="#e8dfc8"/>
    {plaque_text}

    <!-- Wall Clock -->
    <circle cx="776" cy="70" r="28" fill="#2c3545"/>
    <circle cx="776" cy="70" r="23" fill="#e8dfc8"/>
    <line x1="776" y1="70" x2="776" y2="55" stroke="#1a2230" stroke-width="3" stroke-linecap="square"/>
    <line x1="776" y1="70" x2="788" y2="63" stroke="#1a2230" stroke-width="3" stroke-linecap="square"/>

    <!-- Bookshelves & Language Books -->
    <rect x="668" y="138" width="164" height="8" fill="#5e3e22"/>
    <rect x="682" y="102" width="14" height="36" fill="#f1e05a"/>
    <rect x="698" y="108" width="12" height="30" fill="#3572a5"/>
    <rect x="712" y="104" width="10" height="34" fill="#89e051"/>
    <rect x="668" y="206" width="164" height="8" fill="#5e3e22"/>
    <rect x="774" y="176" width="14" height="30" fill="#bc8cff"/>
    <rect x="790" y="182" width="12" height="24" fill="#58e6d9"/>

    <!-- Desk -->
    <rect x="278" y="252" width="344" height="12" fill="#6b4827"/>
    <rect x="292" y="264" width="14" height="64" fill="#54381d"/>
    <rect x="594" y="264" width="14" height="64" fill="#54381d"/>

    <!-- Lamp -->
    <polygon points="282,190 326,190 338,246 270,246" fill="#464d59"/>
    <rect x="300" y="246" width="8" height="6" fill="#30363d"/>

    <!-- Monitor & Stand -->
    <rect x="436" y="242" width="28" height="10" fill="#484f58"/>
    <rect x="418" y="248" width="64" height="4" fill="#6e7681"/>
    <rect x="328" y="100" width="244" height="146" rx="4" fill="#2d333b"/>
    <rect x="336" y="108" width="228" height="130" fill="#0d1117"/>
    <g clip-path="url(#screenClip)">
      <text x="344" y="128" fill="#e6edf3" class="mono">$ git log --oneline</text>
      <text x="344" y="148" fill="#e3b341" class="mono">865aeb5 sheetmail: open-source</text>
      <text x="344" y="168" fill="#e6edf3" class="mono">$ git log --oneline</text>
      <text x="344" y="188" fill="#39d353" class="mono">c885b78 zaneabdin: pixel studio</text>
      <text x="344" y="210" fill="#58a6ff" class="mono">$</text>
      <rect x="355" y="200" width="7" height="12" fill="#58a6ff" class="cursor"/>
    </g>

    <!-- Chair -->
    <rect x="432" y="232" width="36" height="44" fill="#2d333b"/>
    <rect x="424" y="276" width="52" height="8" fill="#3a424d"/>
    <rect x="446" y="284" width="8" height="36" fill="#2d333b"/>
    <rect x="432" y="320" width="36" height="6" fill="#2d333b"/>

    <!-- Coffee Mug + Steam -->
    <rect x="556" y="226" width="20" height="26" fill="#e8dfc8"/>
    <rect x="576" y="232" width="6" height="12" fill="#e8dfc8"/>
    <rect x="562" y="214" width="3" height="8" fill="#8b949e" class="steam"/>
    <rect x="569" y="210" width="3" height="10" fill="#8b949e" class="steam"/>

    <!-- Sleeping Orange Pixel Cat -->
    <rect x="712" y="314" width="46" height="14" fill="#d98236"/>
    <rect x="742" y="302" width="20" height="18" fill="#d98236"/>
    <rect x="744" y="296" width="5" height="6" fill="#d98236"/>
    <rect x="755" y="296" width="5" height="6" fill="#d98236"/>
    <rect x="688" y="320" width="24" height="6" fill="#c47129"/>
    <text x="768" y="290" fill="#8b949e" class="mono zzz">z</text>
    <text x="780" y="276" fill="#8b949e" class="mono zzz">Z</text>
  </g>
</svg>
"""


def build_about_svg(stats: dict, ppm_path: str) -> str:
    w, h = 900, 165
    aw, ah, pixels = read_ppm_pixels(ppm_path)
    px_size = 5
    ax0, ay0 = 758, 32
    avatar_rects = []
    for y in range(ah):
        for x in range(aw):
            r, g, b = pixels[y * aw + x]
            avatar_rects.append(
                f'<rect x="{ax0 + x * px_size}" y="{ay0 + y * px_size}" width="{px_size}" height="{px_size}" fill="#{r:02x}{g:02x}{b:02x}"/>'
            )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="About Zane Abdin">
  <style>
    .hdr {{ font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace; font-size: 13px; font-weight: 700; fill: #39d353; letter-spacing: 1px; }}
    .name {{ font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Helvetica, Arial, sans-serif; font-size: 24px; font-weight: 700; fill: #f0f6fc; }}
    .bio {{ font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Helvetica, Arial, sans-serif; font-size: 14px; fill: #c9d1d9; }}
    .meta {{ font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace; font-size: 12.5px; fill: #8b949e; }}
  </style>

  <rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="12" fill="#0d1117" stroke="#30363d"/>
  <text x="32" y="38" class="hdr">&gt; ABOUT</text>
  <text x="32" y="72" class="name">Zane Abdin</text>
  <text x="32" y="99" class="bio">Creative Director &amp; Product Designer | Founder @ or/bit. | Media @ gloopmeme</text>
  <text x="32" y="121" class="bio">Working on b2b-ai-outreach-engine right now.</text>
  <text x="32" y="145" class="meta">{stats["followers"]} followers · {stats["repos"]} repositories · ★ {stats["stars"]} stars</text>

  <!-- Pixelated Avatar Frame -->
  <rect x="{ax0 - 4}" y="{ay0 - 4}" width="{aw * px_size + 8}" height="{ah * px_size + 8}" rx="4" fill="#161b22" stroke="#e6edf3" stroke-width="2"/>
  {"".join(avatar_rects)}
</svg>
"""


def build_stats_svg(stats: dict) -> str:
    w, h = 900, 92
    items = [
        (str(stats["contributions"]), "COMMITS"),
        (str(stats["prs"]), "PULL REQS"),
        (str(stats["stars"]), "STARS"),
        (f'{stats["best_streak"]}D', "BEST STREAK"),
    ]
    blocks = []
    col_w = w / 4
    for i, (val, label) in enumerate(items):
        x0 = i * col_w + 34
        blocks.append(render_pixel_text(val, x0, 22, 3.6, "#f0f6fc"))
        blocks.append(
            f'<text x="{x0}" y="68" fill="#8b949e" font-family="ui-monospace, SFMono-Regular, Menlo, monospace" font-size="11.5" letter-spacing="1.2">{label}</text>'
        )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="GitHub Stats">
  <rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="12" fill="#0d1117" stroke="#30363d"/>
  {"".join(blocks)}
</svg>
"""


def invader_sprite(x0: float, y0: float, s: float, fg: str, bg: str) -> str:
    pattern = [
        "00100000100",
        "00010001000",
        "00111111100",
        "01101110110",
        "11111111111",
        "10111111101",
        "10100000101",
        "00011011000",
    ]
    rects = [f'<rect x="{x0}" y="{y0}" width="{13 * s}" height="{13 * s}" rx="8" fill="{bg}"/>']
    ox = x0 + s
    oy = y0 + 2.5 * s
    for r, row in enumerate(pattern):
        for c, bit in enumerate(row):
            if bit == "1":
                rects.append(
                    f'<rect x="{ox + c * s:.1f}" y="{oy + r * s:.1f}" width="{s:.1f}" height="{s:.1f}" fill="{fg}"/>'
                )
    return "".join(rects)


def build_projects_svg(stars: int) -> str:
    w, h = 900, 195
    sprite1 = invader_sprite(46, 70, 5.8, "#f1e05a", "#3d3312")
    sprite2 = invader_sprite(480, 70, 5.8, "#58a6ff", "#172b45")

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="Projects">
  <style>
    .hdr {{ font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace; font-size: 14px; font-weight: 700; fill: #39d353; letter-spacing: 1px; }}
    .title {{ font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Helvetica, Arial, sans-serif; font-size: 15px; font-weight: 700; fill: #f0f6fc; }}
    .desc {{ font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Helvetica, Arial, sans-serif; font-size: 12.5px; fill: #8b949e; }}
    .meta {{ font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace; font-size: 12px; fill: #8b949e; }}
  </style>

  <text x="6" y="24" class="hdr">&gt; PROJECTS</text>
  <line x1="114" y1="19" x2="{w - 6}" y2="19" stroke="#30363d" stroke-dasharray="3 4"/>

  <!-- Card 1 -->
  <rect x="16" y="44" width="424" height="134" rx="12" fill="#0d1117" stroke="#30363d"/>
  {sprite1}
  <text x="142" y="82" class="title">b2b-ai-outreach-engine</text>
  <text x="142" y="104" class="desc">Serverless AI email &amp; follow-up</text>
  <text x="142" y="121" class="desc">engine in Google Sheets + Telegram.</text>
  <text x="142" y="156" class="meta" fill="#39d353">★ {stars}</text>
  <rect x="318" y="145" width="12" height="12" rx="2" fill="#f1e05a"/>
  <text x="336" y="156" class="meta">JavaScript</text>

  <!-- Card 2 -->
  <rect x="456" y="44" width="428" height="134" rx="12" fill="#0d1117" stroke="#30363d"/>
  {sprite2}
  <text x="582" y="82" class="title">zaneabdin</text>
  <text x="582" y="104" class="desc">Self-updating Pixel Studio profile</text>
  <text x="582" y="121" class="desc">built with Python + GitHub Actions.</text>
  <text x="582" y="156" class="meta" fill="#39d353">★ 0</text>
  <circle cx="776" cy="151" r="5" fill="#3572a5"/>
  <text x="788" y="156" class="meta">Python</text>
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
                fill = "#161b22"
            elif cnt == 1:
                fill = "#0e4429"
            elif cnt <= 3:
                fill = "#006d32"
            elif cnt <= 6:
                fill = "#26a641"
            else:
                fill = "#39d353"
            cells.append(
                f'<rect x="{gx0 + wi * step}" y="{gy0 + di * step}" width="14" height="14" rx="3" fill="{fill}" stroke="#21262d" stroke-width="0.6"/>'
            )

    rx = 560
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="Contribution Activity">
  <style>
    .hdr {{ font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace; font-size: 13px; font-weight: 700; fill: #39d353; letter-spacing: 1px; }}
    .lbl {{ font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace; font-size: 11px; fill: #8b949e; letter-spacing: 0.8px; }}
    .val {{ font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Helvetica, Arial, sans-serif; font-size: 16px; font-weight: 700; fill: #f0f6fc; }}
  </style>

  <rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="12" fill="#0d1117" stroke="#30363d"/>
  <text x="32" y="38" class="hdr">&gt; ACTIVITY</text>
  {"".join(cells)}

  <text x="{rx}" y="70" class="lbl">CURRENT STREAK</text>
  <text x="{rx}" y="90" class="val">{stats["current_streak"]} day{"s" if stats["current_streak"] != 1 else ""}</text>

  <text x="{rx}" y="118" class="lbl">BEST STREAK</text>
  <text x="{rx}" y="138" class="val">{stats["best_streak"]} day{"s" if stats["best_streak"] != 1 else ""}</text>

  <text x="{rx}" y="164" class="lbl">THIS YEAR</text>
  <text x="{rx}" y="182" class="val">{stats["contributions"]}</text>
</svg>
"""


def main() -> None:
    stats_path = sys.argv[1]
    ppm_path = sys.argv[2]
    with open(stats_path, "r", encoding="utf-8") as f:
        stats_json = json.load(f)
    stats = compute_stats(stats_json)

    outputs = {
        "hero-studio.svg": build_hero_studio_svg(),
        "about.svg": build_about_svg(stats, ppm_path),
        "stats.svg": build_stats_svg(stats),
        "projects.svg": build_projects_svg(stats["stars"]),
        "activity.svg": build_activity_svg(stats),
    }
    for name, content in outputs.items():
        with open(os.path.join(ASSETS_DIR, name), "w", encoding="utf-8") as f:
            f.write(content)
    print("Generated all 5 Pixel Studio SVGs")


if __name__ == "__main__":
    main()
