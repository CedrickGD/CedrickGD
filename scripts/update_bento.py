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
    "Kotlin": "#a97bff",
    "Rust": "#dea584",
    "Python": "#3572a5",
    "Svelte": "#ff3e00",
    "C++": "#f34b7d",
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

    top_langs = lang_counts.most_common(5)
    total_lang = sum(c for _, c in top_langs) or 1

    # Build proportional language bar segments (width 244)
    bar_x = 0.0
    bar_rects = []
    legend_items = []
    for idx, (lang, cnt) in enumerate(top_langs):
        w = round((cnt / total_lang) * 244, 1)
        color = LANG_COLORS.get(lang, "#8a7cfb")
        bar_rects.append(f'<rect x="{bar_x:.1f}" y="0" width="{w:.1f}" height="8" fill="{color}"/>')
        bar_x += w
        pct = round((cnt / total_lang) * 100)
        col = idx % 2
        row = idx // 2
        lx = 22 + col * 124
        ly = 148 + row * 19
        legend_items.append(
            f'<circle cx="{lx}" cy="{ly - 4}" r="3.5" fill="{color}"/>'
            f'<text x="{lx + 9}" y="{ly}" class="leg">{lang} <tspan class="dim">{pct}%</tspan></text>'
        )

    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="840" height="212" viewBox="0 0 840 212" role="img" aria-label="Cedrick GitHub Bento Dashboard">
  <defs>
    <linearGradient id="pulseFill" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#38bdf8" stop-opacity="0.35"/>
      <stop offset="100%" stop-color="#38bdf8" stop-opacity="0"/>
    </linearGradient>
    <clipPath id="barClip">
      <rect x="0" y="0" width="244" height="8" rx="4"/>
    </clipPath>
    <style>
      .card {{ fill: #0d1117; stroke: #30363d; stroke-width: 1; }}
      .tile {{ fill: #161b22; stroke: #262c36; stroke-width: 1; }}
      .hdr {{ font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Helvetica, Arial, sans-serif; font-size: 11px; font-weight: 700; letter-spacing: 0.7px; fill: #7dd3fc; }}
      .hdr-v {{ font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Helvetica, Arial, sans-serif; font-size: 11px; font-weight: 700; letter-spacing: 0.7px; fill: #a78bfa; }}
      .big {{ font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Helvetica, Arial, sans-serif; font-size: 28px; font-weight: 800; fill: #f0f6fc; }}
      .sub {{ font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Helvetica, Arial, sans-serif; font-size: 11px; fill: #8b949e; }}
      .stat-k {{ font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Helvetica, Arial, sans-serif; font-size: 12px; fill: #8b949e; }}
      .stat-v {{ font-family: ui-monospace, SFMono-Regular, Menlo, monospace; font-size: 13px; font-weight: 700; fill: #e6edf3; }}
      .leg {{ font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Helvetica, Arial, sans-serif; font-size: 11px; fill: #e6edf3; }}
      .dim {{ fill: #8b949e; }}
      .stack-txt {{ font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Helvetica, Arial, sans-serif; font-size: 12px; font-weight: 600; fill: #e6edf3; }}
      @keyframes pulseGlow {{ 0%, 100% {{ opacity: 1; }} 50% {{ opacity: 0.55; }} }}
      .pulse-line {{ animation: pulseGlow 3s ease-in-out infinite; }}
    </style>
  </defs>

  <!-- Card 1: Activity Pulse + Top Languages (x=0..280) -->
  <rect x="0.5" y="0.5" width="278" height="211" rx="12" class="card"/>
  <text x="18" y="26" class="hdr">ACTIVITY &amp; LANGUAGES</text>
  <g transform="translate(18, 38)">
    <path d="M0,48 L24,42 L48,46 L72,30 L96,34 L120,20 L144,26 L168,14 L192,18 L216,8 L244,12 L244,58 L0,58 Z" fill="url(#pulseFill)"/>
    <polyline points="0,48 24,42 48,46 72,30 96,34 120,20 144,26 168,14 192,18 216,8 244,12" fill="none" stroke="#38bdf8" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" class="pulse-line"/>
    <circle cx="244" cy="12" r="3.5" fill="#38bdf8"/>
  </g>
  <g transform="translate(18, 114)" clip-path="url(#barClip)">
    <rect x="0" y="0" width="244" height="8" fill="#1c2128"/>
    {"".join(bar_rects)}
  </g>
  {"".join(legend_items)}

  <!-- Card 2: Live GitHub Stats (x=292..548) -->
  <rect x="292.5" y="0.5" width="255" height="211" rx="12" class="card"/>
  <text x="310" y="26" class="hdr-v">GITHUB OVERVIEW</text>
  <text x="310" y="70" class="big">{merged_prs:,}</text>
  <text x="310" y="88" class="sub">Merged Pull Requests</text>
  <line x1="310" y1="106" x2="530" y2="106" stroke="#21262d"/>
  <text x="310" y="132" class="stat-k">Public Repositories</text>
  <text x="530" y="132" text-anchor="end" class="stat-v">{public_repos}</text>
  <text x="310" y="160" class="stat-k">Stars Earned</text>
  <text x="530" y="160" text-anchor="end" class="stat-v">{total_stars}</text>
  <text x="310" y="188" class="stat-k">Followers</text>
  <text x="530" y="188" text-anchor="end" class="stat-v">{followers}</text>

  <!-- Card 3: Core Stack Bento Tiles (x=562..840) -->
  <rect x="562.5" y="0.5" width="277" height="211" rx="12" class="card"/>
  <text x="580" y="26" class="hdr">CORE STACK</text>

  <rect x="580" y="42" width="116" height="44" rx="8" class="tile"/>
  <circle cx="596" cy="64" r="4" fill="#3178c6"/>
  <text x="608" y="68" class="stack-txt">TypeScript</text>

  <rect x="706" y="42" width="116" height="44" rx="8" class="tile"/>
  <circle cx="722" cy="64" r="4" fill="#178600"/>
  <text x="734" y="68" class="stack-txt">C# / .NET</text>

  <rect x="580" y="96" width="116" height="44" rx="8" class="tile"/>
  <circle cx="596" cy="118" r="4" fill="#a97bff"/>
  <text x="608" y="122" class="stack-txt">Kotlin</text>

  <rect x="706" y="96" width="116" height="44" rx="8" class="tile"/>
  <circle cx="722" cy="118" r="4" fill="#dea584"/>
  <text x="734" y="122" class="stack-txt">Rust</text>

  <rect x="580" y="150" width="116" height="44" rx="8" class="tile"/>
  <circle cx="596" cy="172" r="4" fill="#3572a5"/>
  <text x="608" y="176" class="stack-txt">Python</text>

  <rect x="706" y="150" width="116" height="44" rx="8" class="tile"/>
  <circle cx="722" cy="172" r="4" fill="#ff3e00"/>
  <text x="734" y="176" class="stack-txt">Svelte</text>
</svg>
'''
    os.makedirs(os.path.dirname(OUT_PATH), exist_ok=True)
    with open(OUT_PATH, "w") as f:
        f.write(svg)
    print(f"Generated {OUT_PATH}: PRs={merged_prs}, repos={public_repos}, stars={total_stars}, langs={top_langs}")

if __name__ == "__main__":
    main()
