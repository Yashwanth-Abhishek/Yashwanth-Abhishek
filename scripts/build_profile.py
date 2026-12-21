"""Create the Crime 101-inspired profile: local cinematic artwork plus actual GitHub activity."""
from __future__ import annotations
import base64
import datetime as dt
import html
import json
import os
from pathlib import Path
import sys
import urllib.request

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "assets"
ART = ASSETS / "art"
DATA = ROOT / "data" / "snapshot.json"
LEVELS = ["NONE", "FIRST_QUARTILE", "SECOND_QUARTILE", "THIRD_QUARTILE", "FOURTH_QUARTILE"]
INK = "#0d1516"
CREAM = "#f0dfb9"
AMBER = "#dfa95b"
MUTED = "#c6bfb0"
RED = "#a94435"
COLORS = ["#29302d", "#77593a", "#b58040", "#dbab5b", "#ffdf92"]

def fetch():
    query = """query($login:String!){user(login:$login){
      contributionsCollection{contributionCalendar{totalContributions weeks{
        contributionDays{date weekday contributionCount contributionLevel}}}}
      repositories(privacy:PUBLIC,ownerAffiliations:OWNER){totalCount}
    }}"""
    payload = json.dumps({"query": query, "variables": {"login": os.getenv("PROFILE_USER", "Yashabhi0")}}).encode()
    req = urllib.request.Request("https://api.github.com/graphql", data=payload, headers={
        "Authorization": "Bearer " + os.environ["GITHUB_TOKEN"],
        "Content-Type": "application/json", "User-Agent": "crime-101-profile-v2"})
    with urllib.request.urlopen(req, timeout=40) as response:
        result = json.load(response)
    if result.get("errors") or not result.get("data", {}).get("user"):
        raise RuntimeError("GitHub API request failed: existing artwork has not been overwritten.")
    return result["data"]["user"]

def art(filename, x, y, w, h, align="xMidYMid"):
    b64 = base64.b64encode((ART / filename).read_bytes()).decode()
    return f'<image x="{x}" y="{y}" width="{w}" height="{h}" preserveAspectRatio="{align} slice" xlink:href="data:image/jpeg;base64,{b64}"/>'

def txt(x,y,s,size=20,color=CREAM,bold=False,condensed=False,spacing=0):
    font = "'Oswald', 'Arial Narrow', 'Liberation Sans Narrow', 'DejaVu Sans', sans-serif" if condensed else "'DejaVu Sans', Arial, sans-serif"
    return f'<text x="{x}" y="{y}" font-family="{font}" font-size="{size}" font-weight="{700 if bold else 400}" letter-spacing="{spacing}" fill="{color}">{html.escape(str(s))}</text>'

def svg(w,h,o):
    return f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{w}" height="{h}" viewBox="0 0 {w} {h}"><defs><linearGradient id="fade"><stop stop-color="#101717"/><stop offset=".55" stop-color="#101717"/><stop offset="1" stop-color="#101717" stop-opacity="0"/></linearGradient><linearGradient id="base" x2="0" y2="1"><stop stop-color="#080e10" stop-opacity=".47"/><stop offset="1" stop-color="#080e10" stop-opacity=".96"/></linearGradient></defs><rect width="{w}" height="{h}" fill="{INK}"/>{o}</svg>'

def edge(y,w=1200):
    return f'<path d="M0 {y}H{w}" stroke="#b98547" stroke-width="2"/>'

