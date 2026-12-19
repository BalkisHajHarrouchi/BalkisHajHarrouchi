"""Generate a rolling 365-day contribution landscape from GitHub's GraphQL API.

Requires no packages. On failure, existing assets are left untouched.
Use --demo only for a separately labeled design sample, never live metrics.
"""
from __future__ import annotations
import argparse
from datetime import datetime, date, timedelta, timezone
import json
import os
from pathlib import Path
import random
from statistics import mean
from urllib.request import Request, urlopen
from math import log1p
from design import C, MONO, SERIF, base, circle, line, poly, svg, txt

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "assets" / "contribution-city.svg"
QUERY = """query($login:String!, $from:DateTime!, $to:DateTime!) {
  user(login:$login) {
    contributionsCollection(from:$from, to:$to) {
      contributionCalendar {
        weeks { contributionDays { date contributionCount } }
      }
    }
  }
}"""

def fetch(login: str, token: str) -> dict[date,int]:
    now = datetime.now(timezone.utc)
    start = (now-timedelta(days=364)).replace(hour=0, minute=0, second=0, microsecond=0)
    body=json.dumps({"query":QUERY,"variables":{"login":login,"from":start.isoformat(),"to":now.isoformat()}}).encode()
    request = Request("https://api.github.com/graphql", data=body, headers={
        "Authorization":f"Bearer {token}", "Content-Type":"application/json",
        "Accept":"application/json", "User-Agent":"neural-atelier-profile"})
    with urlopen(request,timeout=35) as r:
        doc=json.load(r)
    if doc.get("errors"):
        raise RuntimeError("GitHub GraphQL returned an error; check the account and token permissions.")
    user=doc["data"]["user"]
    if not user:
        raise RuntimeError("GitHub account was not found.")
    days={}
    for week in user["contributionsCollection"]["contributionCalendar"]["weeks"]:
        for d in week["contributionDays"]:
            day=date.fromisoformat(d["date"])
            if start.date()<=day<=now.date():
                num=d["contributionCount"]
                if not isinstance(num,int) or num<0:
                    raise RuntimeError("Invalid contribution count.")
                days[day]=num
    # Do not silently turn missing data into a zero-activity day.
    expected={start.date()+timedelta(days=i) for i in range(365)}
    if set(days)!=expected:
        raise RuntimeError("Contribution calendar did not contain the complete requested date window.")
    return days

def project(week,weekday):
    return 132+week*15.3-weekday*12.6, 187+week*3.15+weekday*7.5

def land():
    b=''
    for j in range(7):
        for i in range(53):
            x,y=project(i,j)
            b+=poly([(x,y-4),(x+7,y-1),(x+1,y+3),(x-6,y)],'#231E2D','stroke="#322A3E" stroke-width=".65"')
    return b

