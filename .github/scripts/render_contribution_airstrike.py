import json
import os
import urllib.request
import xml.sax.saxutils as xml
from datetime import datetime, timezone, date, timedelta

USERNAME = os.environ.get("GITHUB_USERNAME", "vedant2403664104")
TOKEN = os.environ["GH_TOKEN"]

query = """query($login: String!) {
  user(login: $login) {
    contributionsCollection {
      contributionCalendar {
        totalContributions
        weeks {
          contributionDays { date contributionCount contributionLevel }
        }
      }
    }
  }
}"""
payload = json.dumps({"query": query, "variables": {"login": USERNAME}}).encode()
request = urllib.request.Request(
    "https://api.github.com/graphql", data=payload,
    headers={"Authorization": f"Bearer {TOKEN}", "Content-Type": "application/json",
             "User-Agent": "terminal-contribution-matrix"},
)
with urllib.request.urlopen(request, timeout=30) as response:
    result = json.load(response)
if result.get("errors"):
    raise RuntimeError(json.dumps(result["errors"]))
calendar = result["data"]["user"]["contributionsCollection"]["contributionCalendar"]
weeks = calendar["weeks"]
days = [day for week in weeks for day in week["contributionDays"]]
total = calendar["totalContributions"]

def esc(value):
    return xml.escape(str(value))

# GitHub contribution intensity is preserved; the animation is only an overlay.
colors = {
    "NONE": "#0b1718",
    "FIRST_QUARTILE": "#0e5a3b",
    "SECOND_QUARTILE": "#087b4b",
    "THIRD_QUARTILE": "#0abf68",
    "FOURTH_QUARTILE": "#39f58a",
}
width, height = 1200, 360
left, top, cell, step = 105, 128, 13, 20
parts = [
    f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" aria-labelledby="title desc">',
    '<title id="title">CLI Terminal Contribution Matrix</title>',
    '<desc id="desc">A Sunday-first CLI terminal rendering of the exact GitHub contribution calendar. Each date and intensity is sourced directly from GitHub GraphQL contribution data; animation is a visual overlay only.</desc>',
    """<defs>
      <linearGradient id="bg" x2="0" y2="1"><stop stop-color="#07100f"/><stop offset="1" stop-color="#020706"/></linearGradient>
      <linearGradient id="edge" x2="1" y2="1"><stop stop-color="#00f5a0"/><stop offset="1" stop-color="#00b8d9"/></linearGradient>
      <filter id="glow"><feGaussianBlur stdDeviation="3" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
      <clipPath id="gridclip"><rect x="96" y="116" width="1085" height="158" rx="5"/></clipPath>
    </defs>""",
    '<rect x="5" y="5" width="1190" height="350" rx="14" fill="url(#bg)" stroke="url(#edge)" stroke-width="1.4"/>',
    '<path d="M6 45H1194" stroke="#155849" stroke-width="1"/>',
    '<circle cx="28" cy="25" r="5" fill="#ff5f57"/><circle cx="46" cy="25" r="5" fill="#febc2e"/><circle cx="64" cy="25" r="5" fill="#28c840"/>',
    f'<text x="86" y="31" fill="#37f59a" font-family="monospace" font-size="17">vedant@github:~$</text>',
    '<text x="267" y="31" fill="#d8f7ec" font-family="monospace" font-size="17">CLI TERMINAL CONTRIBUTION MATRIX</text>',
    '<rect x="665" y="15" width="9" height="20" fill="#39f58a"><animate attributeName="opacity" values="1;0;1" dur="1s" repeatCount="indefinite"/></rect>',
    '<text x="1168" y="30" text-anchor="end" fill="#22cfa1" font-family="monospace" font-size="11">[ LIVE PROFILE DATA ]</text>',
    f'<text x="30" y="78" fill="#8aa99d" font-family="monospace" font-size="11">$ github contributions --user {esc(USERNAME)}</text>',
    f'<text x="30" y="105" fill="#e4fff2" font-family="monospace" font-size="16">TOTAL CONTRIBUTIONS  <tspan fill="#39f58a" font-weight="bold">{total:,}</tspan></text>',
    '<text x="1168" y="105" text-anchor="end" fill="#7bd9bd" font-family="monospace" font-size="11">OUTPUT: CONTRIBUTION_CALENDAR.JSON</text>',
]
# Month labels and weekday labels.
for label, row in [("MON", 1), ("WED", 3), ("FRI", 5)]:
    parts.append(f'<text x="82" y="{top + row*step + 10}" text-anchor="end" fill="#638b7c" font-family="monospace" font-size="10">{label}</text>')
last_month = None
for wi, week in enumerate(weeks):
    week_days = week["contributionDays"]
    if not week_days:
        continue
    month_key = week_days[0]["date"][:7]
    if month_key != last_month:
        dt = datetime.strptime(week_days[0]["date"], "%Y-%m-%d")
        parts.append(f'<text x="{left + wi*step}" y="119" fill="#7fc8aa" font-family="monospace" font-size="10">{dt.strftime("%b").upper()}</text>')
        last_month = month_key
    for day in week_days:
        dt = datetime.strptime(day["date"], "%Y-%m-%d").date()
        x, y = left + wi*step, top + ((dt.weekday() + 1) % 7)*step
        count = int(day["contributionCount"])
        fill = colors.get(day["contributionLevel"], colors["NONE"])
        parts.append(f'<rect x="{x}" y="{y}" width="{cell}" height="{cell}" rx="2.5" fill="{fill}" stroke="#17382d" stroke-width=".55"><title>{esc(day["date"])}: {count} contributions</title></rect>')

# Moving terminal scanline; it never changes or obscures the contribution values.
parts.append('''<g clip-path="url(#gridclip)" opacity=".52">
  <rect x="96" y="116" width="1085" height="2" fill="#54ffc0" filter="url(#glow)">
    <animate attributeName="y" values="116;274;116" dur="5.5s" repeatCount="indefinite"/>
  </rect>
</g>
<path d="M28 294H1172" stroke="#164c3a" stroke-width="1"/>''')
parts.append(f'<text x="30" y="319" fill="#39f58a" font-family="monospace" font-size="12">[ OK ] FETCHED {len(days)} DAYS</text>')
parts.append(f'<text x="330" y="319" fill="#39f58a" font-family="monospace" font-size="12">[ OK ] {total:,} CONTRIBUTIONS PARSED</text>')
parts.append(f'<text x="735" y="319" fill="#7fc8aa" font-family="monospace" font-size="11">SYNCED {datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")}</text>')
parts.append('<text x="30" y="341" fill="#b4d6c8" font-family="monospace" font-size="11">$ keep-building <tspan fill="#39f58a">--no-shortcuts</tspan></text>')
parts.append('<text x="1170" y="341" text-anchor="end" fill="#39f58a" font-family="monospace" font-size="11">SYSTEM READY <tspan><animate attributeName="opacity" values="1;0;1" dur="1.2s" repeatCount="indefinite"/>▌</tspan></text>')
parts.append('</svg>')
os.makedirs("assets", exist_ok=True)
with open("assets/contribution-airstrike.svg", "w", encoding="utf-8") as output:
    output.write("\n".join(parts))
print(f"Rendered terminal matrix: {len(weeks)} weeks, {len(days)} days, {total} contributions for {USERNAME}.")
