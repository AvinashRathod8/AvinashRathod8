"""Render every card on the profile page, in a light and a dark version.

  python scripts/render.py                          # static cards only
  GITHUB_TOKEN=... python scripts/render.py         # plus the live stats card

Output: assets/light/*.svg and assets/dark/*.svg
"""
import json
import os
import urllib.request
from datetime import date
from html import escape
from pathlib import Path

USER = "AvinashRathod8"
OUT = Path(__file__).resolve().parent.parent / "assets"
SANS = "'Segoe UI',-apple-system,BlinkMacSystemFont,Helvetica,Arial,sans-serif"
MONO = "ui-monospace,SFMono-Regular,'Cascadia Mono',Menlo,Consolas,monospace"

# Same palette as the portfolio site (style.css).
THEMES = {
    "dark": dict(card="#141413", raise_="#22221f", line="#33322d", ink="#f7f5f0", soft="#a9a69c",
                 accent="#e3b85b", glow="#e3b85b33", ok="#6fd39a", heat=["#22221f", "#5c4a22", "#8f7232", "#c49a45", "#e3b85b"]),
    "light": dict(card="#fbfaf6", raise_="#efede5", line="#dad7cb", ink="#191815", soft="#5a574e",
                  accent="#8a610c", glow="#d6a03229", ok="#1c8a4d", heat=["#efede5", "#ecd9a8", "#dcb867", "#b8892a", "#8a610c"]),
}

PROJECTS = [
    dict(file="p-trials", tag="NEW · PRIVATE CODE", title="Clinical Trial Finder",
         desc="Helps patients in India find recruiting clinical trials. A LangGraph pipeline checks every eligibility "
              "rule, explains trials in Hindi and Kannada, and makes a PDF for the doctor.",
         stack=["LangGraph", "Azure OpenAI", "FastAPI", "Next.js"]),
    dict(file="p-copilot", tag="FEATURED · AGENTIC RAG", title="IT Support Copilot",
         desc="Trusts company documents first, falls back to the web when they're weak, and declines "
              "when neither is good enough. Grades its own retrieval before answering.",
         stack=["LangGraph", "Pinecone", "FastAPI", "Docker"]),
    dict(file="p-trialmatch", tag="LLM APP · GUARDRAILS", title="TrialMatch AI",
         desc="Finds recruiting clinical trials from a plain-language description. Code-level rules cap "
              "the LLM's score when the evidence is thin.",
         stack=["OpenAI", "Structured outputs", "Streamlit"]),
    dict(file="p-security", tag="AGENT · MCP", title="Cybersecurity Analyzer",
         desc="Scans Python code with Semgrep over MCP, adds what the scanner missed, and ranks every "
              "issue with a suggested fix.",
         stack=["OpenAI Agents SDK", "MCP", "Terraform"]),
]

STACK = [
    ("AGENTS & LLMs", ["LangGraph", "OpenAI Agents SDK", "MCP", "Dify", "Azure OpenAI", "Amazon Bedrock"]),
    ("RETRIEVAL", ["RAG", "Pinecone", "Embeddings", "Structured outputs", "Prompt design"]),
    ("BACKEND & WEB", ["Python", "FastAPI", "Next.js", "TypeScript", "SQL", "REST APIs"]),
    ("CLOUD & OPS", ["AWS Lambda", "Azure Container Apps", "Docker", "Terraform", "SAML / OAuth"]),
]


def width(text, size, mono=False):
    return len(text) * size * (0.61 if mono else 0.55)


def wrap(text, chars):
    lines, line = [], ""
    for word in text.split():
        if line and len(line) + 1 + len(word) > chars:
            lines.append(line)
            line = word
        else:
            line = f"{line} {word}".strip()
    return lines + [line] if line else lines


def svg(w, h, t, body):
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" font-family="{SANS}">\n'
        f'<rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="14" fill="{t["card"]}" stroke="{t["line"]}"/>\n'
        + "\n".join(body) + "\n</svg>\n"
    )


def text(x, y, s, size, fill, weight=400, mono=False, anchor="start", extra=""):
    fam = f' font-family="{MONO}"' if mono else ""
    return (f'<text x="{x}" y="{y}" font-size="{size}" fill="{fill}" font-weight="{weight}"'
            f' text-anchor="{anchor}"{fam}{extra}>{escape(s)}</text>')


def chip(x, y, label, t, size=11.5):
    w = width(label, size, mono=True) + 18
    return w, (f'<rect x="{x}" y="{y}" width="{w:.0f}" height="24" rx="12" fill="{t["raise_"]}" stroke="{t["line"]}"/>'
               + text(x + w / 2, y + 16, label, size, t["soft"], mono=True, anchor="middle"))


