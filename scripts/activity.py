import json, subprocess, datetime, itertools, pathlib, xml.etree.ElementTree as ET
query = '''{user(login:"mohammadbharmal36-oss"){
repositories(privacy:PUBLIC,ownerAffiliations:OWNER){totalCount}
contributionsCollection{contributionCalendar{weeks{contributionDays{date contributionCount}}}}
}}'''
user = json.loads(subprocess.check_output(['gh','api','graphql','-f','query='+query]))['data']['user']
weeks = user['contributionsCollection']['contributionCalendar']['weeks']
days = [d for w in weeks for d in w['contributionDays']][-365:]
assert len(days)==365
counts = [d['contributionCount'] for d in days]
runs = [len(list(group)) for active,group in itertools.groupby(counts, bool) if active]
current = runs[-1] if any(counts[-2:]) else 0
metrics = [('Contributions',sum(counts)),('Public repos',user['repositories']['totalCount']),('Active days',sum(map(bool,counts))),('Current streak',current),('Best streak',max(runs,default=0))]
print(metrics)
s = ['''<svg xmlns="http://www.w3.org/2000/svg" width="1100" height="396" viewBox="0 0 1100 396">
<defs><linearGradient id="bg"><stop stop-color="#070e20"/><stop offset="1" stop-color="#211544"/></linearGradient>
<linearGradient id="light"><stop stop-color="#50fff0"/><stop offset="1" stop-color="#b37aff"/></linearGradient></defs>
<style>text{font-family:Arial,sans-serif;fill:#c4cbe7;font-size:18px}.num{font-size:42px;font-weight:bold;fill:url(#light)}
@media(prefers-reduced-motion:no-preference){.lit{animation:shine 7s infinite ease-in-out}@keyframes shine{0%,22%,100%{filter:brightness(1)}11%{filter:brightness(1.8)}}}</style>
<rect width="1100" height="396" rx="18" fill="url(#bg)"/>
<path d="M35 125H1065" stroke="url(#light)" opacity=".5"/>''']
for i,(label,n) in enumerate(metrics):
    x=118+i*216
    value=str(n)+('d' if i>=3 else '')
    s.append(f'<text x="{x}" y="62" text-anchor="middle" class="num">{value}</text><text x="{x}" y="95" text-anchor="middle">{label}</text>')
palette=['#232947','#5444ae','#8866f8','#4ca8ff','#52f4dc']
start=datetime.date.fromisoformat(days[0]['date'])
offset=(start.weekday()+1)%7
for i,d in enumerate(days):
    date=datetime.date.fromisoformat(d['date'])
    col,row=divmod(i+offset,7)
    x=72+19*col
    if date.day==1 and col<52:
        s.append(f'<text x="{x}" y="164">{date:%b}</text>')
    if col==1 and row in [1,3,5]:
        s.append(f'<text x="19" y="{192+19*row}">{date:%a}</text>')
    n=counts[i]
    color=palette[sum(n>=a for a in [1,3,6,10])]
    anim=f'class="lit" style="animation-delay:{col*.1-6:.1f}s"' if n else ''
    s.append(f'<rect x="{x}" y="{178+19*row}" width="15" height="15" rx="4" fill="{color}" {anim}/>')
s.append(f'<text x="35" y="362">365 days   ·   {start:%d %b %Y} – {date:%d %b %Y}</text><text x="855" y="362">Less</text><text x="1020" y="362">More</text>')
for i,c in enumerate(palette):
    s.append(f'<rect x="{906+i*21}" y="348" width="15" height="15" rx="4" fill="{c}"/>')
svg='\n'.join(s+['</svg>'])
ET.fromstring(svg)
pathlib.Path('assets/activity.svg').write_text(svg)
