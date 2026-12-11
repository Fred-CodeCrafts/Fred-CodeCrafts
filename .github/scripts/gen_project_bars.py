import os
import requests

TOKEN = os.environ["METRICS_TOKEN"]
USER = "Fred-CodeCrafts"
HEADERS = {"Authorization": f"Bearer {TOKEN}", "Accept": "application/vnd.github+json"}

repos = requests.get(
    "https://api.github.com/user/repos?per_page=100&affiliation=owner,collaborator",
    headers=HEADERS,
).json()

ranked = []
for r in repos:
    if r.get("fork") or r["name"] == USER:
        continue
    score = r.get("size", 0)
    if score > 0:
        ranked.append((r["name"], score, r.get("language") or "Code"))

ranked.sort(key=lambda x: x[1], reverse=True)
top = ranked[:4]
total = sum(x[1] for x in top) or 1

COLORS = ["#58a6ff", "#3fb950", "#d2a8ff", "#ffa657"]
height = 46 + len(top) * 32

rows = []
for i, (name, score, lang) in enumerate(top):
    pct = (score / total) * 100
    bar_w = max(8, int((pct / 100) * 468))
    y = 42 + i * 32
    color = COLORS[i % len(COLORS)]
    rows.append(
        f'<text x="16" y="{y}" fill="#c9d1d9" font-family="sans-serif" font-size="11.5" font-weight="600">{name}</text>'
        f'<text x="484" y="{y}" fill="#8b949e" font-family="monospace" font-size="10.5" text-anchor="end">{lang} · {pct:.1f}%</text>'
        f'<rect x="16" y="{y + 5}" width="468" height="7" rx="3.5" fill="#21262d"/>'
        f'<rect x="16" y="{y + 5}" width="{bar_w}" height="7" rx="3.5" fill="{color}"/>'
    )

svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="500" height="{height}" viewBox="0 0 500 {height}">
  <rect x="0.5" y="0.5" width="499" height="{height - 1}" rx="8" fill="#0d1117" stroke="#30363d"/>
  <text x="16" y="24" fill="#58a6ff" font-family="sans-serif" font-size="12.5" font-weight="bold">📊 Most Active Projects</text>
  {''.join(rows)}
</svg>"""

os.makedirs("assets", exist_ok=True)
with open("assets/projects-chart.svg", "w", encoding="utf-8") as f:
    f.write(svg)