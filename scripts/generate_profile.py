#!/usr/bin/env python3
"""Generate Neofetch and Projects SVG cards for zaneabdin's GitHub profile README."""

from datetime import datetime, timezone
import html
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASSETS_DIR = os.path.join(ROOT, "assets")
os.makedirs(ASSETS_DIR, exist_ok=True)


def read_pgm_ascii(pgm_path: str) -> list[list[tuple[str, str]]]:
    """Read a binary P5 PGM file and return colored ASCII character rows."""
    with open(pgm_path, "rb") as f:
        data = f.read()

    # Parse P5 header: magic, width height, maxval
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
    # Single whitespace byte after maxval
    idx += 1
    width, height = int(tokens[1]), int(tokens[2])
    pixels = data[idx : idx + width * height]

    ramp = " .,:;i1tfLCG08@"
    rows = []
    for y in range(height):
        row = []
        for x in range(width):
            val = pixels[y * width + x]
            ch = ramp[min(len(ramp) - 1, val * len(ramp) // 256)]
            if val < 35:
                color = "#1f3a2e"
            elif val < 85:
                color = "#238636"
            elif val < 140:
                color = "#2ea043"
            elif val < 195:
                color = "#39d353"
            else:
                color = "#58e6d9"
            row.append((ch, color))
        rows.append(row)
    return rows


def compute_stats(stats_json: dict) -> dict:
    user = stats_json["data"]["user"]
    created = datetime.fromisoformat(user["createdAt"].replace("Z", "+00:00"))
    now = datetime.now(timezone.utc)
    months_total = (now.year - created.year) * 12 + (now.month - created.month)
    if now.day < created.day:
        months_total -= 1
    years, months = divmod(max(0, months_total), 12)
    uptime = f"{years} years, {months} months on GitHub"

    repos = user["repositories"]["totalCount"]
    stars = sum(n["stargazerCount"] for n in user["repositories"]["nodes"])
    followers = user["followers"]["totalCount"]
    following = user["following"]["totalCount"]
    cal = user["contributionsCollection"]["contributionCalendar"]
    contributions = cal["totalContributions"]

    days = [d for w in cal["weeks"] for d in w["contributionDays"]]
    active_days = sum(1 for d in days if d["contributionCount"] > 0)

    best_streak = 0
    cur = 0
    today_str = now.strftime("%Y-%m-%d")
    for d in days:
        if d["date"] > today_str:
            continue
        if d["contributionCount"] > 0:
            cur += 1
            best_streak = max(best_streak, cur)
        else:
            cur = 0

    # Current streak up to today or yesterday
    non_future = [d for d in days if d["date"] <= today_str]
    current_streak = 0
    if non_future:
        idx = len(non_future) - 1
        if non_future[idx]["contributionCount"] == 0 and idx > 0:
            idx -= 1
        while idx >= 0 and non_future[idx]["contributionCount"] > 0:
            current_streak += 1
            idx -= 1

    return {
        "uptime": uptime,
        "repos": repos,
        "stars": stars,
        "followers": followers,
        "following": following,
        "contributions": contributions,
        "active_days": active_days,
        "current_streak": f"{current_streak}d",
        "best_streak": f"{best_streak}d",
    }


def dot_line(label: str, value: str, total_width: int = 46) -> tuple[str, str, str]:
    """Return (label_part, dots, value_part) aligned to total_width."""
    prefix = f". {label}: "
    dots_len = max(2, total_width - len(prefix) - len(value) - 1)
    return prefix, "." * dots_len + " ", value


def pair_stat_line(
    l1: str, v1: str, l2: str, v2: str, half_width: int = 21
) -> tuple[str, str, str, str, str, str]:
    p1 = f". {l1}: "
    d1 = "." * max(2, half_width - len(p1) - len(v1) - 1) + " "
    p2 = f" | {l2}: "
    d2 = "." * max(2, (half_width + 3) - (len(p2) - 3) - len(v2) - 1) + " "
    return p1, d1, v1, p2, d2, v2


def build_neofetch_svg(ascii_rows: list[list[tuple[str, str]]], stats: dict) -> str:
    w, h = 900, 560
    left_x = 34
    right_x = 395
    start_y = 104
    line_h = 15.5

    # Render ASCII portrait lines
    ascii_svg_lines = []
    for r_idx, row in enumerate(ascii_rows):
        y = start_y + r_idx * line_h
        # Group consecutive chars with same color to keep SVG compact
        spans = []
        cur_color = None
        cur_text = []
        for ch, col in row:
            if col != cur_color:
                if cur_text:
                    spans.append(
                        f'<tspan fill="{cur_color}">{html.escape("".join(cur_text))}</tspan>'
                    )
                cur_color = col
                cur_text = [ch]
            else:
                cur_text.append(ch)
        if cur_text:
            spans.append(
                f'<tspan fill="{cur_color}">{html.escape("".join(cur_text))}</tspan>'
            )
        ascii_svg_lines.append(
            f'<text x="{left_x}" y="{y:.1f}" xml:space="preserve">{"".join(spans)}</text>'
        )

    # Render right-hand neofetch info lines
    info_lines = []
    iy = start_y
    step = 18.5

    def add_kv(label: str, value: str, val_color: str = "#e6edf3") -> None:
        nonlocal iy
        p, d, v = dot_line(label, value, total_width=45)
        info_lines.append(
            f'<text x="{right_x}" y="{iy:.1f}" xml:space="preserve">'
            f'<tspan fill="#39d353">{html.escape(p)}</tspan>'
            f'<tspan fill="#30363d">{html.escape(d)}</tspan>'
            f'<tspan fill="{val_color}">{html.escape(v)}</tspan>'
            f"</text>"
        )
        iy += step

    def add_section(title: str) -> None:
        nonlocal iy
        iy += 6
        info_lines.append(
            f'<text x="{right_x}" y="{iy:.1f}" fill="#58a6ff" font-weight="700" xml:space="preserve">— {html.escape(title)} —</text>'
        )
        iy += step

    info_lines.append(
        f'<text x="{right_x}" y="{iy:.1f}" font-weight="700" xml:space="preserve">'
        f'<tspan fill="#39d353">zaneabdin</tspan><tspan fill="#8b949e">@</tspan><tspan fill="#58a6ff">github</tspan></text>'
    )
    iy += 15
    info_lines.append(
        f'<text x="{right_x}" y="{iy:.1f}" fill="#30363d" xml:space="preserve">----------------</text>'
    )
    iy += step

    add_kv("Name", "Zane Abdin")
    add_kv("Role", "Creative Director &amp; Product Designer".replace("&amp;", "&"))
    add_kv("Uptime", stats["uptime"])
    add_kv("Languages", "JavaScript, Google Apps Script", "#7ee787")

    add_section("About")
    info_lines.append(
        f'<text x="{right_x}" y="{iy:.1f}" fill="#c9d1d9" xml:space="preserve">Creative Director &amp; Product Designer</text>'
    )
    iy += step
    info_lines.append(
        f'<text x="{right_x}" y="{iy:.1f}" fill="#c9d1d9" xml:space="preserve">Building software @ <tspan fill="#58e6d9">or/bit.</tspan> &amp; media @ <tspan fill="#58e6d9">gloopmeme</tspan></text>'
    )
    iy += step

    add_section("Contact")
    add_kv("GitHub", "github.com/zaneabdin", "#58a6ff")
    add_kv("X", "x.com/zaneabdin", "#58a6ff")
    add_kv("LinkedIn", "linkedin.com/in/zaneabdin", "#58a6ff")

    add_section("GitHub Stats")
    stat_pairs = [
        ("Repos", str(stats["repos"]), "Stars", str(stats["stars"])),
        ("Followers", str(stats["followers"]), "Following", str(stats["following"])),
        ("Contributions", str(stats["contributions"]), "Active days", str(stats["active_days"])),
        ("Streak", stats["current_streak"], "Best streak", stats["best_streak"]),
    ]
    for l1, v1, l2, v2 in stat_pairs:
        p1, d1, val1, p2, d2, val2 = pair_stat_line(l1, v1, l2, v2, half_width=20)
        info_lines.append(
            f'<text x="{right_x}" y="{iy:.1f}" xml:space="preserve">'
            f'<tspan fill="#39d353">{html.escape(p1)}</tspan>'
            f'<tspan fill="#30363d">{html.escape(d1)}</tspan>'
            f'<tspan fill="#e6edf3" font-weight="600">{html.escape(val1)}</tspan>'
            f'<tspan fill="#39d353">{html.escape(p2)}</tspan>'
            f'<tspan fill="#30363d">{html.escape(d2)}</tspan>'
            f'<tspan fill="#e6edf3" font-weight="600">{html.escape(val2)}</tspan>'
            f"</text>"
        )
        iy += step

    # Color palette swatches bar like classic neofetch
    swatch_y = iy + 6
    palette1 = ["#21262d", "#ff5f56", "#39d353", "#e3b341", "#58a6ff", "#bc8cff", "#58e6d9", "#e6edf3"]
    swatches = []
    for i, c in enumerate(palette1):
        swatches.append(f'<rect x="{right_x + i * 24}" y="{swatch_y:.1f}" width="24" height="12" fill="{c}"/>')

    prompt_y = h - 26
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="zaneabdin neofetch terminal">
  <style>
    text {{
      font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, "Liberation Mono", "Courier New", monospace;
      font-size: 12.2px;
    }}
    .title {{ font-size: 12px; fill: #8b949e; }}
    .ascii text {{ font-size: 12px; letter-spacing: 0.4px; }}
    @keyframes blink {{
      0%, 49% {{ opacity: 1; }}
      50%, 100% {{ opacity: 0; }}
    }}
    .cursor {{ animation: blink 1.1s step-end infinite; }}
  </style>

  <!-- Terminal Window -->
  <rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="12" fill="#0d1117" stroke="#30363d"/>
  <path d="M1 12.5 A11.5 11.5 0 0 1 12.5 1 H{w - 12.5} A11.5 11.5 0 0 1 {w - 1} 12.5 V38 H1 Z" fill="#161b22"/>
  <line x1="1" y1="38" x2="{w - 1}" y2="38" stroke="#30363d"/>

  <!-- Traffic Lights -->
  <circle cx="22" cy="19" r="6" fill="#ff5f56"/>
  <circle cx="42" cy="19" r="6" fill="#ffbd2e"/>
  <circle cx="62" cy="19" r="6" fill="#27c93f"/>
  <text x="{w // 2}" y="23" text-anchor="middle" class="title">zaneabdin@github — neofetch</text>

  <!-- Command Prompt -->
  <text x="{left_x}" y="70" xml:space="preserve"><tspan fill="#39d353" font-weight="700">zaneabdin@github</tspan><tspan fill="#8b949e">:</tspan><tspan fill="#58a6ff" font-weight="700">~</tspan><tspan fill="#8b949e">$ </tspan><tspan fill="#e6edf3">neofetch</tspan></text>

  <!-- ASCII Portrait -->
  <g class="ascii">
    {"".join(ascii_svg_lines)}
  </g>

  <!-- System Info -->
  <g>
    {"".join(info_lines)}
    {"".join(swatches)}
  </g>

  <!-- Bottom Prompt -->
  <text x="{left_x}" y="{prompt_y}" xml:space="preserve"><tspan fill="#39d353" font-weight="700">zaneabdin@github</tspan><tspan fill="#8b949e">:</tspan><tspan fill="#58a6ff" font-weight="700">~</tspan><tspan fill="#8b949e">$ </tspan></text>
  <rect x="{left_x + 156}" y="{prompt_y - 12}" width="8" height="15" fill="#58a6ff" class="cursor"/>
</svg>
"""


def build_projects_svg(stars: int) -> str:
    w, h = 900, 210
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="zaneabdin featured projects">
  <style>
    text {{
      font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, "Liberation Mono", "Courier New", monospace;
      font-size: 12px;
    }}
    .title {{ font-size: 12px; fill: #8b949e; }}
    .card-title {{ font-size: 13px; font-weight: 700; fill: #58a6ff; }}
    .card-desc {{ font-size: 11px; fill: #8b949e; }}
    .card-meta {{ font-size: 10.5px; fill: #c9d1d9; }}
  </style>

  <!-- Terminal Window -->
  <rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="12" fill="#0d1117" stroke="#30363d"/>
  <path d="M1 12.5 A11.5 11.5 0 0 1 12.5 1 H{w - 12.5} A11.5 11.5 0 0 1 {w - 1} 12.5 V38 H1 Z" fill="#161b22"/>
  <line x1="1" y1="38" x2="{w - 1}" y2="38" stroke="#30363d"/>

  <circle cx="22" cy="19" r="6" fill="#ff5f56"/>
  <circle cx="42" cy="19" r="6" fill="#ffbd2e"/>
  <circle cx="62" cy="19" r="6" fill="#27c93f"/>
  <text x="{w // 2}" y="23" text-anchor="middle" class="title">zaneabdin@github — ./projects</text>

  <text x="34" y="68" xml:space="preserve"><tspan fill="#39d353" font-weight="700">zaneabdin@github</tspan><tspan fill="#8b949e">:</tspan><tspan fill="#58a6ff" font-weight="700">~</tspan><tspan fill="#8b949e">$ </tspan><tspan fill="#e6edf3">ls -la ./projects</tspan></text>

  <!-- Card 1: sheetmail / b2b-ai-outreach-engine -->
  <rect x="34" y="86" width="408" height="98" rx="8" fill="#161b22" stroke="#30363d"/>
  <text x="50" y="110" class="card-title">sheetmail (b2b-ai-outreach-engine)</text>
  <text x="50" y="132" class="card-desc">Serverless $0/mo AI email &amp; follow-up engine</text>
  <text x="50" y="149" class="card-desc">inside Google Sheets, Gmail, Telegram &amp; Gemini.</text>
  <circle cx="55" cy="168" r="4.5" fill="#f1e05a"/>
  <text x="65" y="172" class="card-meta">JavaScript · MIT · ★ {stars}</text>

  <!-- Card 2: or/bit. & gloopmeme -->
  <rect x="458" y="86" width="408" height="98" rx="8" fill="#161b22" stroke="#30363d"/>
  <text x="474" y="110" class="card-title">or/bit. &amp; gloopmeme</text>
  <text x="474" y="132" class="card-desc">Creative Direction, Product Design &amp; AI tools.</text>
  <text x="474" y="149" class="card-desc">Software @ or/bit. · Media @ gloopmeme.</text>
  <circle cx="479" cy="168" r="4.5" fill="#58e6d9"/>
  <text x="489" y="172" class="card-meta">x.com/zaneabdin · linkedin.com/in/zaneabdin</text>
</svg>
"""


def main() -> None:
    stats_path = sys.argv[1]
    pgm_path = sys.argv[2]
    with open(stats_path, "r", encoding="utf-8") as f:
        stats_json = json.load(f)
    stats = compute_stats(stats_json)
    ascii_rows = read_pgm_ascii(pgm_path)

    neofetch_svg = build_neofetch_svg(ascii_rows, stats)
    projects_svg = build_projects_svg(stats["stars"])

    with open(os.path.join(ASSETS_DIR, "neofetch.svg"), "w", encoding="utf-8") as f:
        f.write(neofetch_svg)
    with open(os.path.join(ASSETS_DIR, "projects.svg"), "w", encoding="utf-8") as f:
        f.write(projects_svg)
    print("Generated assets/neofetch.svg and assets/projects.svg")


if __name__ == "__main__":
    main()
