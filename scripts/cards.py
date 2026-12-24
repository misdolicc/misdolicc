"""Render profile cards as SVG from the GitHub GraphQL API. Usage: cards.py OUTDIR
Env: GITHUB_TOKEN, LOGIN. Only public repositories are counted for stars/languages."""
import json, os, sys, urllib.request
from datetime import date, datetime, timezone
from html import escape

ICONS = {
    "star": "M8 .25a.75.75 0 01.673.418l1.882 3.815 4.21.612a.75.75 0 01.416 1.279l-3.046 2.97.719 4.192a.75.75 0 01-1.088.791L8 12.347l-3.766 1.98a.75.75 0 01-1.088-.79l.72-4.194L.818 6.374a.75.75 0 01.416-1.28l4.21-.611L7.327.668A.75.75 0 018 .25zm0 2.445L6.615 5.5a.75.75 0 01-.564.41l-3.097.45 2.24 2.184a.75.75 0 01.216.664l-.528 3.084 2.769-1.456a.75.75 0 01.698 0l2.77 1.456-.53-3.084a.75.75 0 01.216-.664l2.24-2.183-3.096-.45a.75.75 0 01-.564-.41L8 2.694v.001z",
    "commit": "M10.5 7.75a2.5 2.5 0 11-5 0 2.5 2.5 0 015 0zm1.43.75a4.002 4.002 0 01-7.86 0H.75a.75.75 0 110-1.5h3.32a4.001 4.001 0 017.86 0h3.32a.75.75 0 110 1.5h-3.32z",
    "pr": "M7.177 3.073L9.573.677A.25.25 0 0110 .854v4.792a.25.25 0 01-.427.177L7.177 3.427a.25.25 0 010-.354zM3.75 2.5a.75.75 0 100 1.5.75.75 0 000-1.5zm-2.25.75a2.25 2.25 0 113 2.122v5.256a2.251 2.251 0 11-1.5 0V5.372A2.25 2.25 0 011.5 3.25zM11 2.5h-1V4h1a1 1 0 011 1v5.628a2.251 2.251 0 101.5 0V5A2.5 2.5 0 0011 2.5zm1 10.25a.75.75 0 111.5 0 .75.75 0 01-1.5 0zM3.75 12a.75.75 0 100 1.5.75.75 0 000-1.5z",
    "issue": "M8 1.5a6.5 6.5 0 100 13 6.5 6.5 0 000-13zM0 8a8 8 0 1116 0A8 8 0 010 8zm9 3a1 1 0 11-2 0 1 1 0 012 0zm-.25-6.25a.75.75 0 00-1.5 0v3.5a.75.75 0 001.5 0v-3.5z",
    "repo": "M2 2.5A2.5 2.5 0 014.5 0h8.75a.75.75 0 01.75.75v12.5a.75.75 0 01-.75.75h-2.5a.75.75 0 110-1.5h1.75v-2h-8a1 1 0 00-.714 1.7.75.75 0 01-1.072 1.05A2.495 2.495 0 012 11.5v-9zm10.5-1V9h-8c-.356 0-.694.074-1 .208V2.5a1 1 0 011-1h8zM5 12.25v3.25a.25.25 0 00.4.2l1.45-1.087a.25.25 0 01.3 0L8.6 15.7a.25.25 0 00.4-.2v-3.25a.25.25 0 00-.25-.25h-3.5a.25.25 0 00-.25.25z",
    "github": "M8 0C3.58 0 0 3.58 0 8c0 3.54 2.29 6.53 5.47 7.59.4.07.55-.17.55-.38 0-.19-.01-.82-.01-1.49-2.01.37-2.53-.49-2.69-.94-.09-.23-.48-.94-.82-1.13-.28-.15-.68-.52-.01-.53.63-.01 1.08.58 1.23.82.72 1.21 1.87.87 2.33.66.07-.52.28-.87.51-1.07-1.78-.2-3.64-.89-3.64-3.95 0-.87.31-1.59.82-2.15-.08-.2-.36-1.02.08-2.12 0 0 .67-.21 2.2.82.64-.18 1.32-.27 2-.27.68 0 1.36.09 2 .27 1.53-1.04 2.2-.82 2.2-.82.44 1.1.16 1.92.08 2.12.51.56.82 1.27.82 2.15 0 3.07-1.87 3.75-3.65 3.95.29.25.54.73.54 1.48 0 1.07-.01 1.93-.01 2.2 0 .21.15.46.55.38A8.013 8.013 0 0016 8c0-4.42-3.58-8-8-8z",
    "clock": "M1.5 8a6.5 6.5 0 1113 0 6.5 6.5 0 01-13 0zM8 0a8 8 0 100 16A8 8 0 008 0zm.5 4.75a.75.75 0 00-1.5 0v3.5a.75.75 0 00.471.696l2.5 1a.75.75 0 00.557-1.392L8.5 7.742V4.75z",
}

