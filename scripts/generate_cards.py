import datetime
import json
import os
import urllib.request

USERNAME = os.environ.get("GITHUB_USERNAME", "Senanursunbul")
TOKEN = os.environ.get("GITHUB_TOKEN", "")
OUT_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "assets")

THEMES = {
    "dark": {
        "card_bg": "#231f33",
        "card_stroke": None,
        "tile_bg": "#2b2640",
        "tile_stroke": None,
        "sky1": "#2b2442",
        "sky2": "#4c3b6e",
        "sky3": "#b57ba6",
        "sun": "#f7e3af",
        "sun_halo_op": "0.18",
        "star1": "#f7e3af",
        "star2": "#f2b5d4",
        "mtn1": "#191624",
        "mtn1_op": "0.65",
        "mtn2": "#191624",
        "mtn2_op": "0.88",
        "mtn_ground": "#191624",
        "snow_cap": None,
        "trunk": "#5c4352",
        "tree1": "#f2b5d4",
        "tree2": "#c7b8ea",
        "tag_bg": "#191624",
        "tag_bg_op": "0.72",
        "tag_text": "#f7e3af",
        "hdr": "#f2b5d4",
        "live_bg": "#2b2640",
        "live_text": "#a8e6cf",
        "val_pink": "#f2b5d4",
        "val_lav": "#c7b8ea",
        "val_mint": "#a8e6cf",
        "val_gold": "#f7e3af",
        "lbl": "#cfc4dc",
        "bar_track": "#191624",
        "bar_colors": ["#f2b5d4", "#a8e6cf", "#c7b8ea"],
        "wave_title": "#c7b8ea",
        "wave_sub": "#cfc4dc",
        "wave_axis": "#352f4d",
        "wave_area1": "#f2b5d4",
        "wave_area1_op": "0.45",
        "wave_area2": "#c7b8ea",
        "wave_area2_op": "0.02",
        "wave_stroke": "#f2b5d4",
        "wave_dot_last": "#f2b5d4",
        "dot_colors": ["#c7b8ea", "#a8e6cf", "#f7e3af", "#f2b5d4"],
        "garden_bg1": "#231f33",
        "garden_bg2": "#1b1829",
        "garden_title": "#f2b5d4",
        "garden_sub": "#cfc4dc",
        "garden_lg": "#cfc4dc",
        "ground_fill": "#2b2640",
        "ground_line": "#3e365c",
        "seed": "#4c436b",
        "stem": "#89d4be",
        "leaf": "#a8e6cf",
        "bud_lav": "#c7b8ea",
        "petal_big": "#f2b5d4",
        "petal_med": "#f5c2dc",
        "pollen": "#f7e3af",
        "ff1": "#f7e3af",
        "ff2": "#a8e6cf",
        "pf1": "#f2b5d4",
        "pf2": "#c7b8ea",
    },
    "light": {
        "card_bg": "#fcf9fe",
        "card_stroke": "#e8dcf2",
        "tile_bg": "#ffffff",
        "tile_stroke": "#ece2f5",
        "sky1": "#ffe4f1",
        "sky2": "#ebe2fa",
        "sky3": "#d6eafc",
        "sun": "#f5b335",
        "sun_halo_op": "0.28",
        "star1": "#d9961e",
        "star2": "#e067a5",
        "mtn1": "#8c7cb3",
        "mtn1_op": "0.62",
        "mtn2": "#64548a",
        "mtn2_op": "0.86",
        "mtn_ground": "#524473",
        "snow_cap": "#ffffff",
        "trunk": "#6e5060",
        "tree1": "#eb74b0",
        "tree2": "#a884de",
        "tag_bg": "#ffffff",
        "tag_bg_op": "0.88",
        "tag_text": "#4c346e",
        "hdr": "#b53f7a",
        "live_bg": "#e6f7f0",
        "live_text": "#1f7a5b",
        "val_pink": "#a83870",
        "val_lav": "#5d3b9c",
        "val_mint": "#1f7a5b",
        "val_gold": "#9c6c11",
        "lbl": "#6a5b80",
        "bar_track": "#ede5f5",
        "bar_colors": ["#e372ac", "#4ab893", "#8b66cc"],
        "wave_title": "#6744a6",
        "wave_sub": "#6a5b80",
        "wave_axis": "#e3d7ef",
        "wave_area1": "#e372ac",
        "wave_area1_op": "0.30",
        "wave_area2": "#a884de",
        "wave_area2_op": "0.03",
        "wave_stroke": "#d45596",
        "wave_dot_last": "#d45596",
        "dot_colors": ["#7c56bd", "#2a9974", "#d6931c", "#d45596"],
        "garden_bg1": "#fefaff",
        "garden_bg2": "#f6eefb",
        "garden_title": "#b53f7a",
        "garden_sub": "#6a5b80",
        "garden_lg": "#5f5075",
        "ground_fill": "#efe3f7",
        "ground_line": "#dbc9ea",
        "seed": "#c0afd1",
        "stem": "#3aa17e",
        "leaf": "#5bc29e",
        "bud_lav": "#936fd1",
        "petal_big": "#e66fa9",
        "petal_med": "#ed8ab9",
        "pollen": "#f2b12e",
        "ff1": "#d9961e",
        "ff2": "#2e9e79",
        "pf1": "#e067a5",
        "pf2": "#936fd1",
    },
}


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


