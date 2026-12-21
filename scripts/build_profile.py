"""Render self-contained profile art with Python stdlib; fetch live public GitHub data."""
import datetime as dt
import html
import json
import os
from pathlib import Path
import sys
import urllib.request

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "assets"
ASSETS.mkdir(exist_ok=True)
USERNAME = os.environ.get("PROFILE_USER", "Yashabhi0")
PALETTE = ["#263638", "#405B50", "#778759", "#BA9957", "#E4B15B"]
LEVELS = ["NONE", "FIRST_QUARTILE", "SECOND_QUARTILE", "THIRD_QUARTILE", "FOURTH_QUARTILE"]

def fetch():
    query = """query($login:String!){user(login:$login){
      contributionsCollection{contributionCalendar{totalContributions weeks{
        contributionDays{date weekday contributionCount contributionLevel}}}}
      repositories(privacy:PUBLIC,ownerAffiliations:OWNER){totalCount}
    }}"""
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": query, "variables": {"login": USERNAME}}).encode(),
        headers={"Authorization": "Bearer " + os.environ["GITHUB_TOKEN"],
                 "User-Agent": "crime-101-profile", "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=40) as response:
        result = json.load(response)
    if result.get("errors") or not result.get("data", {}).get("user"):
        raise RuntimeError("GitHub API returned errors; retaining previous assets")
    return result["data"]["user"]

def svg(name, width, height, content):
    markup = f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">{content}</svg>'
    (ASSETS / name).write_text(markup, encoding="utf-8")

def t(x, y, text, size=18, fill="#E7D9B9", weight=400):
    return f'<text x="{x}" y="{y}" font-family="monospace" font-size="{size}" font-weight="{weight}" fill="{fill}">{html.escape(str(text))}</text>'

def activity(user=None):
    if user:
        cal = user["contributionsCollection"]["contributionCalendar"]
        weeks = cal["weeks"]
        days = sorted((d for w in weeks for d in w["contributionDays"]), key=lambda d: d["date"])
        active = sum(d["contributionCount"] > 0 for d in days)
        streak = longest = 0
        prev = None
        for d in days:
            day = dt.date.fromisoformat(d["date"])
            streak = (streak + 1 if prev and day == prev + dt.timedelta(days=1) else 1) if d["contributionCount"] else 0
            longest = max(longest, streak)
            prev = day
        values = [f'{cal["totalContributions"]:,}', str(active), str(longest), str(user["repositories"]["totalCount"])]
        status = "Rolling year • GitHub-reported contributions"
    else:
        weeks = []
        values = ["—"] * 4
        status = "Awaiting first GitHub Actions update"
    o = '<rect width="1200" height="376" rx="12" fill="#10191B"/><path d="M28 93H1172" stroke="#53635C"/>'
    o += t(28, 40, "THE 101 / ACTIVITY REPORT", 27, "#E7D9B9", 700)
    o += t(28, 69, status, 17, "#A0ADB0")
    for i, (label, value) in enumerate(zip(["CONTRIBUTIONS", "ACTIVE DAYS", "LONGEST STREAK", "PUBLIC REPOS"], values)):
        x = 28 + i*293
        o += t(x, 121, label, 15, "#A0ADB0") + t(x, 155, value, 29, "#E4B15B", 700)
    last_month = None
    step = min(20, 1110 / max(len(weeks), 53))
    for i, week in enumerate(weeks):
        x = 59 + i*step
        for d in week["contributionDays"]:
            month = dt.date.fromisoformat(d["date"]).strftime("%b")
            if month != last_month:
                o += t(x, 185, month, 11, "#B2B8B1")
                last_month = month
            y = 194 + d["weekday"]*17
            level = LEVELS.index(d["contributionLevel"])
            desc = html.escape(f'{d["date"]}: {d["contributionCount"]} contributions')
            o += f'<rect x="{x:.2f}" y="{y}" width="{step-3:.2f}" height="14" rx="2" fill="{PALETTE[level]}"><title>{desc}</title></rect>'
    if not weeks:
        o += t(59, 240, "Contribution calendar appears after the first successful refresh.", 18, "#A0ADB0")
    for i, color in enumerate(PALETTE):
        o += f'<rect x="{1010+i*18}" y="173" width="13" height="10" rx="2" fill="{color}"/>'
    o += '<rect x="28" y="319" width="1144" height="43" rx="5" fill="#20292A"/><path d="M28 322H1172 M28 359H1172" stroke="#887A64" stroke-width="2"/><path d="M40 341H1160" stroke="#A99C70" stroke-dasharray="20 14" opacity=".65"/>'
    o += """<style>
    .moving { animation: drive 13s linear infinite; }
    @keyframes drive { from {transform:translateX(0px)} to {transform:translateX(1050px)} }
    @media (prefers-reduced-motion: reduce) { .moving {animation:none} }
    </style>
    <g class="moving"><g transform="translate(42 326)">
    <path d="M0 22L9 12L19 9L29 2H54L65 10L77 13L82 22V25H0Z" fill="#244B40" stroke="#C6B78D" stroke-width="1.5"/>
    <path d="M29 4H53L60 11H22Z" fill="#0D181A"/>
    <circle cx="18" cy="24" r="6" fill="#0A1010" stroke="#938D78"/><circle cx="65" cy="24" r="6" fill="#0A1010" stroke="#938D78"/>
    <path d="M1 19H8" stroke="#FF5148" stroke-width="3"/><path d="M74 17H80" stroke="#F9D884" stroke-width="3"/>
    <path d="M-14 20H-3" stroke="#C85540" stroke-width="2"/>
    </g></g>"""
    svg("activity.svg", 1200, 376, o)

PROJECTS = [
    ("spawn.svg","SPAWN","Developer automation","Python / CLI","01",
     '<rect x="385" y="43" width="145" height="103" rx="8" fill="#122426" stroke="#B6A171" stroke-width="2"/><path d="M385 65H530" stroke="#B6A171"/><path d="M401 84L416 96L401 108M426 111H453" stroke="#E5B463" stroke-width="4" fill="none"/><path d="M500 77v40" stroke="#4C8172"/>'),
    ("re-exist.svg","RE:EXIST","Research & discovery","AI agents / discovery","02",
     '<g stroke="#C79D65" stroke-width="2" fill="#2C4F48"><path d="M410 68L462 48L518 78L494 126L434 133L410 68L494 126L462 48L434 133L518 78" fill="none"/><circle cx="410" cy="68" r="9"/><circle cx="462" cy="48" r="9"/><circle cx="518" cy="78" r="9"/><circle cx="494" cy="126" r="9"/><circle cx="434" cy="133" r="9"/></g>'),
    ("medpfp.svg","MedPFP","Healthcare data","NLP / data","03",
     '<rect x="406" y="42" width="107" height="107" rx="10" fill="#25413D" stroke="#D2A66C" stroke-width="2"/><path d="M459 60V130M425 95H493" stroke="#D9C39E" stroke-width="15"/><path d="M385 143L415 143 429 132 440 153 454 135 464 143H536" stroke="#D68B43" fill="none" stroke-width="2"/>'),
    ("prism.svg","PRism","Pull request intelligence","AI / RAG / code review","04",
     '<path d="M455 42L523 137H395Z" fill="#3A5B51" stroke="#DBB37A" stroke-width="2"/><path d="M382 85L448 95" stroke="#E7D9B9" stroke-width="3"/><path d="M448 95L547 62M448 95L547 94M448 95L547 128" stroke="#D68B43" stroke-width="3"/>'),
]

def cards():
    for name, title, subtitle, stack, number, art in PROJECTS:
        o = '<rect width="570" height="184" rx="9" fill="#142225"/><path d="M0 174H570" stroke="#D68B43" stroke-width="5"/><path d="M365 0V184" stroke="#495B59"/><path d="M373 22H551M373 164H551" stroke="#455759" stroke-dasharray="6 7"/>'
        o += t(23, 33, "CASE FILE / "+number, 15, "#D68B43")
        o += t(23, 78, title, 34, "#E7D9B9", 700)
        o += t(23, 110, subtitle, 16, "#C5D0CA")
        o += t(23, 145, stack, 14, "#D68B43")
        svg(name, 570, 184, o+art)

if __name__ == "__main__":
    if "--offline" in sys.argv:
        activity()
    else:
        activity(fetch())
    cards()
