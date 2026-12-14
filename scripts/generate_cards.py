import datetime
import json
import os
import urllib.request

USERNAME = os.environ.get("GITHUB_USERNAME", "Senanursunbul")
TOKEN = os.environ.get("GITHUB_TOKEN", "")
OUT_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "assets")


def api_get(url: str):
    headers = {"User-Agent": "pastel-profile-generator"}
    if TOKEN:
        headers["Authorization"] = f"Bearer {TOKEN}"
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=15) as resp:
        return json.loads(resp.read().decode("utf-8"))


def fetch_contributions_graphql(username: str, token: str):
    query = """
    query($login: String!) {
      user(login: $login) {
        contributionsCollection {
          contributionCalendar {
            totalContributions
            weeks {
              contributionDays {
                date
                contributionCount
              }
            }
          }
        }
      }
    }
    """
    payload = json.dumps({"query": query, "variables": {"login": username}}).encode("utf-8")
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=payload,
        headers={
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
            "User-Agent": "pastel-profile-generator",
        },
    )
    with urllib.request.urlopen(req, timeout=15) as resp:
        data = json.loads(resp.read().decode("utf-8"))

    cal = data["data"]["user"]["contributionsCollection"]["contributionCalendar"]
    days = [d for w in cal["weeks"] for d in w["contributionDays"]]
    return days, cal["totalContributions"]


def fetch_contributions_rest_fallback(username: str):
    today = datetime.date.today()
    counts = {(today - datetime.timedelta(days=i)).isoformat(): 0 for i in range(29, -1, -1)}

    try:
        events = api_get(f"https://api.github.com/users/{username}/events/public?per_page=100")
        for ev in events:
            day = (ev.get("created_at") or "")[:10]
            if day in counts:
                size = 1
                if ev.get("type") == "PushEvent":
                    size = max(1, len((ev.get("payload") or {}).get("commits") or []))
                counts[day] += size
    except Exception:
        pass

    days = [{"date": d, "contributionCount": c} for d, c in counts.items()]
    return days, sum(counts.values())


def get_contribution_days():
    if TOKEN:
        try:
            return fetch_contributions_graphql(USERNAME, TOKEN)
        except Exception:
            pass
    return fetch_contributions_rest_fallback(USERNAME)


def fetch_profile_summary(username: str):
    user = api_get(f"https://api.github.com/users/{username}")
    repos = api_get(f"https://api.github.com/users/{username}/repos?per_page=100")
    total_stars = sum(r.get("stargazers_count", 0) for r in repos)

    lang_bytes = {}
    for r in repos:
        if r.get("fork") or r.get("name", "").lower() == username.lower():
            continue
        lang = r.get("language")
        if lang == "Jupyter Notebook":
            lang = "Python"
        size = max(r.get("size", 1), 1)
        if lang:
            lang_bytes[lang] = lang_bytes.get(lang, 0) + size

    if not lang_bytes:
        lang_bytes = {"Python": 70, "C++": 30}

    sorted_langs = sorted(lang_bytes.items(), key=lambda x: x[1], reverse=True)[:3]
    total_b = sum(v for _, v in sorted_langs) or 1
    top_langs = [(k, round(v * 100 / total_b)) for k, v in sorted_langs]
    # Normalize sum to 100
    diff = 100 - sum(p for _, p in top_langs)
    if top_langs:
        top_langs[0] = (top_langs[0][0], top_langs[0][1] + diff)

    return {
        "public_repos": user.get("public_repos", len(repos)),
        "followers": user.get("followers", 0),
        "stars": total_stars,
        "top_langs": top_langs,
    }


def build_smooth_path(points):
    if not points:
        return ""
    d = f"M {points[0][0]:.1f} {points[0][1]:.1f}"
    for i in range(1, len(points)):
        x0, y0 = points[i - 1]
        x1, y1 = points[i]
        cx = (x0 + x1) / 2.0
        d += f" C {cx:.1f} {y0:.1f}, {cx:.1f} {y1:.1f}, {x1:.1f} {y1:.1f}"
    return d


