import json
import os
import urllib.request
import xml.sax.saxutils as xml
from datetime import datetime, timezone

USERNAME = os.environ.get("GITHUB_USERNAME", "vedant2403664104")
TOKEN = os.environ["GH_TOKEN"]

query = '''query($login: String!) {
  user(login: $login) {
    contributionsCollection {
      contributionCalendar {
        totalContributions
        weeks {
          contributionDays {
            date
            contributionCount
            contributionLevel
          }
        }
      }
    }
  }
}'''
payload = json.dumps({"query": query, "variables": {"login": USERNAME}}).encode()
request = urllib.request.Request(
    "https://api.github.com/graphql",
    data=payload,
    headers={"Authorization": f"Bearer {TOKEN}", "Content-Type": "application/json", "User-Agent": "contribution-airstrike"},
)
with urllib.request.urlopen(request, timeout=30) as response:
    result = json.load(response)
if result.get("errors"):
    raise RuntimeError(json.dumps(result["errors"]))
calendar = result["data"]["user"]["contributionsCollection"]["contributionCalendar"]
weeks = calendar["weeks"]

def esc(value):
    return xml.escape(str(value))

colors = {
    "FIRST_QUARTILE": "#0e665b",
    "SECOND_QUARTILE": "#159b78",
    "THIRD_QUARTILE": "#35d399",
    "FOURTH_QUARTILE": "#75f0b0",
    "NONE": "#102331",
}
cell = 13
step = 17
left = 48
top = 86
width = 1000
height = 260
total = calendar["totalContributions"]
parts = [
    f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" aria-labelledby="title desc">',
    '<title id="title">Live GitHub contribution airstrike</title>',
    '<desc id="desc">Actual GitHub contribution calendar rendered as an arcade grid, with an animated fighter jet and glowing shots flying over it.</desc>',
    '<defs><linearGradient id="bg" x2="0" y2="1"><stop stop-color="#07111d"/><stop offset="1" stop-color="#03070d"/></linearGradient><linearGradient id="jet" x2="1" y2="1"><stop stop-color="#f5fbff"/><stop offset=".45" stop-color="#55e9f2"/><stop offset="1" stop-color="#1686a8"/></linearGradient><filter id="glow"><feGaussianBlur stdDeviation="3" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter></defs>',
    '<rect width="1000" height="260" rx="16" fill="url(#bg)" stroke="#1c4054"/>',
    '<text x="26" y="30" fill="#5ce8ef" font-family="monospace" font-size="13" letter-spacing="3">CONTRIBUTION AIRSTRIKE // LIVE DATA</text>',
    f'<text x="974" y="30" text-anchor="end" fill="#8aa8b8" font-family="monospace" font-size="11">{total:,} CONTRIBUTIONS</text>',
]
# Weekday labels and month labels, followed by actual day cells.
for label, row in [("MON", 1), ("WED", 3), ("FRI", 5)]:
    parts.append(f'<text x="{left-12}" y="{top+row*step+10}" text-anchor="end" fill="#6e8798" font-family="monospace" font-size="8">{label}</text>')
last_month = None
for wi, week in enumerate(weeks):
    days = week["contributionDays"]
    if not days:
        continue
    month = days[0]["date"][:7]
    if month != last_month:
        dt = datetime.strptime(days[0]["date"], "%Y-%m-%d")
        parts.append(f'<text x="{left+wi*step}" y="56" fill="#8aa8b8" font-family="monospace" font-size="9">{dt.strftime("%b").upper()}</text>')
        last_month = month
    for day in days:
        date = datetime.strptime(day["date"], "%Y-%m-%d").date()
        x = left + wi * step
        y = top + date.weekday() * step
        level = day["contributionLevel"]
        fill = colors.get(level, colors["NONE"])
        count = int(day["contributionCount"])
        parts.append(f'<rect x="{x}" y="{y}" width="{cell}" height="{cell}" rx="3" fill="{fill}" stroke="#17394a" stroke-width=".5"><title>{esc(day["date"])}: {count} contributions</title></rect>')
# Animated jet makes repeated passes over the real data cells.
parts.append('''<path d="M-100 68 Q380 8 1100 66" fill="none" stroke="#3ee6ef" stroke-width="1.2" stroke-dasharray="4 9" opacity=".38"/>
<g filter="url(#glow)"><g><animateMotion dur="8s" repeatCount="indefinite" path="M-110 65 Q390 2 1110 68"/><g transform="rotate(4)"><path d="M-32 0 L-5 -8 L8 -27 L16 -28 L13 -8 L39 -2 L39 2 L13 8 L16 28 L8 27 L-5 8 Z" fill="url(#jet)" stroke="#d9ffff" stroke-width="1.2"/><path d="M-24 0H31" stroke="#fff" stroke-width="1.2"/><path d="M-25 -2L-43 -8L-36 0L-43 8L-25 2Z" fill="#ffb84d"/><circle cx="4" cy="0" r="3" fill="#fff"/></g></g></g>''')
# Ammunition drops and impact pulses are deliberately decorative; the underlying cells remain real.
for i, x in enumerate((left + 9*step, left + 25*step, left + 41*step)):
    delay = i * 0.55
    parts.append(f'''<g filter="url(#glow)"><circle cx="{x}" cy="68" r="2.8" fill="#fff2a1"><animate attributeName="cy" values="68;190;68" dur="1.5s" begin="{delay}s" repeatCount="indefinite"/><animate attributeName="opacity" values="1;1;0" dur="1.5s" begin="{delay}s" repeatCount="indefinite"/></circle><circle cx="{x}" cy="153" r="3" fill="none" stroke="#ffbd59" stroke-width="2"><animate attributeName="r" values="2;18;2" dur="1.5s" begin="{delay}s" repeatCount="indefinite"/><animate attributeName="opacity" values="0;1;0" dur="1.5s" begin="{delay}s" repeatCount="indefinite"/></circle></g>''')
parts.append(f'<text x="26" y="238" fill="#7895a8" font-family="monospace" font-size="9" letter-spacing="2">PILOT: {esc(USERNAME.upper())}</text>')
parts.append(f'<text x="974" y="238" text-anchor="end" fill="#5ce8a8" font-family="monospace" font-size="9">SYNCED {datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")}</text>')
parts.append('</svg>')
os.makedirs("assets", exist_ok=True)
with open("assets/contribution-airstrike.svg", "w", encoding="utf-8") as output:
    output.write("\n".join(parts))
print(f"Rendered {len(weeks)} weeks and {total} contributions for {USERNAME}.")