def generate_activity_wave_svg(days, total_year, theme="dark"):
    t = THEMES[theme]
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

    dot_colors = t["dot_colors"]
    dots_svg = []
    for i, ((x, y), c) in enumerate(zip(pts, counts)):
        if c > 0 or i == len(pts) - 1:
            col = t["wave_dot_last"] if i == len(pts) - 1 else dot_colors[i % len(dot_colors)]
            r = 5.2 if i == len(pts) - 1 else 4.0
            cls = ' class="glow"' if i == len(pts) - 1 else ""
            dots_svg.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{col}"{cls} />')

    recent_sum = sum(counts)
    subtitle = f"Son 24 gün: {recent_sum} katkı • Yıllık: {total_year}"
    card_border = f' stroke="{t["card_stroke"]}" stroke-width="1.2"' if t["card_stroke"] else ""
    rect_xy = 'x="0.6" y="0.6" width="818.8" height="173.8"' if t["card_stroke"] else f'width="{width}" height="{height}"'

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="100%">
  <defs>
    <linearGradient id="lavenderWave" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="{t["wave_area1"]}" stop-opacity="{t["wave_area1_op"]}" />
      <stop offset="100%" stop-color="{t["wave_area2"]}" stop-opacity="{t["wave_area2_op"]}" />
    </linearGradient>
  </defs>
  <style>
    .t1 {{ font-family: ui-rounded, "Nunito", "Segoe UI", system-ui, sans-serif; font-size: 14px; font-weight: 700; fill: {t["wave_title"]}; }}
    .t2 {{ font-family: ui-rounded, "Nunito", "Segoe UI", system-ui, sans-serif; font-size: 12px; font-weight: 500; fill: {t["wave_sub"]}; }}
    @keyframes pulse {{ 0%, 100% {{ opacity: 0.45; transform: scale(0.9); }} 50% {{ opacity: 1; transform: scale(1.25); }} }}
    .glow {{ animation: pulse 2.4s ease-in-out infinite; transform-box: fill-box; transform-origin: center; }}
  </style>
  <rect {rect_xy} rx="24" ry="24" fill="{t["card_bg"]}"{card_border} />
  <text x="28" y="34" class="t1">✦ Katkı Aktivite Dalgası</text>
  <text x="{width - 28}" y="34" text-anchor="end" class="t2">{subtitle}</text>
  <line x1="{pad_x}" y1="{bottom_y + 12}" x2="{width - pad_x}" y2="{bottom_y + 12}" stroke="{t["wave_axis"]}" stroke-width="1" />
  <path d="{area_d}" fill="url(#lavenderWave)" />
  <path d="{line_d}" fill="none" stroke="{t["wave_stroke"]}" stroke-width="3.2" stroke-linecap="round" />
  {"".join(dots_svg)}