# ---------- header: name + live agent graph ----------

def header(t):
    b = [
        f'<defs><radialGradient id="g"><stop offset="0" stop-color="{t["accent"]}" stop-opacity=".22"/>'
        f'<stop offset="1" stop-color="{t["accent"]}" stop-opacity="0"/></radialGradient></defs>',
        '<ellipse cx="640" cy="130" rx="230" ry="130" fill="url(#g)"/>',
        text(40, 52, "AI ENGINEER  ·  BENGALURU, INDIA", 12, t["accent"], 600, mono=True, extra=' letter-spacing="1.5"'),
        text(38, 108, "Avinash Rathod", 46, t["ink"], 700, extra=' letter-spacing="-1.5"'),
        text(40, 146, "I build agentic workflows,", 20, t["ink"], 500),
        text(40, 174, "RAG systems and LLM apps.", 20, t["accent"], 600),
        f'<rect x="40" y="200" width="244" height="30" rx="15" fill="{t["raise_"]}" stroke="{t["line"]}"/>',
        f'<circle cx="60" cy="215" r="4" fill="{t["ok"]}"/>',
        f'<circle cx="60" cy="215" r="4" fill="none" stroke="{t["ok"]}" stroke-width="2">'
        '<animate attributeName="r" values="4;11" dur="2.2s" repeatCount="indefinite"/>'
        '<animate attributeName="opacity" values=".8;0" dur="2.2s" repeatCount="indefinite"/></circle>',
        text(74, 220, "Open to AI engineering roles", 13, t["ok"], 600),
        text(480, 36, "agent trace", 11, t["soft"], mono=True),
    ]
    edge = f'fill="none" stroke="{t["soft"]}" stroke-opacity=".55" stroke-width="1.6"'
    b += [
        f'<path d="M545 75 V105 M545 135 V165" {edge}/>',
        f'<path d="M610 180 C640 180 640 120 670 120" {edge}/>',
        f'<path d="M610 180 C645 180 640 60 670 60" {edge} stroke-dasharray="4 4"/>',
        f'<path d="M610 180 H670" {edge} stroke-dasharray="4 4"/>',
        f'<path d="M735 105 V75" {edge}/>',
    ]
    nodes = [
        (480, 60, "question", t["soft"]), (480, 120, "retrieve docs", t["soft"]), (480, 180, "grade evidence", t["accent"]),
        (670, 60, "answer + sources", t["ok"]), (670, 120, "web search", t["soft"]), (670, 180, "decline politely", t["soft"]),
    ]
    for x, y, label, color in nodes:
        b.append(f'<rect x="{x}" y="{y - 15}" width="130" height="30" rx="8" fill="{t["card"]}" stroke="{color}" stroke-width="1.5"/>')
        b.append(text(x + 65, y + 4, label, 11.5, t["ink"], mono=True, anchor="middle"))
    route = "M545 60 V180 C640 180 640 120 670 120 H735 V60"
    for begin in ("0s", "3s"):
        b.append(f'<circle r="5" fill="{t["accent"]}" opacity="0"><animateMotion dur="6s" begin="{begin}" repeatCount="indefinite" path="{route}"/>'
                 f'<animate attributeName="opacity" values="0;1;1;0" keyTimes="0;.08;.9;1" dur="6s" begin="{begin}" repeatCount="indefinite"/></circle>')
    b.append(text(800, 228, "checks evidence · knows when to stop", 10.5, t["soft"], mono=True, anchor="end"))
    return svg(820, 250, t, b)


# ---------- project cards ----------

def project(p, t):
    b = [text(28, 40, p["tag"], 11, t["accent"], 600, mono=True, extra=' letter-spacing="1"'),
         text(28, 72, p["title"], 22, t["ink"], 700, extra=' letter-spacing="-.4"')]
    for i, line in enumerate(wrap(p["desc"], 52)[:4]):
        b.append(text(28, 100 + i * 21, line, 14, t["soft"]))
    x = 28
    for label in p["stack"]:
        w, el = chip(x, 192, label, t)
        b.append(el)
        x += w + 8
    return svg(420, 236, t, b)


# ---------- stack ----------

def stack(t):
    b = [text(32, 42, "Stack, by layer", 20, t["ink"], 700),
         text(788, 42, "what I reach for", 12, t["soft"], mono=True, anchor="end")]
    for r, (label, items) in enumerate(STACK):
        y = 72 + r * 46
        b.append(text(32, y + 17, label, 11.5, t["accent"], 600, mono=True, extra=' letter-spacing="1"'))
        x = 180
        for item in items:
            w, el = chip(x, y, item, t)
            b.append(el)
            x += w + 8
    return svg(820, 72 + len(STACK) * 46 + 14, t, b)


