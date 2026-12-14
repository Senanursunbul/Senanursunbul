import datetime
import json
import os
import urllib.request

USERNAME = os.environ.get("GITHUB_USERNAME", "Senanursunbul")
TOKEN = os.environ.get("GITHUB_TOKEN", "")
OUT_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "assets")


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

    req = urllib.request.Request(
        f"https://api.github.com/users/{username}/events/public?per_page=100",
        headers={"User-Agent": "pastel-profile-generator"},
    )
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            events = json.loads(resp.read().decode("utf-8"))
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

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="100%">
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
    return svg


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

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{width}">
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
    return svg


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    days, total_year = get_contribution_days()
    with open(os.path.join(OUT_DIR, "activity-wave.svg"), "w", encoding="utf-8") as f:
        f.write(generate_activity_wave_svg(days, total_year))
    with open(os.path.join(OUT_DIR, "contribution-bar.svg"), "w", encoding="utf-8") as f:
        f.write(generate_contribution_bar_svg(days))
    print(f"Generated SVGs for {USERNAME}: {len(days)} days, total={total_year}")


if __name__ == "__main__":
    main()