def render(days:dict[date,int], demo=False):
    w,h=1000,465
    b=base(w,h)
    b+=txt(38,39,'CONTRIBUTION LANDSCAPE',16,C["lavender"],700,MONO,'letter-spacing="2"')
    if demo:
        b+=txt(956,39,'DEMO · ILLUSTRATIVE DATA',14,C["peach"],700,MONO,'text-anchor="end"')
    else:
        b+=txt(956,39,'ROLLING 365 DAYS',13,C["muted"],400,MONO,'text-anchor="end"')
    b+=line(38,57,962,57)
    start,end=min(days),max(days)
    total=sum(days.values())
    active=sum(x>0 for x in days.values())
    maximum=max(days.values(),default=0)
    b+=txt(38,108,f'{total:,}',34,C['ivory'],400,SERIF)
    b+=txt(38,130,'CONTRIBUTIONS',12,C["muted"],700,MONO,'letter-spacing="1"')
    b+=txt(278,108,f'{active}',34,C['ivory'],400,SERIF)
    b+=txt(278,130,'ACTIVE DAYS',12,C["muted"],700,MONO,'letter-spacing="1"')
    b+=txt(493,108,f'{maximum}',34,C['ivory'],400,SERIF)
    b+=txt(493,130,'BUSIEST DAY COUNT',12,C["muted"],700,MONO,'letter-spacing="1"')
    b+=circle(908,105,22,C["peach"],'opacity=".9"')
    b+=circle(920,96,22,C["bg"])
    rng=random.Random(19)
    for i in range(54):
        b+=circle(rng.randint(626,962),rng.randint(157,278),rng.choice([.55,.7,1]),C['lavender'],'opacity=".4"')
    b+=land()
    # Weeks follow chronological order, days occupy seven parallel rows.
    # Use the actual date offset rather than treating padded calendar days as observations.
    coords=[]
    offset=(start.weekday()+1)%7
    for day,num in days.items():
        idx=(day-start).days+offset
        week,weekday=divmod(idx,7)
        coords.append((week,weekday,num,day))
    if max(w for w,_,_,_ in coords)>=53:
        raise ValueError("Calendar requires more than 53 columns.")
    coords.sort(key=lambda p:project(p[0],p[1])[1])
    shades=[('#4D3D62','#352A47','#AB96CE'),('#654D85','#44345C','#C4B5FD'),('#855C91','#57396A','#F3BBA5'),('#AA796C','#714956','#FAE6D3')]
    for week,day,num,actual in coords:
        if not num: continue
        x,y=project(week,day)
        height=6+56*log1p(num)/log1p(maximum) if maximum else 0
        a,bside,top=shades[0 if num<=2 else 1 if num<=5 else 2 if num<=9 else 3]
        b+=f'<g><title>{actual.isoformat()}: {num} contributions</title>'
        b+=poly([(x-6,y),(x+1,y+3),(x+1,y+3-height),(x-6,y-height)],a)
        b+=poly([(x+1,y+3),(x+7,y-1),(x+7,y-1-height),(x+1,y+3-height)],bside)
        b+=poly([(x-6,y-height),(x+1,y+3-height),(x+7,y-1-height),(x,y-4-height)],top)
        if height>25:
            for hwin in range(8,int(height)-5,10):
                b+=poly([(x-4,y-hwin),(x-1,y+1.2-hwin),(x-1,y-2-hwin),(x-4,y-3.2-hwin)],top,'opacity=".72"')
        b+='</g>'
    b+=line(38,414,962,414)
    b+=txt(38,438,f'{start.isoformat()}  /  {end.isoformat()}',13,C['muted'],400,MONO)
    for i,(label,color) in enumerate([('0','#231E2D'),('1–2','#AB96CE'),('3–5','#C4B5FD'),('6–9','#F3BBA5'),('10+','#FAE6D3')]):
        x=485+i*67
        b+=f'<rect x="{x}" y="426" width="11" height="11" rx="2" fill="{color}"/>'
        b+=txt(x+15,436,label,11,C['muted'],400,MONO)
    b+=txt(957,452,'Height uses a logarithmic scale',12,C['muted'],400,MONO,'text-anchor="end"')
    return svg(w,h,b,'Contribution landscape' + (' (design demo)' if demo else ''),f'{"Illustrative only. " if demo else ""}{total} contributions over {active} days, {start} through {end}. Building height represents contribution count on a logarithmic scale.')

def pending():
    w,h=1000,235
    b=base(w,h)
    b+=txt(40,42,'CONTRIBUTION LANDSCAPE',16,C['lavender'],700,MONO,'letter-spacing="2"')
    b+=line(40,60,960,60)
    b+=txt(40,112,'A city in the making.',36,C['ivory'],400,SERIF)
    b+=txt(40,151,'Real GitHub activity will appear after the first workflow run.',20,C['muted'])
    b+=txt(40,192,'NO ACTIVITY DATA PUBLISHED YET',13,C['peach'],700,MONO,'letter-spacing="1"')
    return svg(w,h,b,'Contribution landscape awaiting its first update','No statistics are shown until GitHub activity is fetched.')

def demo_days():
    rng=random.Random(221)
    end=date(2026,12,19)
    return {end-timedelta(days=i): (rng.randint(1,12) if rng.random()<.47 else 0) for i in range(365)}

if __name__=="__main__":
    p=argparse.ArgumentParser()
    mode=p.add_mutually_exclusive_group()
    mode.add_argument("--demo",action="store_true")
    mode.add_argument("--pending",action="store_true")
    p.add_argument("--output",type=Path)
    args=p.parse_args()
    if args.demo:
        path=args.output or ROOT/"assets"/"demo-city.svg"
        if path.resolve()==OUTPUT.resolve():
            p.error("Illustrative data cannot replace the live contribution asset.")
        content=render(demo_days(),demo=True)
    elif args.pending:
        path=args.output or OUTPUT
        content=pending()
    else:
        path=args.output or OUTPUT
        token=os.environ.get("GH_TOKEN")
        login=os.environ.get("GITHUB_LOGIN")
        if not login or not token:
            p.error("Set GH_TOKEN and GITHUB_LOGIN to fetch GitHub activity.")
        content=render(fetch(login,token))
    path.parent.mkdir(parents=True,exist_ok=True)
    temp=path.with_suffix(".tmp")
    temp.write_text(content,encoding="utf-8")
    temp.replace(path)