THEMES = {
    "dark": dict(title="#b1bfdc", text="#cfcadb", bg="#201d2b", border="#6c6daa", bo=".4",
                 icon="#9aa4dc", chart="#7e87ba", fire="#d9ad6c"),
    "light": dict(title="#4a4680", text="#3d3450", bg="#ece9f6", border="#6c6daa", bo=".33",
                  icon="#5f63a8", chart="#7e87ba", fire="#b08548"),
}


def gql(query, **variables):
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        json.dumps({"query": query, "variables": variables}).encode(),
        {"Authorization": "bearer " + os.environ["GITHUB_TOKEN"], "User-Agent": "cards"})
    with urllib.request.urlopen(req, timeout=60) as r:
        body = json.load(r)
    if body.get("errors"):
        sys.exit(body["errors"])  # fail the run so the last good cards stay published
    return body["data"]["user"]


def fetch(login):
    user = gql("""query($login:String!){user(login:$login){
      login createdAt pullRequests{totalCount} issues{totalCount}
      repositoriesContributedTo(includeUserRepositories:true,contributionTypes:[COMMIT,ISSUE,PULL_REQUEST,REPOSITORY]){totalCount}
      repositories(first:100,ownerAffiliations:OWNER,privacy:PUBLIC,isFork:false){
        totalCount nodes{stargazerCount}}
      contributionsCollection{
        contributionCalendar{totalContributions}
        commitContributionsByRepository(maxRepositories:100){
          contributions{totalCount} repository{name isPrivate primaryLanguage{name color}}}}}}""", login=login)
    days, commits = {}, 0
    now = datetime.now(timezone.utc)
    for year in range(int(user["createdAt"][:4]), now.year + 1):
        c = gql("""query($login:String!,$from:DateTime!,$to:DateTime!){user(login:$login){
          contributionsCollection(from:$from,to:$to){totalCommitContributions
            contributionCalendar{weeks{contributionDays{date contributionCount}}}}}}""",
                login=login, **{"from": f"{year}-01-01T00:00:00Z",
                                "to": min(f"{year}-12-31T23:59:59Z", now.strftime("%Y-%m-%dT%H:%M:%SZ"))})
        c = c["contributionsCollection"]
        commits += c["totalCommitContributions"]
        for week in c["contributionCalendar"]["weeks"]:
            for d in week["contributionDays"]:
                days[date.fromisoformat(d["date"])] = d["contributionCount"]
    return user, days, commits


def streaks(days):
    """Return (current, longest), each (length, start, end). A still-empty today does not break a streak."""
    none = (0, None, None)
    run, longest, last = none, none, max(days)
    for d in sorted(days):
        if days[d]:
            run = (run[0] + 1, run[1] or d, d)
            longest = max(longest, run, key=lambda s: s[0])
        elif d != last:
            run = none
    return run, longest


def text(x, y, s, fill, size=14, anchor="start", weight=400):
    return (f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-weight="{weight}" '
            f'style="font-size:{size}px;fill:{fill}">{escape(str(s))}</text>')


