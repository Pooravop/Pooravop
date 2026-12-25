"""Draws the stats strip and the merged pull requests chart, light and dark.

  GH_TOKEN=... python3 scripts/live_stats.py out

Only merged PRs in other people's public repos count. The full list, open ones
included, goes to prs.json, which https://pooravop.github.io reads.
"""
import json
import os
import sys
import urllib.parse
import urllib.request
from collections import Counter
from datetime import datetime, timezone
from html import escape

USER = "Pooravop"
SKIP_OWNERS = ["Pooravop", "PallavRastogi", "Pallav-Rastogi"]  # my own and family repos
CODEFORCES = "1514"
THEMES = {
    "light": dict(bg="#ffffff", fg="#0f172a", mute="#475569", line="#e2e8f0", a="#0d9488", b="#d97706", c="#6366f1"),
    "dark": dict(bg="#0d1117", fg="#e6edf3", mute="#9aa4b2", line="#30363d", a="#2dd4bf", b="#f59e0b", c="#818cf8"),
}
FONT = "'Segoe UI',Helvetica,Arial,sans-serif"
MONO = "ui-monospace,SFMono-Regular,Menlo,Consolas,monospace"


def svg(w, h, t, body, css=""):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">'
            f'<style>text{{font-family:{FONT}}}.m{{font-family:{MONO}}}{css}'
            '@media (prefers-reduced-motion:reduce){*{animation:none!important}}</style>'
            f'<rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="16" fill="{t["bg"]}" stroke="{t["line"]}"/>'
            f'{body}</svg>\n')


def txt(x, y, s, size, fill, weight=400, anchor="start", cls=""):
    return (f'<text x="{x}" y="{y}" font-size="{size}" fill="{fill}" font-weight="{weight}" '
            f'text-anchor="{anchor}" class="{cls}">{escape(s)}</text>')


def api(url, data=None):
    req = urllib.request.Request(url, data=json.dumps(data).encode() if data else None, headers={
        "Authorization": "Bearer " + os.environ["GH_TOKEN"],
        "Accept": "application/vnd.github+json", "User-Agent": "profile-readme"})
    with urllib.request.urlopen(req, timeout=30) as r:
        out = json.load(r)
    if out.get("errors") or out.get("incomplete_results"):
        raise SystemExit(f"bad API answer, keeping the old images: {str(out)[:300]}")
    return out


def fetch():
    q = f"is:pr is:public author:{USER} " + " ".join(f"-user:{o}" for o in SKIP_OWNERS)
    prs, page = [], 1
    while True:
        r = api("https://api.github.com/search/issues?per_page=100&page=%d&q=%s" % (page, urllib.parse.quote(q)))
        prs += r["items"]
        if len(prs) >= r["total_count"] or not r["items"]:
            break
        page += 1
    prs = [{
        "repo": p["repository_url"].split("/repos/")[1],
        "number": p["number"],
        "title": p["title"],
        "state": "merged" if p["pull_request"]["merged_at"] else p["state"],
        "created": p["created_at"],
        "merged": p["pull_request"]["merged_at"],
    } for p in prs]
    prs.sort(key=lambda p: p["created"], reverse=True)
    repos = Counter(p["repo"] for p in prs if p["state"] == "merged")
    g = api("https://api.github.com/graphql", {"query": "query($u:String!){user(login:$u){contributionsCollection"
                                               "{contributionCalendar{totalContributions}}}}", "variables": {"u": USER}})
    total = g["data"]["user"]["contributionsCollection"]["contributionCalendar"]["totalContributions"]
    return repos, total, prs


def stats(t, repos, total):
    items = [(str(sum(repos.values())), "pull requests merged"), (str(len(repos)), "projects"),
             (f"{total:,}", "contributions this year"), (CODEFORCES, "Codeforces max rating")]
    o = []
    for i, (n, label) in enumerate(items):
        x = 150 + i * 300
        o.append(f'<g class="up" style="animation-delay:{i * .15:.2f}s">'
                 + txt(x, 80, n, 48, [t["a"], t["b"], t["c"], t["a"]][i], 700, "middle")
                 + txt(x, 116, label, 17, t["mute"], anchor="middle") + "</g>")
        if i:
            o.append(f'<line x1="{i * 300}" x2="{i * 300}" y1="36" y2="120" stroke="{t["line"]}"/>')
    return svg(1200, 156, t, "".join(o),
               ".up{animation:u .8s ease-out both}@keyframes u{from{opacity:0;transform:translateY(12px)}}")


def chart(t, repos):
    top = repos.most_common(10)
    more = len(repos) - len(top)
    h = 92 + len(top) * 38 + (28 if more else 0)
    m = max(n for _, n in top)
    o = [txt(32, 46, "Merged", 22, t["fg"], 700),
         txt(1168, 46, "updated " + datetime.now(timezone.utc).strftime("%d %b %Y"), 14, t["mute"], anchor="end", cls="m")]
    for i, (name, n) in enumerate(top):
        y = 78 + i * 38
        bw = max(16, 700 * n / m)
        o.append(txt(32, y + 16, name, 16, t["fg"], cls="m"))
        o.append(f'<rect x="380" y="{y}" width="{bw:.0f}" height="22" rx="7" fill="{t["a"]}" '
                 f'class="bar" style="animation-delay:{i * .1:.2f}s"/>')
        o.append(txt(394 + bw, y + 17, str(n), 15, t["mute"], 600))
    if more:
        o.append(txt(32, h - 26, f"and {more} more", 15, t["mute"], cls="m"))
    return svg(1200, h, t, "".join(o),
               ".bar{transform-origin:380px 0;animation:g 1s cubic-bezier(.2,.8,.2,1) both}"
               "@keyframes g{from{transform:scaleX(0)}}")


def main():
    dest = sys.argv[1]
    os.makedirs(dest, exist_ok=True)
    repos, total, prs = fetch()
    if not repos:
        raise SystemExit("no merged PRs returned, keeping the old images")
    for name, t in THEMES.items():
        for key, data in ((f"stats-{name}.svg", stats(t, repos, total)), (f"oss-{name}.svg", chart(t, repos))):
            with open(os.path.join(dest, key), "w", encoding="utf-8") as f:
                f.write(data)
    with open(os.path.join(dest, "prs.json"), "w", encoding="utf-8") as f:
        json.dump(prs, f, indent=2)
        f.write("\n")
    print(dict(repos), total)


if __name__ == "__main__":
    main()
