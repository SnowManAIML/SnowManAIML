#!/usr/bin/env python3
"""Queries GitHub GraphQL API and writes assets/live-telemetry.svg (zero external deps)."""
import html
import json
import os
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

USER = os.environ["GH_USER"]
TOKEN = os.environ["GH_TOKEN"]

QUERY = """
query($login: String!) {
  user(login: $login) {
    followers { totalCount }
    repositories(first: 100, ownerAffiliations: OWNER, isFork: false) {
      totalCount
      nodes { stargazerCount }
    }
    contributionsCollection {
      totalCommitContributions
      totalPullRequestContributions
      totalIssueContributions
    }
  }
}
"""

req = urllib.request.Request(
    "https://api.github.com/graphql",
    data=json.dumps({"query": QUERY, "variables": {"login": USER}}).encode("utf-8"),
    headers={
        "Authorization": f"Bearer {TOKEN}",
        "Content-Type": "application/json",
        "User-Agent": "snow-cryo-telemetry",
    },
    method="POST",
)
with urllib.request.urlopen(req, timeout=20) as resp:
    payload = json.loads(resp.read().decode("utf-8"))

u = payload["data"]["user"]
repos = u["repositories"]["totalCount"]
stars = sum(n["stargazerCount"] for n in u["repositories"]["nodes"])
followers = u["followers"]["totalCount"]
commits = u["contributionsCollection"]["totalCommitContributions"]
prs = u["contributionsCollection"]["totalPullRequestContributions"]
updated = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")

svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1100 165" width="1100" height="165">
  <defs>
    <clipPath id="lt8-clip"><rect x="0" y="0" width="1100" height="165" rx="14"/></clipPath>
    <linearGradient id="lt8-bg" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#050A14"/>
      <stop offset="100%" stop-color="#0B1221"/>
    </linearGradient>
    <linearGradient id="lt8-top" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#38BDF8"/>
      <stop offset="50%" stop-color="#A78BFA"/>
      <stop offset="100%" stop-color="#34D399"/>
    </linearGradient>
  </defs>
  <g clip-path="url(#lt8-clip)">
    <rect width="1100" height="165" fill="url(#lt8-bg)"/>
    <rect x="0" y="0" width="1100" height="2.5" fill="url(#lt8-top)"/>
    <text x="28" y="34" fill="#F0F8FF" font-family="ui-monospace,SFMono-Regular,Menlo,Consolas,monospace" font-size="12" font-weight="700" letter-spacing="1.6">SELF-HOSTED GITHUB TELEMETRY // @{html.escape(USER.upper())}</text>
    <text x="1072" y="34" text-anchor="end" fill="#64748B" font-family="ui-monospace,SFMono-Regular,Menlo,Consolas,monospace" font-size="10.5">SYNCED {updated}</text>
    <line x1="28" y1="46" x2="1072" y2="46" stroke="#1E293B" stroke-width="1"/>
    <g font-family="ui-monospace,SFMono-Regular,Menlo,Consolas,monospace">
      <rect x="28" y="62" width="194" height="78" rx="10" fill="#010409" stroke="#1E293B" stroke-width="1"/>
      <text x="46" y="96" fill="#38BDF8" font-size="24" font-weight="800">{commits}</text>
      <text x="46" y="120" fill="#8FA6C0" font-size="10.5" letter-spacing="1.1">COMMITS (1Y)</text>

      <rect x="240" y="62" width="194" height="78" rx="10" fill="#010409" stroke="#1E293B" stroke-width="1"/>
      <text x="258" y="96" fill="#A78BFA" font-size="24" font-weight="800">{prs}</text>
      <text x="258" y="120" fill="#8FA6C0" font-size="10.5" letter-spacing="1.1">PULL REQUESTS</text>

      <rect x="452" y="62" width="194" height="78" rx="10" fill="#010409" stroke="#1E293B" stroke-width="1"/>
      <text x="470" y="96" fill="#7DD3FC" font-size="24" font-weight="800">{stars}</text>
      <text x="470" y="120" fill="#8FA6C0" font-size="10.5" letter-spacing="1.1">TOTAL STARS</text>

      <rect x="664" y="62" width="194" height="78" rx="10" fill="#010409" stroke="#1E293B" stroke-width="1"/>
      <text x="682" y="96" fill="#34D399" font-size="24" font-weight="800">{repos}</text>
      <text x="682" y="120" fill="#8FA6C0" font-size="10.5" letter-spacing="1.1">REPOSITORIES</text>

      <rect x="876" y="62" width="196" height="78" rx="10" fill="#010409" stroke="#1E293B" stroke-width="1"/>
      <text x="894" y="96" fill="#F0F8FF" font-size="24" font-weight="800">{followers}</text>
      <text x="894" y="120" fill="#8FA6C0" font-size="10.5" letter-spacing="1.1">FOLLOWERS</text>
    </g>
    <rect x="0.75" y="0.75" width="1098.5" height="163.5" rx="13.5" fill="none" stroke="#1E293B" stroke-width="1.2"/>
  </g>
</svg>
"""

out = Path("assets/live-telemetry.svg")
out.parent.mkdir(parents=True, exist_ok=True)
out.write_text(svg, encoding="utf-8")