def icon(name, x, y, fill, scale=1):
    return f'<path transform="translate({x},{y}) scale({scale})" fill="{fill}" fill-rule="evenodd" d="{ICONS[name]}"/>'


def card(t, width, body):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="200" viewBox="0 0 {width} 200">'
            '<style>*{font-family:"Segoe UI",Ubuntu,"Helvetica Neue",Sans-Serif}'
            '@keyframes f{from{opacity:0}to{opacity:1}}.a{animation:f .9s ease both}'
            '@media (prefers-reduced-motion:reduce){.a{animation:none}}</style>'
            f'<rect x="1" y="1" rx="5" width="{width - 2}" height="198" fill="{t["bg"]}" fill-opacity=".8" '
            f'stroke="{t["border"]}" stroke-opacity="{t["bo"]}"/><g class="a">{body}</g></svg>')


def smooth(pts):
    """Monotone cubic path (d3 curveMonotoneX) for evenly spaced points: rounded, never overshoots the data."""
    h = pts[1][0] - pts[0][0]
    slope = [(b[1] - a[1]) / h for a, b in zip(pts, pts[1:])]
    inner = [0 if a * b <= 0 else (1 if a > 0 else -1) * min(abs(a), abs(b), abs(a + b) / 4) * 2
             for a, b in zip(slope, slope[1:])]
    m = [(3 * slope[0] - inner[0]) / 2, *inner, (3 * slope[-1] - inner[-1]) / 2]
    return "".join(f"C{a[0] + h / 3:.1f},{a[1] + p * h / 3:.1f},{b[0] - h / 3:.1f},{b[1] - q * h / 3:.1f},{b[0]:.1f},{b[1]:.1f}"
                   for a, b, p, q in zip(pts, pts[1:], m, m[1:]))


def profile(t, user, days):
    today = max(days)
    months = []
    for back in range(11, -1, -1):
        y, m = divmod(today.year * 12 + today.month - 1 - back, 12)
        months.append((y, m + 1, sum(n for d, n in days.items() if (d.year, d.month) == (y, m + 1))))
    joined = date.fromisoformat(user["createdAt"][:10])
    age = today.year - joined.year - ((today.month, today.day) < (joined.month, joined.day))
    body = text(30, 40, user["login"], t["title"], 22)
    rows = [("github", f'{user["contributionsCollection"]["contributionCalendar"]["totalContributions"]} Contributions in the last year'),
            ("repo", f'{user["repositories"]["totalCount"]} Public Repos'),
            ("clock", f"Joined GitHub {age} year{'s' * (age != 1)} ago")]
    for i, (name, label) in enumerate(rows):
        body += icon(name, 30, 70 + i * 30, t["icon"]) + text(52, 82 + i * 30, label, t["text"])
    left, right, top, bottom = 310, 650, 45, 160
    peak = max(n for *_, n in months) or 1
    step = (right - left) / 11
    pts = [(left + i * step, bottom - n / peak * (bottom - top)) for i, (*_, n) in enumerate(months)]
    body += f'<path d="M{left},{bottom}V{pts[0][1]:.1f}{smooth(pts)}V{bottom}Z" fill="{t["chart"]}" fill-opacity=".85"/>'
    body += f'<path d="M{left},{bottom}H{right}V{top}" fill="none" stroke="{t["text"]}" stroke-opacity=".5"/>'
    for i in (0, 2, 4, 6, 8, 11):
        body += text(round(pts[i][0], 1), 178, f"{months[i][0] % 100:02}/{months[i][1]:02}", t["text"], 10, "middle")
    for frac in (0, .5, 1):
        body += text(right + 6, bottom - frac * (bottom - top) + 3, round(peak * frac), t["text"], 10)
    return card(t, 700, body + text(right, 30, "contributions per month", t["text"], 10, "end"))