def activity(user):
    cal=user["contributionsCollection"]["contributionCalendar"]
    weeks=cal["weeks"]
    days=sorted((d for week in weeks for d in week["contributionDays"]),key=lambda d:d["date"])
    active=sum(d["contributionCount"]>0 for d in days)
    streak=longest=0
    previous=None
    for d in days:
        day=dt.date.fromisoformat(d["date"])
        if d["contributionCount"]:
            streak=streak+1 if previous and day==previous+dt.timedelta(days=1) else 1
        else:
            streak=0
        longest=max(longest,streak)
        previous=day
    w,h=1200,408
    o=art("freeway.jpg",0,0,w,h,"xMidYMid")+'<rect width="1200" height="408" fill="url(#base)"/>'
    o+=txt(34,55,"THE 101 — ACTIVITY REPORT",40,CREAM,True,True,1)
    o+='<path d="M34 67H291" stroke="#b94031" stroke-width="3"/>'
    o+=txt(35,91,"ROLLING YEAR  /  GITHUB CONTRIBUTIONS",15,CREAM,True,False,1.3)
    for i,(label,value) in enumerate(zip(["CONTRIBUTIONS","ACTIVE DAYS","LONGEST STREAK","PUBLIC REPOS"],[cal["totalContributions"],active,longest,user["repositories"]["totalCount"]])):
        x=35+i*295
        o+=txt(x,135,f"{value:,}",34,AMBER,True,True)
        o+=txt(x,158,label,14,CREAM,True,False,.8)
    o+='<rect x="24" y="174" width="1152" height="169" rx="3" fill="#0b1112" fill-opacity=".76" stroke="#886b4b" stroke-opacity=".7"/>'
    # Calendar is real data. Graph fills the width, so all 53/54 weeks are readable.
    left=72; step=1090/max(53,len(weeks)); last_month=None
    for i,week in enumerate(weeks):
        x=left+i*step
        for d in week["contributionDays"]:
            date=dt.date.fromisoformat(d["date"])
            month=(date.year,date.month)
            if month!=last_month:
                # Skip the leading partial month to prevent overlapping labels.
                if i>0 or date.day<=7:
                    o+=txt(x,195,date.strftime("%b"),12,MUTED)
                last_month=month
            y=203+d["weekday"]*17.5
            lev=LEVELS.index(d["contributionLevel"])
            count=d["contributionCount"]
            o+=f'<rect x="{x:.2f}" y="{y:.2f}" width="{step-3:.2f}" height="14.5" rx="1.8" fill="{COLORS[lev]}" stroke="#ad8962" stroke-opacity=".14"><title>{d["date"]}: {count} contributions</title></rect>'
    for i,label in enumerate(["Sun","Mon","Tue","Wed","Thu","Fri","Sat"]):
        if i in (1,3,5): o+=txt(36,214+i*17.5,label,11,MUTED)
    o+=txt(36,337,days[0]["date"]+"  —  "+days[-1]["date"],12,MUTED)
    o+=txt(935,337,"LESS",11,MUTED)
    for i,c in enumerate(COLORS): o+=f'<rect x="{979+i*22}" y="326" width="18" height="12" fill="{c}" rx="1"/>'
    o+=txt(1096,337,"MORE",11,MUTED)
    o+='<rect x="0" y="355" width="1200" height="53" fill="#11191a" fill-opacity=".9"/><path d="M0 362H1200M0 401H1200" stroke="#9e8358" stroke-width="2"/><path d="M0 381H1200" stroke="#bdab70" stroke-width="1.5" stroke-dasharray="27 17" opacity=".6"/>'
    # A side-view Camaro-inspired illustration, animated using CSS only.
    o+='''<style>.car{animation:drive 14s linear infinite}@keyframes drive{from{transform:translateX(0px)}to{transform:translateX(1010px)}}.tail{animation:glow 2s ease-in-out infinite alternate}@keyframes glow{to{opacity:.4}}@media(prefers-reduced-motion:reduce){.car,.tail{animation:none}}</style>
    <g class="car"><g transform="translate(42 364)">
      <path class="tail" d="M-30 23H0M-16 27H1" stroke="#ff6148" stroke-width="2"/>
      <path d="M0 26L7 13 25 12 39 3 72 4 88 14 116 18 121 26V30H0Z" fill="#28493d" stroke="#d7c2a0" stroke-width="1.5"/>
      <path d="M28 12L41 6H70L83 14H28Z" fill="#10191d" stroke="#8a9c95"/>
      <path d="M8 19H113M85 15L85 26" stroke="#698575" stroke-width="1.2"/>
      <circle cx="23" cy="29" r="8" fill="#080e10" stroke="#aa9e83" stroke-width="2"/><circle cx="99" cy="29" r="8" fill="#080e10" stroke="#aa9e83" stroke-width="2"/>
      <path d="M2 21H9" stroke="#ed523e" stroke-width="4"/><path d="M112 20H118" stroke="#ffe1a0" stroke-width="4"/>
    </g></g>'''
    o+=edge(1)+edge(407)
    (ASSETS/"v2-activity.svg").write_text(svg(w,h,o),encoding="utf-8")

