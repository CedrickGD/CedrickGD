#!/usr/bin/env python3
import json
import os
import urllib.request
from collections import Counter

USERNAME = os.environ.get("GH_USERNAME", "CedrickGD")
TOKEN = os.environ.get("GITHUB_TOKEN", "")
OUT_PATH = os.path.join(os.path.dirname(__file__), "..", "assets", "bento.svg")

LANG_COLORS = {
    "TypeScript": "#3178c6",
    "JavaScript": "#f1e05a",
    "C#": "#178600",
    "C++": "#f34b7d",
    "Kotlin": "#a97bff",
    "Rust": "#dea584",
    "Python": "#3572a5",
    "Svelte": "#ff3e00",
    "PowerShell": "#012456",
    "HTML": "#e34c26",
    "CSS": "#563d7c",
    "Lua": "#000080",
}

def gh_get(url):
    req = urllib.request.Request(url)
    req.add_header("Accept", "application/vnd.github+json")
    req.add_header("User-Agent", "cedrick-profile-bento")
    if TOKEN:
        req.add_header("Authorization", f"Bearer {TOKEN}")
    with urllib.request.urlopen(req, timeout=20) as resp:
        return json.loads(resp.read().decode())

def main():
    user = gh_get(f"https://api.github.com/users/{USERNAME}")
    repos = gh_get(f"https://api.github.com/users/{USERNAME}/repos?per_page=100&type=owner")
    prs_data = gh_get(f"https://api.github.com/search/issues?q=author:{USERNAME}+type:pr+is:merged")

    public_repos = user.get("public_repos", len(repos))
    followers = user.get("followers", 0)
    total_stars = sum(r.get("stargazer_count", r.get("stargazers_count", 0)) for r in repos)
    merged_prs = prs_data.get("total_count", 0)

    lang_counts = Counter()
    for r in repos:
        if r.get("fork"):
            continue
        lang = r.get("language")
        if lang and lang not in ("Batchfile",):
            lang_counts[lang] += 1

    top_langs = lang_counts.most_common(6)
    total_lang = sum(c for _, c in top_langs) or 1

    bar_x = 0.0
    bar_rects = []
    legend_items = []
    for idx, (lang, cnt) in enumerate(top_langs):
        w = round((cnt / total_lang) * 244, 1)
        color = LANG_COLORS.get(lang, "#8b949e")
        bar_rects.append(f'<rect x="{bar_x:.1f}" y="0" width="{w:.1f}" height="8" fill="{color}"/>')
        bar_x += w
        pct = round((cnt / total_lang) * 100)
        col = idx % 2
        row = idx // 2
        lx = 22 + col * 124
        ly = 84 + row * 26
        legend_items.append(
            f'<circle cx="{lx}" cy="{ly - 4}" r="3.5" fill="{color}"/>'
            f'<text x="{lx + 10}" y="{ly}" class="leg">{lang} <tspan class="dim">{pct}%</tspan></text>'
        )

    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="840" height="178" viewBox="0 0 840 178" role="img" aria-label="Cedrick GitHub Stats">
  <defs>
    <clipPath id="barClip">
      <rect x="0" y="0" width="244" height="8" rx="4"/>
    </clipPath>
    <style>
      .card {{ fill: #0d1117; stroke: #30363d; stroke-width: 1; }}
      .tile {{ fill: #161b22; stroke: #21262d; stroke-width: 1; }}
      .hdr {{ font-family: ui-monospace, SFMono-Regular, Menlo, monospace; font-size: 11px; font-weight: 600; letter-spacing: 0.5px; fill: #8b949e; }}
      .big {{ font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Helvetica, Arial, sans-serif; font-size: 26px; font-weight: 700; fill: #e6edf3; }}
      .sub {{ font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Helvetica, Arial, sans-serif; font-size: 11px; fill: #8b949e; }}
      .stat-k {{ font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Helvetica, Arial, sans-serif; font-size: 12px; fill: #8b949e; }}
      .stat-v {{ font-family: ui-monospace, SFMono-Regular, Menlo, monospace; font-size: 12.5px; font-weight: 600; fill: #e6edf3; }}
      .leg {{ font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Helvetica, Arial, sans-serif; font-size: 11.5px; fill: #e6edf3; }}
      .dim {{ fill: #8b949e; }}
      .stack-txt {{ font-family: ui-monospace, SFMono-Regular, Menlo, monospace; font-size: 11.5px; font-weight: 600; fill: #e6edf3; }}
    </style>
  </defs>

  <!-- Card 1: Languages -->
  <rect x="0.5" y="0.5" width="278" height="177" rx="10" class="card"/>
  <text x="18" y="28" class="hdr">LANGUAGES</text>
  <g transform="translate(18, 44)" clip-path="url(#barClip)">
    <rect x="0" y="0" width="244" height="8" fill="#161b22"/>
    {"".join(bar_rects)}
  </g>
  {"".join(legend_items)}

  <!-- Card 2: GitHub Stats -->
  <rect x="292.5" y="0.5" width="255" height="177" rx="10" class="card"/>
  <text x="310" y="28" class="hdr">GITHUB</text>
  <text x="310" y="64" class="big">{merged_prs:,}</text>
  <text x="310" y="81" class="sub">merged pull requests</text>
  <line x1="310" y1="96" x2="530" y2="96" stroke="#21262d"/>
  <text x="310" y="119" class="stat-k">Public repos</text>
  <text x="530" y="119" text-anchor="end" class="stat-v">{public_repos}</text>
  <text x="310" y="141" class="stat-k">Stars</text>
  <text x="530" y="141" text-anchor="end" class="stat-v">{total_stars}</text>
  <text x="310" y="163" class="stat-k">Followers</text>
  <text x="530" y="163" text-anchor="end" class="stat-v">{followers}</text>

  <!-- Card 3: Stack -->
  <rect x="562.5" y="0.5" width="277" height="177" rx="10" class="card"/>
  <text x="580" y="28" class="hdr">STACK</text>

  <rect x="580" y="42" width="116" height="36" rx="6" class="tile"/>
  <circle cx="595" cy="60" r="3.5" fill="#f34b7d"/>
  <text x="606" y="64" class="stack-txt">C++</text>

  <rect x="706" y="42" width="116" height="36" rx="6" class="tile"/>
  <circle cx="721" cy="60" r="3.5" fill="#178600"/>
  <text x="732" y="64" class="stack-txt">C# / .NET</text>

  <rect x="580" y="86" width="116" height="36" rx="6" class="tile"/>
  <circle cx="595" cy="104" r="3.5" fill="#3178c6"/>
  <text x="606" y="108" class="stack-txt">TypeScript</text>

  <rect x="706" y="86" width="116" height="36" rx="6" class="tile"/>
  <circle cx="721" cy="104" r="3.5" fill="#a97bff"/>
  <text x="732" y="108" class="stack-txt">Kotlin</text>

  <rect x="580" y="130" width="116" height="36" rx="6" class="tile"/>
  <circle cx="595" cy="148" r="3.5" fill="#dea584"/>
  <text x="606" y="152" class="stack-txt">Rust</text>

  <rect x="706" y="130" width="116" height="36" rx="6" class="tile"/>
  <circle cx="721" cy="148" r="3.5" fill="#3572a5"/>
  <text x="732" y="152" class="stack-txt">Python</text>
</svg>
'''
    os.makedirs(os.path.dirname(OUT_PATH), exist_ok=True)
    with open(OUT_PATH, "w") as f:
        f.write(svg)
    print(f"Generated {OUT_PATH}: PRs={merged_prs}, repos={public_repos}, stars={total_stars}, langs={top_langs}")

if __name__ == "__main__":
    main()
