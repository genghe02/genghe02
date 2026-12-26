"""Render He Geng's profile from the public view of GitHub's API."""
from pathlib import Path
from math import cos, sin, pi
import json
import subprocess

ROOT = Path(__file__).resolve().parents[1]
USER = "genghe02"


def stats():
    # gh uses the workflow's built-in repository token, not a personal token.
    query = """
    query($login: String!, $endCursor: String) {
      user(login: $login) {
        repositories(first: 100, after: $endCursor,
                     ownerAffiliations: [OWNER], privacy: PUBLIC) {
          pageInfo { hasNextPage endCursor }
          nodes { isFork stargazerCount }
        }
        contributionsCollection {
          totalCommitContributions
          contributionCalendar {
            totalContributions
            weeks { contributionDays { contributionCount } }
          }
        }
      }
    }
    """
    pages = json.loads(subprocess.check_output([
        "gh", "api", "graphql", "--paginate", "--slurp",
        "-f", f"login={USER}", "-f", f"query={query}",
    ]))
    users = [page["data"]["user"] for page in pages]
    repos = [repo for user in users for repo in user["repositories"]["nodes"]]
    activity = users[0]["contributionsCollection"]
    calendar = activity["contributionCalendar"]
    return dict(
        stars=sum(r["stargazerCount"] for r in repos if not r["isFork"]),
        repos=len(repos),
        commits=activity["totalCommitContributions"],
        days=sum(day["contributionCount"] > 0 for week in calendar["weeks"]
                 for day in week["contributionDays"]),
        total=calendar["totalContributions"],
    )


# All icons use the same 24-unit grid.
ICONS = (
    "M12 2 15 8.4 22 9.4 17 14.4 18.2 21.5 12 18.1 5.8 21.5 7 14.4 2 9.4 9 8.4Z",
    "M4 19V5a3 3 0 0 1 3-3h12v15H7a2.5 2.5 0 0 0 0 5h12v-5M8 6h4",
    "M1 12h5.5m11 0H23M17.5 12a5.5 5.5 0 1 0-11 0 5.5 5.5 0 1 0 11 0",
    "M5 5h14q2 0 2 2v12q0 2-2 2H5q-2 0-2-2V7q0-2 2-2Zm-2 5h18M8 2v5m8-5v5M8.5 15.2l2.4 2.4 4.7-4.7",
)


def orbit(commits, total):
    # The bright arc is the share of contributions that were commits.
    share = min(commits / total, 1) if total else 0
    arc = 2 * pi * 97 * share
    dots = []
    for i in range(60):
        angle = i * pi / 30
        radius = 1.9 if i % 5 == 0 else 1
        dots.append(f'<circle cx="{113*sin(angle):.1f}" cy="{-113*cos(angle):.1f}" r="{radius}"/>')
    return f"""
    <g fill="#b0a3d4" opacity=".59">{''.join(dots)}</g>
    <ellipse rx="170" ry="48" transform="rotate(-29)" fill="none" stroke="#756294" stroke-width="1.25"/>
    <g transform="rotate(-29)">
      <circle cx="-170" r="5" fill="#ffda76"/>
      <circle cx="170" r="4" fill="#a9fff5"/>
    </g>
    <circle r="97" fill="#191628" stroke="#472941" stroke-width="12"/>
    <circle r="97" fill="none" stroke="url(#arc)" stroke-width="12"
            stroke-linecap="round" stroke-dasharray="{arc:.2f} 610"
            transform="rotate(-90)" opacity="{int(share > 0)}"/>
    <g text-anchor="middle">
      <text y="-14" fill="#b9fff5" font-size="{56 if total < 1000 else 42}" font-weight="700">{total:,}</text>
      <text y="15" fill="#f6f3ff" font-size="18" font-weight="600">contributions</text>
      <text y="39" fill="#c6bed9" font-size="16">in the last year</text>
    </g>"""


def render(stars, repos, commits, days, total, mobile=False):
    width, height = (420, 508) if mobile else (840, 314)
    cx, cy, scale = (210, 216, .90) if mobile else (642, 157, 1)
    left, top, step = (25, 364, 38) if mobile else (38, 136, 43)
    end = 391 if mobile else 428
    rows = []
    for i, (label, number) in enumerate((
        ("Stars earned", stars), ("Public repositories", repos),
        ("Commits", commits), ("Active days", days),
    )):
        y = top + step*i
        footnote = '<tspan dx="8" fill="#b7afcb" font-size="16" font-weight="400">· last year</tspan>' if i >= 2 else ''
        rows.append(f"""
    <g transform="translate({left} {y})">
      <path d="{ICONS[i]}" transform="translate(0 -19)" stroke="#ffdb70" stroke-width="2"
            stroke-linecap="round" stroke-linejoin="round" fill="none"/>
      <text x="38" font-size="20" font-weight="600">{label}{footnote}</text>
      <text x="{end-left}" text-anchor="end" font-size="23" font-weight="700">{number:,}</text>
    </g>""")
    title_x, align = (210, "middle") if mobile else (38, "start")
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}"
     viewBox="0 0 {width} {height}" role="img" aria-labelledby="title desc">
  <title id="title">He Geng’s GitHub Stats</title>
  <desc id="desc">{stars} stars across {repos} public repositories. {total} contributions in the last year,
    including {commits} commits, across {days} active days. The pink arc shows the share of commits.</desc>
  <defs>
    <radialGradient id="bg" cx="{cx/width:.3f}" cy="{cy/height:.3f}" r=".51">
      <stop stop-color="#31223f"/><stop offset="1" stop-color="#151421"/>
    </radialGradient>
    <linearGradient id="arc" x1="0" y1="0" x2=".95" y2=".55">
      <stop stop-color="#ae77fb"/><stop offset=".6" stop-color="#eb508f"/><stop offset="1" stop-color="#ff7093"/>
    </linearGradient>
    <path id="spark" d="M0 -9 Q1 -1 8 0 Q1 1 0 9 Q-1 1 -8 0 Q-1 -1 0 -9"/>
  </defs>
  <rect width="100%" height="100%" rx="16" fill="url(#bg)"/>
  <g font-family="Arial, Helvetica, sans-serif" fill="#b9fff5">
    <g text-anchor="{align}">
      <text x="{title_x}" y="{47 if mobile else 56}" font-size="{28 if mobile else 33}" font-weight="700"
            letter-spacing="-.7" fill="#ff5896">He Geng’s GitHub Stats</text>
      <text x="{title_x}" y="{74 if mobile else 87}" font-size="{16 if mobile else 19}" fill="#d0c9e1">Code LLMs · Compression · Interpretability</text>
    </g>
    {''.join(rows)}
    <g transform="translate({cx} {cy}) scale({scale})">
      <use href="#spark" transform="translate(-129 -72)" fill="#ffdb70"/>
      <use href="#spark" transform="translate(-152 -46) scale(.55)" fill="#b4fff5"/>
      <use href="#spark" transform="translate(135 53) scale(.7)" fill="#fdb2cc"/>
      <use href="#spark" transform="translate(115 90)" fill="#ffdb70"/>
      <circle cx="-142" cy="12" r="2.5" fill="#c695fb"/>
      <circle cx="150" cy="18" r="2" fill="#b9fff5"/>
      {orbit(commits, total)}
    </g>
  </g>
</svg>
"""


if __name__ == "__main__":
    values = stats()
    assets = ROOT / "assets"
    assets.mkdir(exist_ok=True)
    for name, mobile in [("stats.svg", False), ("stats-mobile.svg", True)]:
        (assets / name).write_text(render(**values, mobile=mobile), encoding="utf-8")