def static():
    out=ROOT/"design"
    out.mkdir(exist_ok=True)
    def write(name,w,h,o): (out/(name+".svg")).write_text(svg(w,h,o+edge(1)+edge(h-1)),encoding="utf-8")
    # Original cinematic compositions reproduce the chosen visual language, not an external studio poster.
    o=art("dossier.jpg",960,0,240,155,"xMaxYMid")+'<rect width="1200" height="155" fill="url(#fade)"/>'
    o+=txt(34,70,"THE PROFILE",47,CREAM,True,True,1)
    o+='<path d="M306 30V125" stroke="#a94435" stroke-width="3"/>'
    o+=txt(334,48,"B.TECH DATA SCIENCE UNDERGRADUATE",23,CREAM,True,True,.7)
    o+=txt(334,79,"MLR Institute of Technology",20,MUTED)
    o+=txt(334,111,"Agentic AI  /  NLP  /  Data science  /  Software engineering",18,CREAM)
    write("v2-profile",1200,155,o)
    o=txt(34,54,"CASE FILES",44,CREAM,True,True,1)+'<path d="M310 40H1165" stroke="#a94435" stroke-width="2"/>'
    write("v2-case-files",1200,75,o)
    projects=[
      ("spawn","SPAWN","DEVELOPER AUTOMATION / PYTHON CLI",["Initialize projects, Git and virtual","environments from a local CLI."]),
      ("re-exist","RE:EXIST","AGENTIC AI / RESEARCH & DISCOVERY",["Find problems worth solving and","open-source projects worth reviving."]),
      ("medpfp","MedPFP","HEALTHCARE / NLP / DATA",["Address fragmented patient records","through healthcare-focused software."]),
      ("prism","PRism","AI AGENTS / RAG / CODE REVIEW",["Analyze pull requests, security issues","and code changes with AI agents."]),
    ]
    for name,title,subtitle,lines in projects:
        o=art(name+".jpg",440,0,760,185,"xMidYMid")+'<rect width="1200" height="185" fill="url(#fade)"/>'
        o+='<path d="M29 28V153" stroke="#a94435" stroke-width="4"/>'
        o+=txt(48,61,title,43,CREAM,True,True,1)
        o+=txt(48,91,subtitle,17,AMBER,True,True,.5)
        for i,l in enumerate(lines): o+=txt(48,123+24*i,l,18,CREAM)
        o+=txt(1000,166,"VIEW REPOSITORY  ›",15,CREAM,True,True,.5)
        write("v2-"+name,1200,185,o)
    o=art("toolkit.jpg",923,0,277,195,"xMidYMid")+'<rect width="1200" height="195" fill="url(#fade)"/>'
    o+=txt(34,54,"THE TOOLKIT",43,CREAM,True,True,1)
    o+='<path d="M34 65H263" stroke="#a94435" stroke-width="3"/>'
    o+=txt(34,97,"LANGUAGES",16,AMBER,True,True,1)+txt(218,97,"Python  /  C",21,CREAM,True)
    o+=txt(34,133,"AI & DATA",16,AMBER,True,True,1)+txt(218,133,"Agentic AI  /  NLP  /  Data Science  /  Prompt Engineering",20,CREAM)
    o+=txt(34,169,"TOOLS",16,AMBER,True,True,1)+txt(218,169,"Git  /  GitHub  /  VS Code  /  Cursor",20,CREAM)
    write("v2-toolkit",1200,195,o)

if __name__=="__main__":
    if "--static" in sys.argv:
        static()
    elif "--offline" in sys.argv:
        activity(json.loads(DATA.read_text()))
    else:
        activity(fetch())
