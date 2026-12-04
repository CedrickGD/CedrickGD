#!/usr/bin/env python3
import json
import os
import urllib.request
from collections import Counter

USERNAME = os.environ.get("GH_USERNAME", "CedrickGD")
TOKEN = os.environ.get("GITHUB_TOKEN", "")
OUT_PATH = os.path.join(os.path.dirname(__file__), "..", "assets", "header.svg")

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
    req.add_header("User-Agent", "cedrick-profile")
    if TOKEN:
        req.add_header("Authorization", f"Bearer {TOKEN}")
    with urllib.request.urlopen(req, timeout=20) as resp:
        return json.loads(resp.read().decode())

def main():
    user = gh_get(f"https://api.github.com/users/{USERNAME}")
    repos = gh_get(f"https://api.github.com/users/{USERNAME}/repos?per_page=100&type=owner")
    prs_data = gh_get(f"https://api.github.com/search/issues?q=author:{USERNAME}+type:pr+is:merged")

    public_repos = user.get("public_repos", len(repos))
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

    bar_x = 0.0
    bar_rects = []
    for lang, cnt in top_langs:
        w = round((cnt / total_lang) * 320, 1)
        color = LANG_COLORS.get(lang, "#8b949e")
        bar_rects.append(f'<rect x="{bar_x:.1f}" y="0" width="{w:.1f}" height="5" fill="{color}"/>')
        bar_x += w

    lang_summary = "  ·  ".join(f"{l} {round((c/total_lang)*100)}%" for l, c in top_langs[:3])

    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="840" height="148" viewBox="0 0 840 148" role="img" aria-label="Cedrick">
  <defs>
    <clipPath id="barClip">
      <rect x="0" y="0" width="320" height="5" rx="2.5"/>
    </clipPath>
    <style>
      .name {{ font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Helvetica, Arial, sans-serif; font-size: 28px; font-weight: 700; letter-spacing: -0.6px; fill: #f0f6fc; }}
      .meta {{ font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Helvetica, Arial, sans-serif; font-size: 13px; fill: #8b949e; }}
      .num {{ font-family: ui-monospace, SFMono-Regular, Menlo, monospace; font-size: 20px; font-weight: 700; fill: #f0f6fc; }}
      .lbl {{ font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Helvetica, Arial, sans-serif; font-size: 11px; fill: #8b949e; }}
      .langs {{ font-family: ui-monospace, SFMono-Regular, Menlo, monospace; font-size: 11px; fill: #8b949e; }}
    </style>
  </defs>

  <rect x="0.5" y="0.5" width="839" height="147" rx="8" fill="#0d1117" stroke="#21262d"/>

  <!-- Left: Identity -->
  <text x="28" y="50" class="name">Cedrick</text>
  <text x="28" y="74" class="meta">Telekom Apprentice  ·  20  ·  Germany</text>
  <text x="28" y="114" class="langs">C++  ·  C#  ·  TypeScript  ·  Kotlin  ·  Rust  ·  Python</text>

  <!-- Vertical divider -->
  <line x1="472" y1="24" x2="472" y2="124" stroke="#21262d"/>

  <!-- Right: Live Stats -->
  <text x="496" y="48" class="num">{merged_prs:,}</text>
  <text x="496" y="65" class="lbl">Merged PRs</text>

  <text x="620" y="48" class="num">{public_repos}</text>
  <text x="620" y="65" class="lbl">Repos</text>

  <text x="724" y="48" class="num">{total_stars}</text>
  <text x="724" y="65" class="lbl">Stars</text>

  <g transform="translate(496, 92)" clip-path="url(#barClip)">
    <rect x="0" y="0" width="320" height="5" fill="#161b22"/>
    {"".join(bar_rects)}
  </g>
  <text x="496" y="116" class="langs">{lang_summary}</text>
</svg>
'''
    os.makedirs(os.path.dirname(OUT_PATH), exist_ok=True)
    with open(OUT_PATH, "w") as f:
        f.write(svg)
    print(f"Generated {OUT_PATH}: PRs={merged_prs}, repos={public_repos}, stars={total_stars}")

if __name__ == "__main__":
    main()
