#!/usr/bin/env python3
import datetime as dt, html, json, os, urllib.request
USER="vedant2403664104"; TOKEN=os.environ["GITHUB_TOKEN"]
BG="#1A1B27"; PANEL="#24283B"; PANEL2="#202438"; BORDER="#343B59"; TEXT="#C0CAF5"; MUTED="#A9B1D6"; ACCENT="#00D4AA"
COLORS=["#7AA2F7","#BB9AF7","#9ECE6A","#E0AF68","#7DCFFF","#F7768E","#2AC3DE","#FF9E64"]
def api(payload):
 req=urllib.request.Request("https://api.github.com/graphql",data=json.dumps(payload).encode(),headers={"Authorization":"Bearer "+TOKEN,"Accept":"application/vnd.github+json","Content-Type":"application/json","User-Agent":"profile-analytics-generator"})
 with urllib.request.urlopen(req,timeout=45) as r: return json.loads(r.read())
today=dt.datetime.now(dt.timezone.utc).date(); start=today-dt.timedelta(days=365)
q="""query($login:String!,$from:DateTime!,$to:DateTime!){user(login:$login){contributionsCollection(from:$from,to:$to){totalCommitContributions totalPullRequestContributions totalIssueContributions contributionCalendar{totalContributions weeks{contributionDays{date contributionCount contributionLevel}}}} repositories(first:100,ownerAffiliations:OWNER,privacy:PUBLIC){nodes{name stargazerCount languages(first:10,orderBy:{field:SIZE,direction:DESC}){edges{size node{name}}}}}}}"""
d=api({"query":q,"variables":{"login":USER,"from":start.isoformat()+"T00:00:00Z","to":today.isoformat()+"T23:59:59Z"}})
if d.get("errors") or not d.get("data",{}).get("user"): raise RuntimeError("GitHub API query failed: "+json.dumps(d.get("errors",d)))
u=d["data"]["user"]; c=u["contributionsCollection"]; cal=c["contributionCalendar"]; repos=u["repositories"]["nodes"]
stars=sum(r["stargazerCount"] for r in repos); lang={}
for repo in repos:
 for e in repo["languages"]["edges"]:
  n=e["node"]["name"]; lang[n]=lang.get(n,0)+e["size"]