</svg>
"""


def _build_seasonal_scene(t: dict, theme: str, today: datetime.date):
    m, d = today.month, today.day
    is_dark = theme == "dark"
    is_new_year = (m == 12 and d >= 10) or (m == 1 and d <= 7)

    if m in (12, 1, 2):
        sky = (
            ("#1e2240", "#3c3a6e", "#8b8fc9")
            if is_dark
            else ("#e3f0ff", "#ebe4fc", "#fce8f4")
        )
        ground = "#231f38" if is_dark else "#e8e4f5"
        ornaments = ""
        if is_new_year:
            ornaments = """
    <!-- New Year Tree Star & Bright Twinkling Lights -->
    <circle cx="50.5" cy="101" r="6" fill="#ffd60a" opacity="0.28" class="s1" />
    <text x="50.5" y="105" text-anchor="middle" font-size="12" fill="#ffd60a" class="s1">★</text>
    <circle cx="46" cy="119" r="3.6" fill="#ff4d6d" opacity="0.32" class="s2" />
    <circle cx="46" cy="119" r="2.2" fill="#ff4d6d" class="s2" />
    <circle cx="55" cy="122" r="3.6" fill="#ffd60a" opacity="0.32" class="s1" />
    <circle cx="55" cy="122" r="2.2" fill="#ffd60a" class="s1" />
    <circle cx="42" cy="131" r="3.6" fill="#00f5d4" opacity="0.32" class="s1" />
    <circle cx="42" cy="131" r="2.2" fill="#00f5d4" class="s1" />
    <circle cx="50.5" cy="129" r="3.6" fill="#ff66c4" opacity="0.32" class="s2" />
    <circle cx="50.5" cy="129" r="2.2" fill="#ff66c4" class="s2" />
    <circle cx="58.5" cy="133" r="3.6" fill="#ffd60a" opacity="0.32" class="s1" />
    <circle cx="58.5" cy="133" r="2.2" fill="#ffd60a" class="s1" />
    <circle cx="46.5" cy="137" r="3.6" fill="#ff4d6d" opacity="0.32" class="s2" />
    <circle cx="46.5" cy="137" r="2.2" fill="#ff4d6d" class="s2" />
    <circle cx="54.5" cy="137" r="3.6" fill="#00f5d4" opacity="0.32" class="s1" />
    <circle cx="54.5" cy="137" r="2.2" fill="#00f5d4" class="s1" />"""

        tag_label = "Mt. Fuji • Yılbaşı ❄" if is_new_year else "Mt. Fuji • Kış ❄"
        tag_x, tag_w = (114, 100) if is_new_year else (122, 92)
        scene = f"""
    <circle cx="174" cy="46" r="13" fill="{t["sun"]}" opacity="0.92" />
    <circle cx="174" cy="46" r="21" fill="{t["sun"]}" opacity="{t["sun_halo_op"]}" />
    <text x="46" y="32" font-size="11" fill="#ffffff" class="sn1">❄</text>
    <circle cx="104" cy="28" r="2.2" fill="#e0f2fe" class="sn2" />
    <text x="148" y="30" font-size="9.5" fill="#e0f2fe" class="sn3">❄</text>
    <circle cx="192" cy="34" r="2" fill="#ffffff" class="sn1" style="animation-delay:2.1s" />
    <polygon points="20,165 88,92 158,165" fill="{t["mtn1"]}" opacity="{t["mtn1_op"]}" />
    <polygon points="94,165 164,98 224,165" fill="{t["mtn2"]}" opacity="{t["mtn2_op"]}" />
    <polygon points="144,119 164,98 183,119 173,115 164,121 154,115" fill="#ffffff" opacity="0.94" />
    <rect x="20" y="148" width="204" height="18" fill="{ground}" />
    <!-- Snowy Pine Tree -->
    <rect x="48" y="138" width="5" height="12" fill="{t["trunk"]}" />
    <polygon points="35,141 50.5,114 66,141" fill="#4f9d8f" />
    <polygon points="39,126 50.5,107 62,126" fill="#6cc4b3" />
    <polygon points="44,115 50.5,105 57,115" fill="#ffffff" opacity="0.92" />{ornaments}
    <!-- Cute Detailed Snowman -->
    <!-- Twig Arms -->
    <line x1="78" y1="143" x2="70" y2="138" stroke="#6d4c41" stroke-width="1.3" stroke-linecap="round" />
    <line x1="72.5" y1="139.5" x2="71" y2="136.5" stroke="#6d4c41" stroke-width="1" stroke-linecap="round" />
    <line x1="88" y1="143" x2="96" y2="138" stroke="#6d4c41" stroke-width="1.3" stroke-linecap="round" />
    <line x1="93.5" y1="139.5" x2="95" y2="136.5" stroke="#6d4c41" stroke-width="1" stroke-linecap="round" />
    <!-- Body & Head -->
    <circle cx="83" cy="145" r="6.2" fill="#ffffff" />
    <circle cx="83" cy="135.5" r="4.5" fill="#ffffff" />
    <!-- Scarf -->
    <rect x="78" y="138.8" width="10" height="2.3" rx="1" fill="#ff4d6d" />
    <rect x="85.5" y="140.5" width="2.2" height="4.5" rx="0.8" fill="#ff4d6d" />
    <!-- Top Hat -->
    <rect x="77.8" y="130.6" width="10.4" height="1.6" rx="0.8" fill="#2b2442" />
    <rect x="79.5" y="125.8" width="7" height="5" rx="1" fill="#2b2442" />
    <rect x="79.5" y="129.2" width="7" height="1.3" fill="#ff4d6d" />
    <!-- Eyes, Carrot Nose & Smile -->
    <circle cx="81.3" cy="134.5" r="0.85" fill="#231f33" />
    <circle cx="84.7" cy="134.5" r="0.85" fill="#231f33" />
    <polygon points="83,135.4 87.2,136.2 83,136.9" fill="#ff7b00" />
    <circle cx="81.2" cy="137.4" r="0.55" fill="#231f33" />
    <circle cx="82.4" cy="138.0" r="0.55" fill="#231f33" />
    <circle cx="83.6" cy="138.0" r="0.55" fill="#231f33" />
    <circle cx="84.8" cy="137.4" r="0.55" fill="#231f33" />
    <rect x="{tag_x}" y="140" width="{tag_w}" height="18" rx="9" fill="{t["tag_bg"]}" opacity="{t["tag_bg_op"]}" />
    <text x="{tag_x + tag_w // 2}" y="153" text-anchor="middle" class="tag">{tag_label}</text>"""
        return sky, scene

    if m in (6, 7, 8):
        sky = (
            ("#1b2642", "#3a4c7a", "#6fa8a6")
            if is_dark
            else ("#d8f3ea", "#e3ecff", "#fff4d6")
        )
        lake = "#1f364d" if is_dark else "#a8d8ea"
        scene = f"""
    <circle cx="172" cy="46" r="14" fill="{t["sun"]}" opacity="0.95" />
    <circle cx="172" cy="46" r="22" fill="{t["sun"]}" opacity="{t["sun_halo_op"]}" />
    <circle cx="52" cy="54" r="2.5" fill="#f7e3af" class="s1" />
    <circle cx="98" cy="44" r="2.5" fill="#a8e6cf" class="s2" />
    <circle cx="128" cy="66" r="2.2" fill="#f2b5d4" class="s1" />
    <polygon points="20,165 88,92 158,165" fill="{t["mtn1"]}" opacity="{t["mtn1_op"]}" />
    <polygon points="94,165 164,102 224,165" fill="{t["mtn2"]}" opacity="{t["mtn2_op"]}" />
    <rect x="20" y="148" width="204" height="18" fill="{lake}" />
    <rect x="52" y="128" width="6" height="22" fill="{t["trunk"]}" />
    <circle cx="55" cy="120" r="13" fill="#a8e6cf" />
    <circle cx="44" cy="126" r="8" fill="#7db9b6" />
    <circle cx="66" cy="126" r="8" fill="#a8e6cf" />
    <rect x="122" y="140" width="92" height="18" rx="9" fill="{t["tag_bg"]}" opacity="{t["tag_bg_op"]}" />
    <text x="168" y="153" text-anchor="middle" class="tag">Mt. Fuji • Yaz ✦</text>"""
        return sky, scene

    if m in (9, 10, 11):
        sky = (
            ("#2e1f3d", "#6b3e5e", "#d48a7e")
            if is_dark
            else ("#ffe8dc", "#f7e3ec", "#f6ecc8")
        )
        scene = f"""
    <circle cx="172" cy="48" r="14" fill="#f7c59f" opacity="0.92" />
    <text x="86" y="34" font-size="11" fill="#f7b299" class="fl">🍁</text>
    <text x="132" y="42" font-size="10" fill="#f7e3af" class="s1">✦</text>
    <polygon points="20,165 88,92 158,165" fill="{t["mtn1"]}" opacity="{t["mtn1_op"]}" />
    <polygon points="94,165 164,102 224,165" fill="{t["mtn2"]}" opacity="{t["mtn2_op"]}" />
    <rect x="20" y="148" width="204" height="18" fill="{t["mtn_ground"]}" />
    <rect x="52" y="128" width="6" height="22" fill="{t["trunk"]}" />
    <circle cx="55" cy="120" r="13" fill="#f5a991" />
    <circle cx="44" cy="126" r="8" fill="#f7e3af" />
    <circle cx="66" cy="126" r="8" fill="#f2b5d4" />
    <rect x="114" y="140" width="100" height="18" rx="9" fill="{t["tag_bg"]}" opacity="{t["tag_bg_op"]}" />
    <text x="164" y="153" text-anchor="middle" class="tag">Mt. Fuji • Sonbahar</text>"""
        return sky, scene

    # Spring (default Sakura)
    sky = (t["sky1"], t["sky2"], t["sky3"])
    snow_svg = (
        f'<polygon points="150,115 164,102 177,115 170,112 164,116 157,112" fill="{t["snow_cap"]}" opacity="0.88" />'
        if t["snow_cap"]
        else ""
    )
    scene = f"""
    <circle cx="172" cy="48" r="14" fill="{t["sun"]}" opacity="0.92" />
    <circle cx="172" cy="48" r="22" fill="{t["sun"]}" opacity="{t["sun_halo_op"]}" />
    <text x="42" y="46" font-size="12" fill="{t["star1"]}" class="s1">✦</text>
    <text x="194" y="64" font-size="11" fill="{t["star2"]}" class="s2">★</text>
    <text x="86" y="34" font-size="12" fill="{t["star2"]}" class="fl">✿</text>
    <polygon points="20,165 88,92 158,165" fill="{t["mtn1"]}" opacity="{t["mtn1_op"]}" />
    <polygon points="94,165 164,102 224,165" fill="{t["mtn2"]}" opacity="{t["mtn2_op"]}" />
    {snow_svg}
    <rect x="20" y="148" width="204" height="18" fill="{t["mtn_ground"]}" />
    <rect x="52" y="128" width="6" height="22" fill="{t["trunk"]}" />
    <circle cx="55" cy="120" r="13" fill="{t["tree1"]}" opacity="0.94" />
    <circle cx="44" cy="126" r="8" fill="{t["tree2"]}" opacity="0.9" />
    <circle cx="66" cy="126" r="8" fill="{t["tree1"]}" opacity="0.9" />
    <rect x="118" y="140" width="96" height="18" rx="9" fill="{t["tag_bg"]}" opacity="{t["tag_bg_op"]}" />
    <text x="166" y="153" text-anchor="middle" class="tag">Mt. Fuji • Sakura</text>"""
    return sky, scene


def generate_stats_card_svg(summary, total_year, theme="dark"):
    t = THEMES[theme]
    width, height = 820, 185
    bar_colors = t["bar_colors"]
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

    card_border = f' stroke="{t["card_stroke"]}" stroke-width="1.2"' if t["card_stroke"] else ""
    rect_xy = 'x="0.6" y="0.6" width="818.8" height="183.8"' if t["card_stroke"] else f'width="{width}" height="{height}"'
    tile_border = f' stroke="{t["tile_stroke"]}" stroke-width="1"' if t["tile_stroke"] else ""
    (sky1, sky2, sky3), scene_svg = _build_seasonal_scene(t, theme, datetime.date.today())

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="100%">
  <defs>
    <linearGradient id="skyGrad" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="{sky1}" />
      <stop offset="52%" stop-color="{sky2}" />
      <stop offset="100%" stop-color="{sky3}" />
    </linearGradient>
    <clipPath id="sceneClip">
      <rect x="20" y="20" width="204" height="145" rx="18" ry="18" />
    </clipPath>
    <clipPath id="barClip">
      <rect x="{bar_x}" y="148" width="{bar_w}" height="10" rx="5" ry="5" />
    </clipPath>
  </defs>
  <style>
    .hdr {{ font-family: ui-rounded, "Nunito", "Segoe UI", system-ui, sans-serif; font-size: 16px; font-weight: 700; fill: {t["hdr"]}; }}
    .badge {{ font-family: ui-rounded, "Nunito", "Segoe UI", system-ui, sans-serif; font-size: 11px; font-weight: 600; fill: {t["live_text"]}; }}
    .val {{ font-family: ui-rounded, "Nunito", "Segoe UI", system-ui, sans-serif; font-size: 20px; font-weight: 800; }}
    .lbl {{ font-family: ui-rounded, "Nunito", "Segoe UI", system-ui, sans-serif; font-size: 11px; font-weight: 500; fill: {t["lbl"]}; }}
    .tag {{ font-family: ui-rounded, "Nunito", "Segoe UI", system-ui, sans-serif; font-size: 10px; font-weight: 600; fill: {t["tag_text"]}; }}
    @keyframes tw {{ 0%, 100% {{ opacity: 0.35; }} 50% {{ opacity: 1; }} }}
    @keyframes fall {{ 0% {{ transform: translate(0, 0); opacity: 0; }} 20% {{ opacity: 0.9; }} 85% {{ opacity: 0.85; }} 100% {{ transform: translate(22px, 85px); opacity: 0; }} }}
    @keyframes snowFall {{ 0% {{ transform: translate(0, -8px); opacity: 0; }} 18% {{ opacity: 0.95; }} 85% {{ opacity: 0.9; }} 100% {{ transform: translate(14px, 115px); opacity: 0; }} }}
    .s1 {{ animation: tw 2.4s ease-in-out infinite; }}
    .s2 {{ animation: tw 3.0s ease-in-out infinite; animation-delay: 0.8s; }}
    .fl {{ animation: fall 5.5s linear infinite; }}
    .sn1 {{ animation: snowFall 4.8s linear infinite; }}
    .sn2 {{ animation: snowFall 6.2s linear infinite; animation-delay: 1.5s; }}
    .sn3 {{ animation: snowFall 5.4s linear infinite; animation-delay: 2.9s; }}
  </style>

  <rect {rect_xy} rx="24" ry="24" fill="{t["card_bg"]}"{card_border} />

  <!-- Seasonal Mt. Fuji Scene -->
  <g clip-path="url(#sceneClip)">
    <rect x="20" y="20" width="204" height="145" fill="url(#skyGrad)" />{scene_svg}
  </g>

  <!-- Header -->
  <text x="{bar_x}" y="42" class="hdr">✿ {USERNAME} — GitHub Özeti</text>
  <rect x="698" y="25" width="90" height="22" rx="11" fill="{t["live_bg"]}" />
  <text x="743" y="40" text-anchor="middle" class="badge">Canlı Veri</text>

  <!-- 4 Stat Tiles -->
  <rect x="248" y="58" width="126" height="62" rx="16" fill="{t["tile_bg"]}"{tile_border} />
  <text x="311" y="88" text-anchor="middle" class="val" fill="{t["val_pink"]}">{summary["public_repos"]}</text>
  <text x="311" y="108" text-anchor="middle" class="lbl">Public Repo</text>

  <rect x="386" y="58" width="126" height="62" rx="16" fill="{t["tile_bg"]}"{tile_border} />
  <text x="449" y="88" text-anchor="middle" class="val" fill="{t["val_lav"]}">{total_year}</text>
  <text x="449" y="108" text-anchor="middle" class="lbl">Yıllık Katkı</text>

  <rect x="524" y="58" width="126" height="62" rx="16" fill="{t["tile_bg"]}"{tile_border} />
  <text x="587" y="88" text-anchor="middle" class="val" fill="{t["val_mint"]}">{main_lang}</text>
  <text x="587" y="108" text-anchor="middle" class="lbl">Ana Dil</text>

  <rect x="662" y="58" width="126" height="62" rx="16" fill="{t["tile_bg"]}"{tile_border} />
  <text x="725" y="88" text-anchor="middle" class="val" fill="{t["val_gold"]}">{summary["followers"]}</text>
  <text x="725" y="108" text-anchor="middle" class="lbl">Takipçi</text>

  <!-- Language Bar -->
  <text x="{bar_x}" y="140" class="lbl">{legend_text}</text>
  <rect x="{bar_x}" y="148" width="{bar_w}" height="10" rx="5" fill="{t["bar_track"]}" />
  <g clip-path="url(#barClip)">
    {"".join(bar_segments)}
  </g>
</svg>
"""