def generate_activity_wave_svg(days, total_year):
    recent = days[-24:]
    counts = [d["contributionCount"] for d in recent]
    max_c = max(counts) if counts else 1
    scale_max = max(max_c, 4)

    width, height = 820, 175
    pad_x, top_y, bottom_y = 36, 56, 146
    span_x = width - 2 * pad_x
    span_y = bottom_y - top_y

    pts = []
    n = max(len(recent) - 1, 1)
    for i, c in enumerate(counts):
        x = pad_x + (span_x * i) / n
        y = bottom_y - (c / scale_max) * span_y
        pts.append((x, y))

    line_d = build_smooth_path(pts)
    area_d = f"{line_d} L {pts[-1][0]:.1f} {bottom_y + 12:.1f} L {pts[0][0]:.1f} {bottom_y + 12:.1f} Z"

    dot_colors = ["#c7b8ea", "#a8e6cf", "#f7e3af", "#f2b5d4"]
    dots_svg = []
    for i, ((x, y), c) in enumerate(zip(pts, counts)):
        if c > 0 or i == len(pts) - 1:
            col = "#f2b5d4" if i == len(pts) - 1 else dot_colors[i % len(dot_colors)]
            r = 5.2 if i == len(pts) - 1 else 4.0
            cls = ' class="glow"' if i == len(pts) - 1 else ""
            dots_svg.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{col}"{cls} />')

    recent_sum = sum(counts)
    subtitle = f"Son 24 gün: {recent_sum} katkı • Yıllık: {total_year}"

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="100%">
  <defs>
    <linearGradient id="lavenderWave" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#f2b5d4" stop-opacity="0.45" />
      <stop offset="100%" stop-color="#c7b8ea" stop-opacity="0.02" />
    </linearGradient>
  </defs>
  <style>
    .t1 {{ font-family: ui-rounded, "Nunito", "Segoe UI", system-ui, sans-serif; font-size: 14px; font-weight: 700; fill: #c7b8ea; }}
    .t2 {{ font-family: ui-rounded, "Nunito", "Segoe UI", system-ui, sans-serif; font-size: 12px; font-weight: 500; fill: #cfc4dc; }}
    @keyframes pulse {{ 0%, 100% {{ opacity: 0.45; transform: scale(0.9); }} 50% {{ opacity: 1; transform: scale(1.25); }} }}
    .glow {{ animation: pulse 2.4s ease-in-out infinite; transform-box: fill-box; transform-origin: center; }}
  </style>
  <rect width="{width}" height="{height}" rx="24" ry="24" fill="#231f33" />
  <text x="28" y="34" class="t1">✦ Katkı Aktivite Dalgası</text>
  <text x="{width - 28}" y="34" text-anchor="end" class="t2">{subtitle}</text>
  <line x1="{pad_x}" y1="{bottom_y + 12}" x2="{width - pad_x}" y2="{bottom_y + 12}" stroke="#352f4d" stroke-width="1" />
  <path d="{area_d}" fill="url(#lavenderWave)" />
  <path d="{line_d}" fill="none" stroke="#f2b5d4" stroke-width="3.2" stroke-linecap="round" />
  {"".join(dots_svg)}
</svg>
"""


def generate_stats_card_svg(summary, total_year):
    width, height = 820, 185
    bar_colors = ["#f2b5d4", "#a8e6cf", "#c7b8ea"]
    bar_x = 248
    bar_w = 540
    cur_x = bar_x
    bar_segments = []
    legend_parts = []
    for idx, (lang, pct) in enumerate(summary["top_langs"]):
        seg_w = max(8, round(bar_w * pct / 100))
        if idx == len(summary["top_langs"]) - 1:
            seg_w = max(8, (bar_x + bar_w) - cur_x)
        col = bar_colors[idx % len(bar_colors)]
        bar_segments.append(f'<rect x="{cur_x}" y="148" width="{seg_w}" height="10" fill="{col}" />')
        legend_parts.append(f"{lang} ({pct}%)")
        cur_x += seg_w

    legend_text = "  •  ".join(legend_parts)
    main_lang = summary["top_langs"][0][0] if summary["top_langs"] else "Python"
    if len(main_lang) > 10:
        main_lang = main_lang.split()[0]

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="100%">
  <defs>
    <linearGradient id="skyGrad" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#2b2442" />
      <stop offset="52%" stop-color="#4c3b6e" />
      <stop offset="100%" stop-color="#b57ba6" />
    </linearGradient>
    <clipPath id="sceneClip">
      <rect x="20" y="20" width="204" height="145" rx="18" ry="18" />
    </clipPath>
    <clipPath id="barClip">
      <rect x="{bar_x}" y="148" width="{bar_w}" height="10" rx="5" ry="5" />
    </clipPath>
  </defs>
  <style>
    .hdr {{ font-family: ui-rounded, "Nunito", "Segoe UI", system-ui, sans-serif; font-size: 16px; font-weight: 700; fill: #f2b5d4; }}
    .badge {{ font-family: ui-rounded, "Nunito", "Segoe UI", system-ui, sans-serif; font-size: 11px; font-weight: 600; fill: #a8e6cf; }}
    .val {{ font-family: ui-rounded, "Nunito", "Segoe UI", system-ui, sans-serif; font-size: 20px; font-weight: 800; }}
    .lbl {{ font-family: ui-rounded, "Nunito", "Segoe UI", system-ui, sans-serif; font-size: 11px; font-weight: 500; fill: #cfc4dc; }}
    .tag {{ font-family: ui-rounded, "Nunito", "Segoe UI", system-ui, sans-serif; font-size: 10px; font-weight: 600; fill: #f7e3af; }}
    @keyframes tw {{ 0%, 100% {{ opacity: 0.35; }} 50% {{ opacity: 1; }} }}
    @keyframes fall {{ 0% {{ transform: translate(0, 0); opacity: 0; }} 20% {{ opacity: 0.9; }} 85% {{ opacity: 0.85; }} 100% {{ transform: translate(22px, 85px); opacity: 0; }} }}
    .s1 {{ animation: tw 2.6s ease-in-out infinite; }}
    .s2 {{ animation: tw 3.1s ease-in-out infinite; animation-delay: 0.9s; }}
    .fl {{ animation: fall 5.5s linear infinite; }}
  </style>

  <rect width="{width}" height="{height}" rx="24" ry="24" fill="#231f33" />

  <!-- Cute Mt. Fuji Sakura Scene -->
  <g clip-path="url(#sceneClip)">
    <rect x="20" y="20" width="204" height="145" fill="url(#skyGrad)" />
    <circle cx="172" cy="48" r="14" fill="#f7e3af" opacity="0.92" />
    <circle cx="172" cy="48" r="22" fill="#f7e3af" opacity="0.18" />
    <text x="42" y="46" font-size="12" fill="#f7e3af" class="s1">✦</text>
    <text x="194" y="64" font-size="11" fill="#f2b5d4" class="s2">★</text>
    <text x="86" y="34" font-size="12" fill="#f2b5d4" class="fl">✿</text>
    <polygon points="20,165 88,92 158,165" fill="#191624" opacity="0.65" />
    <polygon points="94,165 164,102 224,165" fill="#191624" opacity="0.88" />
    <rect x="20" y="148" width="204" height="18" fill="#191624" />
    <!-- Mini Sakura Tree -->
    <rect x="52" y="128" width="6" height="22" fill="#5c4352" />
    <circle cx="55" cy="120" r="13" fill="#f2b5d4" opacity="0.94" />
    <circle cx="44" cy="126" r="8" fill="#c7b8ea" opacity="0.9" />
    <circle cx="66" cy="126" r="8" fill="#f2b5d4" opacity="0.9" />
    <rect x="118" y="140" width="96" height="18" rx="9" fill="#191624" opacity="0.72" />
    <text x="166" y="153" text-anchor="middle" class="tag">Mt. Fuji • Sakura</text>
  </g>

  <!-- Header -->
  <text x="{bar_x}" y="42" class="hdr">✿ {USERNAME} — GitHub Özeti</text>
  <rect x="698" y="25" width="90" height="22" rx="11" fill="#2b2640" />
  <text x="743" y="40" text-anchor="middle" class="badge">Canlı Veri</text>

  <!-- 4 Stat Tiles -->
  <rect x="248" y="58" width="126" height="62" rx="16" fill="#2b2640" />
  <text x="311" y="88" text-anchor="middle" class="val" fill="#f2b5d4">{summary["public_repos"]}</text>
  <text x="311" y="108" text-anchor="middle" class="lbl">Public Repo</text>

  <rect x="386" y="58" width="126" height="62" rx="16" fill="#2b2640" />
  <text x="449" y="88" text-anchor="middle" class="val" fill="#c7b8ea">{total_year}</text>
  <text x="449" y="108" text-anchor="middle" class="lbl">Yıllık Katkı</text>

  <rect x="524" y="58" width="126" height="62" rx="16" fill="#2b2640" />
  <text x="587" y="88" text-anchor="middle" class="val" fill="#a8e6cf">{main_lang}</text>
  <text x="587" y="108" text-anchor="middle" class="lbl">Ana Dil</text>

  <rect x="662" y="58" width="126" height="62" rx="16" fill="#2b2640" />
  <text x="725" y="88" text-anchor="middle" class="val" fill="#f7e3af">{summary["followers"]}</text>
  <text x="725" y="108" text-anchor="middle" class="lbl">Takipçi</text>

  <!-- Language Bar -->
  <text x="{bar_x}" y="140" class="lbl">{legend_text}</text>
  <rect x="{bar_x}" y="148" width="{bar_w}" height="10" rx="5" fill="#191624" />
  <g clip-path="url(#barClip)">
    {"".join(bar_segments)}
  </g>
</svg>
"""


def level_color(count: int, max_c: int) -> str:
    palette = ["#2c2740", "#554378", "#8f6aa8", "#c7b8ea", "#f2b5d4"]
    if count <= 0:
        return palette[0]
    ratio = count / max(max_c, 1)
    if ratio <= 0.25:
        return palette[1]
    if ratio <= 0.5:
        return palette[2]
    if ratio <= 0.75:
        return palette[3]
    return palette[4]


def generate_contribution_bar_svg(days):
    recent = days[-24:]
    counts = [d["contributionCount"] for d in recent]
    max_c = max(counts) if counts else 1

    box_size = 18
    gap = 8
    pad_x = 24
    total_boxes = len(recent)
    width = pad_x * 2 + total_boxes * box_size + (total_boxes - 1) * gap
    height = 66

    rects = []
    for i, c in enumerate(counts):
        x = pad_x + i * (box_size + gap)
        col = level_color(c, max_c)
        delay = f"{i * 0.09:.2f}s"
        rects.append(
            f'<rect x="{x}" y="24" width="{box_size}" height="{box_size}" rx="6" ry="6" '
            f'fill="{col}" class="dot" style="animation-delay:{delay}" />'
        )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{width}">
  <style>
    @keyframes crawl {{
      0%, 100% {{ transform: translateY(0px); opacity: 0.78; }}
      50% {{ transform: translateY(-3px); opacity: 1; }}
    }}
    .dot {{ animation: crawl 2.2s ease-in-out infinite; }}
  </style>
  <rect width="{width}" height="{height}" rx="20" ry="20" fill="#231f33" />
  {"".join(rects)}
</svg>
"""


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    days, total_year = get_contribution_days()
    summary = fetch_profile_summary(USERNAME)

    # Preserve existing GitHub Actions yearly total if running locally without token
    wave_path = os.path.join(OUT_DIR, "activity-wave.svg")
    bar_path = os.path.join(OUT_DIR, "contribution-bar.svg")
    if TOKEN or not os.path.exists(wave_path):
        with open(wave_path, "w", encoding="utf-8") as f:
            f.write(generate_activity_wave_svg(days, total_year))
        with open(bar_path, "w", encoding="utf-8") as f:
            f.write(generate_contribution_bar_svg(days))
    else:
        # Read yearly total from existing wave SVG so local run stays consistent with Actions
        try:
            with open(wave_path, "r", encoding="utf-8") as f:
                txt = f.read()
            if "Yıllık: " in txt:
                total_year = int(txt.split("Yıllık: ")[1].split("<")[0].strip())
        except Exception:
            pass

    with open(os.path.join(OUT_DIR, "stats-card.svg"), "w", encoding="utf-8") as f:
        f.write(generate_stats_card_svg(summary, total_year))

    print(f"Generated SVGs for {USERNAME}: repos={summary['public_repos']}, total_year={total_year}")


if __name__ == "__main__":
    main()