def stats(t, user, commits):
    rows = [("star", "Total Stars:", sum(r["stargazerCount"] for r in user["repositories"]["nodes"])),
            ("commit", "Total Commits:", commits),
            ("pr", "Total PRs:", user["pullRequests"]["totalCount"]),
            ("issue", "Total Issues:", user["issues"]["totalCount"]),
            ("repo", "Contributed to:", user["repositoriesContributedTo"]["totalCount"])]
    body = text(30, 40, "Stats", t["title"], 22)
    for i, (name, label, value) in enumerate(rows):
        y = 60 + i * 25
        body += icon(name, 30, y, t["icon"]) + text(52, y + 12, label, t["text"]) + text(170, y + 12, value, t["text"])
    return card(t, 340, body + icon("github", 220, 60, t["icon"], 6))


def languages(t, user):
    total, color = {}, {}
    for item in user["contributionsCollection"]["commitContributionsByRepository"]:
        repo = item["repository"]
        lang = repo["primaryLanguage"]
        if lang and not repo["isPrivate"] and repo["name"] != user["login"]:  # skip this profile repo
            total[lang["name"]] = total.get(lang["name"], 0) + item["contributions"]["totalCount"]
            color[lang["name"]] = lang["color"] or t["chart"]
    top = sorted(total.items(), key=lambda kv: -kv[1])[:5]
    body = text(30, 40, "Top Languages by Commit", t["title"], 22)
    whole, offset = sum(n for _, n in top), 0
    for i, (name, n) in enumerate(top):
        body += f'<rect x="30" y="{61 + i * 25}" width="14" height="14" fill="{color[name]}"/>'
        body += text(50, 73 + i * 25, name, t["text"])
        share = n / whole * 100
        body += (f'<circle cx="240" cy="120" r="48" fill="none" stroke="{color[name]}" stroke-width="24" '
                 f'pathLength="100" stroke-dasharray="{share:.2f} {100 - share:.2f}" '
                 f'stroke-dashoffset="{-offset:.2f}" transform="rotate(-90 240 120)"/>')
        offset += share
    return card(t, 340, body)


def streak(t, days):
    current, longest = streaks(days)
    span = lambda s: f"{s[1]:%m/%d/%y} - {s[2]:%m/%d/%y}" if s[0] else "-"
    first = min((d for d, n in days.items() if n), default=max(days))
    body = "".join(f'<path d="M{x},40V160" stroke="{t["icon"]}" stroke-opacity=".35"/>' for x in (113, 227))
    for x, value, label, sub in ((57, sum(days.values()), "Total", f"since {first:%b %Y}"),
                                 (283, longest[0], "Longest Streak", span(longest))):
        body += text(x, 90, value, t["title"], 28, "middle", 700) + text(x, 120, label, t["text"], 13, "middle")
        body += text(x, 145, sub, t["text"], 10, "middle")
    body += (f'<circle cx="170" cy="78" r="38" fill="none" stroke="{t["icon"]}" stroke-width="5" '
             'pathLength="100" stroke-dasharray="91 9" stroke-dashoffset="-4.5" transform="rotate(-90 170 78)"/>')
    body += f'<circle cx="170" cy="40" r="6" fill="{t["fire"]}"/>'
    body += text(170, 88, current[0], t["title"], 28, "middle", 700)
    body += text(170, 142, "Current Streak", t["fire"], 13, "middle", 700)
    return card(t, 340, body + text(170, 164, span(current), t["text"], 10, "middle"))


def main(out):
    user, days, commits = fetch(os.environ["LOGIN"])
    os.makedirs(out, exist_ok=True)
    for theme, t in THEMES.items():
        for name, svg in (("profile", profile(t, user, days)), ("stats", stats(t, user, commits)),
                          ("languages", languages(t, user)), ("streak", streak(t, days))):
            with open(f"{out}/{name}-{theme}.svg", "w", encoding="utf-8") as f:
                f.write(svg)


if __name__ == "__main__":
    main(sys.argv[1])