def _soft_flower_svg(x: int, base_y: int, count: int, idx: int, t: dict) -> str:
    delay = f"{idx * 0.17:.2f}s"
    if count <= 0:
        return f'<circle cx="{x}" cy="{base_y - 3}" r="2.6" fill="{t["seed"]}" opacity="0.85" />'
    if count == 1:
        return (
            f'<g class="stem-gentle" style="animation-delay:{delay}">'
            f'<path d="M {x} {base_y} Q {x - 2} {base_y - 12} {x} {base_y - 22}" '
            f'stroke="{t["stem"]}" stroke-width="2.2" fill="none" stroke-linecap="round" />'
            f'<ellipse cx="{x - 5}" cy="{base_y - 18}" rx="5" ry="2.6" fill="{t["leaf"]}" '
            f'transform="rotate(-28 {x - 5} {base_y - 18})" />'
            f'<ellipse cx="{x + 5}" cy="{base_y - 20}" rx="4.5" ry="2.4" fill="{t["leaf"]}" '
            f'transform="rotate(28 {x + 5} {base_y - 20})" />'
            f"</g>"
        )
    if count == 2:
        h = 38
        ty = base_y - h
        return (
            f'<g class="stem-sway" style="animation-delay:{delay}">'
            f'<path d="M {x} {base_y} Q {x + 3} {base_y - h // 2} {x} {ty}" '
            f'stroke="{t["stem"]}" stroke-width="2.4" fill="none" stroke-linecap="round" />'
            f'<ellipse cx="{x - 6}" cy="{base_y - 16}" rx="6" ry="2.8" fill="{t["leaf"]}" '
            f'transform="rotate(-30 {x - 6} {base_y - 16})" />'
            f'<circle cx="{x - 4}" cy="{ty + 1}" r="4.8" fill="{t["bud_lav"]}" />'
            f'<circle cx="{x + 4}" cy="{ty + 1}" r="4.8" fill="{t["bud_lav"]}" />'
            f'<circle cx="{x}" cy="{ty - 4}" r="5.2" fill="{t["petal_big"]}" />'
            f'<circle cx="{x}" cy="{ty}" r="2.6" fill="{t["pollen"]}" />'
            f"</g>"
        )
    h = 72 if count >= 5 else 56
    ty = base_y - h
    col = t["petal_big"] if count >= 5 else t["petal_med"]
    r = 6.2 if count >= 5 else 5.4
    return (
        f'<g class="stem-sway" style="animation-delay:{delay}">'
        f'<path d="M {x} {base_y} Q {x - 4} {base_y - h * 0.5:.1f} {x} {ty}" '
        f'stroke="{t["stem"]}" stroke-width="2.6" fill="none" stroke-linecap="round" />'
        f'<ellipse cx="{x - 7}" cy="{base_y - 22}" rx="7" ry="3.2" fill="{t["leaf"]}" '
        f'transform="rotate(-32 {x - 7} {base_y - 22})" />'
        f'<ellipse cx="{x + 7}" cy="{base_y - 34}" rx="6.5" ry="3" fill="{t["leaf"]}" '
        f'transform="rotate(30 {x + 7} {base_y - 34})" />'
        f'<circle cx="{x}" cy="{ty - r:.1f}" r="{r}" fill="{col}" />'
        f'<circle cx="{x + r * 0.95:.1f}" cy="{ty - r * 0.3:.1f}" r="{r}" fill="{col}" />'
        f'<circle cx="{x + r * 0.58:.1f}" cy="{ty + r * 0.8:.1f}" r="{r}" fill="{col}" />'
        f'<circle cx="{x - r * 0.58:.1f}" cy="{ty + r * 0.8:.1f}" r="{r}" fill="{col}" />'
        f'<circle cx="{x - r * 0.95:.1f}" cy="{ty - r * 0.3:.1f}" r="{r}" fill="{col}" />'
        f'<circle cx="{x}" cy="{ty}" r="{r * 0.55:.1f}" fill="{t["pollen"]}" />'
        f"</g>"
    )