# ---------- live stats ----------

QUERY = """
query($login: String!) {
  user(login: $login) {
    repositories(ownerAffiliations: OWNER, isFork: false, privacy: PUBLIC, first: 100) {
      totalCount
      nodes { languages(first: 8, orderBy: {field: SIZE, direction: DESC}) { edges { size node { name color } } } }
    }
    contributionsCollection {
      contributionCalendar { totalContributions weeks { contributionDays { contributionCount } } }
    }
  }
}
"""


def fetch(token):
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": QUERY, "variables": {"login": USER}}).encode(),
        headers={"Authorization": f"bearer {token}"},
    )
    with urllib.request.urlopen(req) as resp:
        payload = json.load(resp)
    if "errors" in payload:
        raise SystemExit(payload["errors"])
    return payload["data"]["user"]


def stats(user, t):
    cal = user["contributionsCollection"]["contributionCalendar"]
    weeks = [sum(d["contributionCount"] for d in w["contributionDays"]) for w in cal["weeks"]]
    days = [d["contributionCount"] for w in cal["weeks"] for d in w["contributionDays"]]
    langs = {}
    for repo in user["repositories"]["nodes"]:
        for e in repo["languages"]["edges"]:
            name = e["node"]["name"]
            langs.setdefault(name, [0, e["node"]["color"] or t["soft"]])[0] += e["size"]
    total = sum(v[0] for v in langs.values()) or 1
    ranked = sorted(langs.items(), key=lambda kv: -kv[1][0])
    top = ranked[:5]
    other = sum(v[0] for _, v in ranked[5:])

    tiles = [(cal["totalContributions"], "contributions, 12 mo"), (sum(1 for d in days if d), "active days"),
             (user["repositories"]["totalCount"], "public repos"), (len(langs), "languages used")]
    b = [text(32, 42, "On GitHub, live", 20, t["ink"], 700),
         text(788, 42, f"refreshed {date.today():%d %b %Y}", 12, t["soft"], mono=True, anchor="end")]
    for i, (value, label) in enumerate(tiles):
        x = 32 + i * 192
        b.append(f'<rect x="{x}" y="62" width="180" height="78" rx="10" fill="{t["raise_"]}"/>')
        b.append(text(x + 16, 104, f"{value:,}", 32, t["ink"], 700))
        b.append(text(x + 16, 126, label, 11.5, t["soft"], mono=True))

    b.append(text(32, 176, "LANGUAGES", 11.5, t["accent"], 600, mono=True, extra=' letter-spacing="1"'))
    b.append('<clipPath id="bar"><rect x="32" y="188" width="756" height="12" rx="6"/></clipPath><g clip-path="url(#bar)">')
    x = 32.0
    parts = [(n, v[0], v[1]) for n, v in top] + ([("Other", other, t["soft"])] if other else [])
    for _, size, color in parts:
        w = size / total * 756
        b.append(f'<rect x="{x:.1f}" y="188" width="{w + 0.5:.1f}" height="12" fill="{color}"/>')
        x += w
    b.append("</g>")
    x = 32
    for name, size, color in parts:
        label = f"{name} {size / total * 100:.0f}%"
        b.append(f'<circle cx="{x + 5}" cy="221" r="5" fill="{color}"/>')
        b.append(text(x + 15, 225, label, 12, t["soft"]))
        x += width(label, 12) + 34

    b.append(text(32, 262, "WEEKLY ACTIVITY · LAST 26 WEEKS", 11.5, t["accent"], 600, mono=True, extra=' letter-spacing="1"'))
    recent = weeks[-26:]
    peak = max(recent, default=0) or 1
    step = 756 / max(len(recent), 1)
    for i, n in enumerate(recent):
        level = 0 if not n else min(4, 1 + int(3 * n / peak))
        h = 4 if not n else 8 + 40 * n / peak
        b.append(f'<rect x="{32 + i * step:.1f}" y="{326 - h:.0f}" width="{step - 6:.1f}" height="{h:.0f}" rx="2" fill="{t["heat"][level]}"/>')
    return svg(820, 350, t, b)


def main():
    token = os.environ.get("GITHUB_TOKEN")
    user = fetch(token) if token else None
    for name, t in THEMES.items():
        folder = OUT / name
        folder.mkdir(parents=True, exist_ok=True)
        cards = {"header": header(t), "stack": stack(t)}
        cards.update({p["file"]: project(p, t) for p in PROJECTS})
        if user:
            cards["stats"] = stats(user, t)
        for file, content in cards.items():
            (folder / f"{file}.svg").write_text(content, encoding="utf-8")


if __name__ == "__main__":
    main()
