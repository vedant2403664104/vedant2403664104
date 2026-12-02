#!/usr/bin/env python3
import datetime as dt, html, json, os, urllib.request
USER = "vedant2403664104"
TOKEN = os.environ["GITHUB_TOKEN"]
BG, PANEL, MUTED, ACCENT = "#1A1B27", "#24283B", "#A9B1D6", "#00D4AA"
BLUE, PURPLE, GREEN = "#7AA2F7", "#BB9AF7", "#9ECE6A"
def api(url, payload=None):
    data = json.dumps(payload).encode() if payload is not None else None
    req = urllib.request.Request(url, data=data, headers={"Authorization":"Bearer "+TOKEN,"Accept":"application/vnd.github+json","Content-Type":"application/json","User-Agent":"profile-analytics"})
    with urllib.request.urlopen(req, timeout=30) as r: return json.loads(r.read())
today = dt.datetime.now(dt.timezone.utc).date()
start = today - dt.timedelta(days=365)
query = "query($login:String!,$from:DateTime!,$to:DateTime!){user(login:$login){contributionsCollection(from:$from,to:$to){totalCommitContributions totalPullRequestContributions totalIssueContributions contributionCalendar{totalContributions weeks{contributionDays{date contributionCount contributionLevel}}}} repositories(first:100,ownerAffiliations:OWNER,privacy:PUBLIC){nodes{stargazerCount}}}}"
data = api("https://api.github.com/graphql", {"query":query,"variables":{"login":USER,"from":start.isoformat()+"T00:00:00Z","to":today.isoformat()+"T23:59:59Z"}})
if data.get("errors") or not data.get("data",{}).get("user"): raise RuntimeError("GitHub GraphQL failed: "+json.dumps(data.get("errors",data)))
u=data["data"]["user"]; c=u["contributionsCollection"]; cal=c["contributionCalendar"]
stars=sum(x["stargazerCount"] for x in u["repositories"]["nodes"])
os.makedirs("assets",exist_ok=True)
items=[("COMMITS",c["totalCommitContributions"],BLUE),("PULL REQUESTS",c["totalPullRequestContributions"],PURPLE),("ISSUES",c["totalIssueContributions"],GREEN),("STARS",stars,ACCENT)]
blocks=[]
for i,(label,value,color) in enumerate(items):
    x,y=28+(i%2)*226,105+(i//2)*76
    blocks.append(f'<rect x="{x}" y="{y}" width="204" height="58" rx="10" fill="{PANEL}"/><text x="{x+15}" y="{y+22}" fill="{MUTED}" font-size="11">{label}</text><text x="{x+15}" y="{y+47}" fill="{color}" font-size="22" font-weight="700">{value:,}</text>')
stats = f'<svg xmlns="http://www.w3.org/2000/svg" width="480" height="285" viewBox="0 0 480 285"><title>Vedant GitHub Statistics</title><rect width="480" height="285" rx="14" fill="{BG}"/><rect x="1" y="1" width="478" height="283" rx="13" fill="none" stroke="#343B59"/><text x="28" y="43" fill="{ACCENT}" font-family="Arial,sans-serif" font-size="21" font-weight="700">GitHub Statistics</text><text x="28" y="68" fill="{MUTED}" font-family="Arial,sans-serif" font-size="12">Rolling 12-month contribution summary</text>{"".join(blocks)}<text x="28" y="267" fill="{MUTED}" font-size="10">Updated {today.isoformat()} · github.com/{USER}</text></svg>'
open("assets/github-stats.svg","w",encoding="utf-8").write(stats)
weeks=cal["weeks"]; cell,gap,left,top=11,3,48,72
width,height=48+len(weeks)*(cell+gap)+18,192
palette={"NONE":"#292E42","FIRST_QUARTILE":"#174C4A","SECOND_QUARTILE":"#13766B","THIRD_QUARTILE":"#13A58F","FOURTH_QUARTILE":ACCENT}
rects=[]; months=[]; previous=None
for wi,w in enumerate(weeks):
    for d in w["contributionDays"]:
        date=dt.date.fromisoformat(d["date"]); x=left+wi*(cell+gap); y=top+date.weekday()*(cell+gap)
        rects.append(f'<rect x="{x}" y="{y}" width="{cell}" height="{cell}" rx="2" fill="{palette.get(d["contributionLevel"],palette["NONE"])}"><title>{html.escape(d["date"])}: {d["contributionCount"]} contributions</title></rect>')
    first=dt.date.fromisoformat(w["contributionDays"][0]["date"])
    if first.month!=previous:
        months.append(f'<text x="{left+wi*(cell+gap)}" y="56" fill="{MUTED}" font-size="10">{first.strftime("%b")}</text>'); previous=first.month
legend="".join(f'<rect x="{width-80+i*14}" y="168" width="10" height="10" rx="2" fill="{color}"/>' for i,color in enumerate(["#292E42","#174C4A","#13766B","#13A58F",ACCENT]))
graph=f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}"><title>GitHub Contribution Activity</title><rect width="100%" height="100%" rx="14" fill="{BG}"/><rect x="1" y="1" width="{width-2}" height="{height-2}" rx="13" fill="none" stroke="#343B59"/><text x="24" y="32" fill="{ACCENT}" font-family="Arial,sans-serif" font-size="18" font-weight="700">Contribution Activity</text><text x="24" y="47" fill="{MUTED}" font-size="10">{cal["totalContributions"]:,} contributions in the last year</text>{"".join(months)}{"".join(rects)}<text x="48" y="177" fill="{MUTED}" font-size="9">Mon</text><text x="{width-115}" y="177" fill="{MUTED}" font-size="9">Less</text>{legend}<text x="{width-16}" y="177" fill="{MUTED}" font-size="9" text-anchor="end">More</text></svg>'
open("assets/contribution-graph.svg","w",encoding="utf-8").write(graph)
print("Generated two self-hosted SVGs. Contributions:",cal["totalContributions"])