def generate_contribution_bar_svg(days, theme="dark"):
    t = THEMES[theme]
    recent = days[-24:]
    counts = [d["contributionCount"] for d in recent]
    w, h, base_y = 820, 215, 172
    pad_x = 42
    step = (w - pad_x * 2) / max(len(counts) - 1, 1)

    plants = []
    for i, c in enumerate(counts):
        x = round(pad_x + i * step)
        plants.append(_soft_flower_svg(x, base_y, c, i, t))

    border_rect = (
        f'  <rect x="0.6" y="0.6" width="{w - 1.2:.1f}" height="{h - 1.2:.1f}" rx="23.5" ry="23.5" '
        f'fill="none" stroke="{t["card_stroke"]}" stroke-width="1.2" />\n'
        if t["card_stroke"]
        else ""
    )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="100%">
  <defs>
    <linearGradient id="gardenBg" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="{t["garden_bg1"]}" />
      <stop offset="100%" stop-color="{t["garden_bg2"]}" />
    </linearGradient>
    <clipPath id="gardenClip">
      <rect width="{w}" height="{h}" rx="24" ry="24" />
    </clipPath>
  </defs>
  <style>
    .t1 {{ font-family: ui-rounded, "Nunito", "Segoe UI", system-ui, sans-serif; font-size: 14px; font-weight: 700; fill: {t["garden_title"]}; }}
    .t2 {{ font-family: ui-rounded, "Nunito", "Segoe UI", system-ui, sans-serif; font-size: 11.5px; font-weight: 500; fill: {t["garden_sub"]}; }}
    .lg {{ font-family: ui-rounded, "Nunito", "Segoe UI", system-ui, sans-serif; font-size: 11px; fill: {t["garden_lg"]}; }}
    @keyframes sway {{ 0%, 100% {{ transform: rotate(-4deg); }} 50% {{ transform: rotate(4.5deg); }} }}
    @keyframes swayGentle {{ 0%, 100% {{ transform: rotate(-2.5deg); }} 50% {{ transform: rotate(3deg); }} }}
    @keyframes firefly {{ 0%, 100% {{ opacity: 0.2; transform: translate(0, 0) scale(0.8); }} 50% {{ opacity: 1; transform: translate(6px, -8px) scale(1.25); }} }}
    @keyframes petalFloat {{ 0% {{ transform: translate(0, 0) rotate(0deg); opacity: 0; }} 18% {{ opacity: 0.9; }} 85% {{ opacity: 0.8; }} 100% {{ transform: translate(48px, 65px) rotate(180deg); opacity: 0; }} }}
    .stem-sway {{ animation: sway 3.6s ease-in-out infinite; transform-box: fill-box; transform-origin: bottom center; }}
    .stem-gentle {{ animation: swayGentle 4.2s ease-in-out infinite; transform-box: fill-box; transform-origin: bottom center; }}
    .ff {{ animation: firefly 3.2s ease-in-out infinite; }}
    .pf {{ animation: petalFloat 6.2s linear infinite; }}
  </style>
  <g clip-path="url(#gardenClip)">
    <rect width="{w}" height="{h}" fill="url(#gardenBg)" />
    <text x="28" y="34" class="t1">✿ Sakura Katkı Bahçem</text>
    <text x="{w - 28}" y="34" text-anchor="end" class="t2">Her çiçek gerçek commit sayına göre büyür (Son 24 Gün)</text>
    <circle cx="150" cy="64" r="2.2" fill="{t["ff1"]}" class="ff" />
    <circle cx="410" cy="52" r="2.5" fill="{t["ff2"]}" class="ff" style="animation-delay:1.1s" />
    <circle cx="650" cy="68" r="2.2" fill="{t["ff1"]}" class="ff" style="animation-delay:0.6s" />
    <text x="230" y="55" font-size="12" fill="{t["pf1"]}" class="pf">✿</text>
    <text x="540" y="48" font-size="11" fill="{t["pf2"]}" class="pf" style="animation-delay:2.6s">❀</text>
    <path d="M 0 {base_y} Q 205 {base_y - 8} 410 {base_y} T {w} {base_y} L {w} {h} L 0 {h} Z" fill="{t["ground_fill"]}" />
    <line x1="22" y1="{base_y}" x2="{w - 22}" y2="{base_y}" stroke="{t["ground_line"]}" stroke-width="1.5" stroke-linecap="round" />
    {"".join(plants)}
    <g class="lg">
      <circle cx="36" cy="196" r="3" fill="{t["seed"]}" />
      <text x="45" y="200">0 katkı</text>
      <circle cx="110" cy="196" r="3.5" fill="{t["leaf"]}" />
      <text x="119" y="200">Az (filiz)</text>
      <circle cx="195" cy="196" r="4" fill="{t["bud_lav"]}" />
      <text x="204" y="200">Orta (tomurcuk)</text>
      <circle cx="312" cy="196" r="4.5" fill="{t["petal_big"]}" />
      <text x="322" y="200">Çok (açmış sakura ✿)</text>
    </g>
  </g>
{border_rect}</svg>
"""


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    days, total_year = get_contribution_days()
    summary = fetch_profile_summary(USERNAME)

    wave_path = os.path.join(OUT_DIR, "activity-wave.svg")
    wave_light_path = os.path.join(OUT_DIR, "activity-wave-light.svg")
    bar_path = os.path.join(OUT_DIR, "contribution-bar.svg")
    bar_light_path = os.path.join(OUT_DIR, "contribution-bar-light.svg")

    if TOKEN or not os.path.exists(wave_path):
        with open(wave_path, "w", encoding="utf-8") as f:
            f.write(generate_activity_wave_svg(days, total_year, theme="dark"))
        with open(wave_light_path, "w", encoding="utf-8") as f:
            f.write(generate_activity_wave_svg(days, total_year, theme="light"))
    else:
        try:
            with open(wave_path, "r", encoding="utf-8") as f:
                txt = f.read()
            if "Yıllık: " in txt:
                total_year = int(txt.split("Yıllık: ")[1].split("<")[0].strip())
        except Exception:
            pass

    with open(bar_path, "w", encoding="utf-8") as f:
        f.write(generate_contribution_bar_svg(days, theme="dark"))
    with open(bar_light_path, "w", encoding="utf-8") as f:
        f.write(generate_contribution_bar_svg(days, theme="light"))

    with open(os.path.join(OUT_DIR, "stats-card.svg"), "w", encoding="utf-8") as f:
        f.write(generate_stats_card_svg(summary, total_year, theme="dark"))
    with open(os.path.join(OUT_DIR, "stats-card-light.svg"), "w", encoding="utf-8") as f:
        f.write(generate_stats_card_svg(summary, total_year, theme="light"))

    print(f"Generated dark & light SVGs for {USERNAME}: repos={summary['public_repos']}, total_year={total_year}")


if __name__ == "__main__":
    main()