langs=sorted(lang.items(),key=lambda x:x[1],reverse=True); total=sum(lang.values())
if not langs or total<=0: raise RuntimeError("No public language data returned; refusing to publish false percentages.")
os.makedirs("assets",exist_ok=True)
def tech():
 rows=[]
 for i,(n,size) in enumerate(langs[:8]):
  pct=size/total*100; y=238+i*34; color=COLORS[i%len(COLORS)]
  rows.append(f'<text x="82" y="{y}" fill="{TEXT}" font-size="15">{html.escape(n)}</text><rect x="250" y="{y-13}" width="245" height="11" rx="5" fill="#343B59"/><rect x="250" y="{y-13}" width="{245*pct/100:.2f}" height="11" rx="5" fill="{color}"/><text x="520" y="{y}" text-anchor="end" fill="{color}" font-size="13" font-weight="700">{pct:.1f}%</text>')
 lc=f'<rect x="50" y="150" width="540" height="390" rx="18" fill="{PANEL}" stroke="{BORDER}"/><rect x="50" y="150" width="540" height="5" rx="2" fill="{ACCENT}"/><text x="82" y="195" fill="{TEXT}" font-size="22" font-weight="700">LANGUAGE USAGE</text><text x="82" y="218" fill="{MUTED}" font-size="12">Share of code across public repositories</text>{"".join(rows)}<text x="82" y="510" fill="{MUTED}" font-size="11">GitHub Linguist · {len(repos)} public repositories · {today.isoformat()}</text>'
 groups=[("FRONTEND & UI",["React","Next.js","JavaScript","TypeScript","HTML5","CSS3","Tailwind CSS"]),("BACKEND & APIs",["Node.js","Express.js","Python","Java","Spring Boot","REST APIs"]),("DATABASES & INFRA",["MongoDB","PostgreSQL","Redis","Docker","Kubernetes","Nginx"]),("TOOLS & ENGINEERING",["Git","GitHub Actions","VS Code","IntelliJ IDEA","Postman","CI/CD","Testing"])]
 positions=[(620,150,220),(50,570,220),(620,570,220),(50,825,170)]; cards=[]
 for (title,items),(x,y,h) in zip(groups,positions):
  pills=[]
  for j,item in enumerate(items):
   px=x+26+(j%3)*164; py=y+90+(j//3)*44
   pills.append(f'<rect x="{px}" y="{py-22}" width="148" height="30" rx="9" fill="{PANEL2}" stroke="{BORDER}"/><text x="{px+74}" y="{py-2}" text-anchor="middle" fill="{COLORS[j%len(COLORS)]}" font-size="12">{html.escape(item)}</text>')
  cards.append(f'<rect x="{x}" y="{y}" width="540" height="{h}" rx="18" fill="{PANEL}" stroke="{BORDER}"/><rect x="{x}" y="{y}" width="540" height="5" rx="2" fill="{ACCENT}"/><text x="{x+26}" y="{y+48}" fill="{TEXT}" font-size="19" font-weight="700">{title}</text>{"".join(pills)}')
 return f'<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="1040" viewBox="0 0 1200 1040"><title>Live Technology Stack and Language Usage</title><rect width="1200" height="1040" rx="22" fill="{BG}"/><text x="50" y="62" fill="{ACCENT}" font-size="30" font-weight="700">TECHNOLOGY STACK</text><text x="50" y="91" fill="{MUTED}" font-size="15">Languages, frameworks, infrastructure and engineering tools</text><rect x="50" y="112" width="1100" height="1" fill="{BORDER}"/>{lc}{"".join(cards)}<text x="50" y="1015" fill="{MUTED}" font-size="11">Percentages show repository code size, not skill level. Updated {today.isoformat()}.</text></svg>'
def stats():
 items=[("COMMITS",c["totalCommitContributions"],COLORS[0]),("PULL REQUESTS",c["totalPullRequestContributions"],COLORS[1]),("ISSUES",c["totalIssueContributions"],COLORS[2]),("STARS",stars,ACCENT)]; out=[]
 for i,(n,v,col) in enumerate(items):
  x,y=28+(i%2)*226,105+(i//2)*76
  out.append(f'<rect x="{x}" y="{y}" width="204" height="58" rx="10" fill="{PANEL2}"/><text x="{x+15}" y="{y+22}" fill="{MUTED}" font-size="11">{n}</text><text x="{x+15}" y="{y+47}" fill="{col}" font-size="22" font-weight="700">{v:,}</text>')
 return f'<svg xmlns="http://www.w3.org/2000/svg" width="480" height="285" viewBox="0 0 480 285"><title>GitHub Statistics</title><rect width="480" height="285" rx="14" fill="{BG}"/><rect x="1" y="1" width="478" height="283" rx="13" fill="none" stroke="{BORDER}"/><text x="28" y="43" fill="{ACCENT}" font-size="21" font-weight="700">GitHub Statistics</text><text x="28" y="68" fill="{MUTED}" font-size="12">Rolling 12-month contribution summary</text>{"".join(out)}<text x="28" y="267" fill="{MUTED}" font-size="10">Updated {today.isoformat()} · github.com/{USER}</text></svg>'
def graph():
 weeks=cal["weeks"]; cell,gap,left,top=11,3,48,72; width,height=48+len(weeks)*(cell+gap)+18,192
 levels={"NONE":"#292E42","FIRST_QUARTILE":"#174C4A","SECOND_QUARTILE":"#13766B","THIRD_QUARTILE":"#13A58F","FOURTH_QUARTILE":ACCENT}; rects=[]; months=[]; prev=None
 for wi,w in enumerate(weeks):
  for day in w["contributionDays"]:
   date=dt.date.fromisoformat(day["date"]); x=left+wi*(cell+gap); y=top+date.weekday()*(cell+gap)
   rects.append(f'<rect x="{x}" y="{y}" width="{cell}" height="{cell}" rx="2" fill="{levels.get(day["contributionLevel"],levels["NONE"])}"><title>{html.escape(day["date"])}: {day["contributionCount"]} contributions</title></rect>')
  first=dt.date.fromisoformat(w["contributionDays"][0]["date"])
  if first.month!=prev: months.append(f'<text x="{left+wi*(cell+gap)}" y="56" fill="{MUTED}" font-size="10">{first.strftime("%b")}</text>'); prev=first.month
 legend="".join(f'<rect x="{width-80+i*14}" y="168" width="10" height="10" rx="2" fill="{col}"/>' for i,col in enumerate(["#292E42","#174C4A","#13766B","#13A58F",ACCENT]))
 return f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}"><title>GitHub Contribution Activity</title><rect width="100%" height="100%" rx="14" fill="{BG}"/><rect x="1" y="1" width="{width-2}" height="{height-2}" rx="13" fill="none" stroke="{BORDER}"/><text x="24" y="32" fill="{ACCENT}" font-size="18" font-weight="700">Contribution Activity</text><text x="24" y="47" fill="{MUTED}" font-size="10">{cal["totalContributions"]:,} contributions in the last year</text>{"".join(months)}{"".join(rects)}<text x="48" y="177" fill="{MUTED}" font-size="9">Mon</text><text x="{width-115}" y="177" fill="{MUTED}" font-size="9">Less</text>{legend}<text x="{width-16}" y="177" fill="{MUTED}" font-size="9" text-anchor="end">More</text></svg>'
for path,content in [("assets/tech-stack-visualization.svg",tech()),("assets/github-stats.svg",stats()),("assets/contribution-graph.svg",graph())]:
 open(path,"w",encoding="utf-8").write(content)
print("Language shares: "+", ".join(f"{n} {v/total*100:.1f}%" for n,v in langs[:8]))
print("Contribution total:",cal["totalContributions"])
