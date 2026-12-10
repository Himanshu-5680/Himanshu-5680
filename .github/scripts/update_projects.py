import os, re, json, base64, urllib.request

USER = "Himanshu-5680"
KEYS = [
    "sql", "python", "tableau", "data-science", "data_science",
    "data-analyst", "data_analyst", "data-analytics", "data_analytics",
    "data-cleaning", "data_cleaning", "csv", "excel", "powerbi",
    "power-bi", "eda", "dashboard", "analytics", "analysis"
]
SKIP = {"himanshu-5680", "vibe-coding-projects"}
HDR = {"Accept": "application/vnd.github+json", "User-Agent": "readme-sync"}
if os.getenv("GITHUB_TOKEN"):
    HDR["Authorization"] = "Bearer " + os.getenv("GITHUB_TOKEN")

def get_json(url):
    req = urllib.request.Request(url, headers=HDR)
    with urllib.request.urlopen(req, timeout=20) as r:
        return json.loads(r.read().decode("utf-8"))

def summary(repo):
    try:
        data = get_json(f"https://api.github.com/repos/{USER}/{repo}/readme")
        txt = base64.b64decode(data["content"]).decode("utf-8", errors="ignore")
    except Exception:
        return []
    txt = re.sub(r"```.*?```", "", txt, flags=re.S)
    txt = re.sub(r"<[^>]+>", "", txt)
    out = []
    for line in txt.splitlines():
        s = re.sub(r"!\[[^\]]*\]\([^)]+\)", "", line).strip()
        if not s or s[0] in "#|-" or s.startswith("[!["):
            continue
        if len(s) > 18:
            out.append(s[:220] + ("..." if len(s) > 220 else ""))
        if len(out) == 4:
            break
    return out

repos = [
    r for r in get_json(f"https://api.github.com/users/{USER}/repos?per_page=100&sort=updated")
    if r["name"].lower() not in SKIP
    and not r.get("fork")
    and not r.get("archived")
    and any(k in r["name"].lower() or any(k in t.lower() for t in r.get("topics", [])) for k in KEYS)
]

if not repos:
    block = "_No matching skill repositories found yet._"
else:
    rows = ["| Project | Stack | About | Updated |", "|:--------|:-----:|:------|:-------:|"]
    cards = []
    for r in repos:
        n = r["name"]
        u = r["html_url"]
        d = (r.get("description") or "No description yet.").replace("|", "-")
        l = r.get("language") or "Data"
        dt = (r.get("updated_at") or "")[:10]
        lv = r.get("homepage") or ""
        lm = f" · [Live]({lv})" if lv.startswith("http") else ""
        rows.append(f"| [**{n}**]({u}){lm} | `{l}` | {d} | {dt} |")
        pts = summary(n)
        tgs = " · ".join(f"`{t}`" for t in r.get("topics", [])[:6])
        body = [f"**About:** {d}"]
        if tgs:
            body.append(f"**Tags:** {tgs}")
        if pts:
            body.append("**Inside this repo:**\n" + "\n".join(f"- {p}" for p in pts))
        body.append(f"[View Repository]({u}){lm}")
        cards.append(f"<details>\n<summary><b>{n}</b> — {d[:90]}</summary>\n\n" + "\n\n".join(body) + "\n\n</details>")
    block = "\n".join(rows) + "\n\n" + "\n".join(cards)

with open("README.md", encoding="utf-8") as f:
    md = f.read()

new_md = re.sub(
    r"<!-- AUTO-PROJECTS:START -->.*?<!-- AUTO-PROJECTS:END -->",
    lambda _: f"<!-- AUTO-PROJECTS:START -->\n{block}\n<!-- AUTO-PROJECTS:END -->",
    md,
    flags=re.S
)

with open("README.md", "w", encoding="utf-8") as f:
    f.write(new_md)
