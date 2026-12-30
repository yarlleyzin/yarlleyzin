"""Draws the statistics panel of the profile README, in a light and a dark version.

Reads only public data (own, non-fork repositories) and uses only the standard library.
Usage: python scripts/stats.py <output folder>
"""
import json
import os
import sys
import urllib.request
from pathlib import Path

USER = "yarlleyzin"
FONT = "-apple-system,BlinkMacSystemFont,'Segoe UI','Noto Sans',Helvetica,Arial,sans-serif"
THEMES = {
    "light": {"ink": "#1f2328", "soft": "#59636e", "ramp": ["#c2410c", "#1f2328", "#6b7580", "#a3abb4", "#d1d7dd"]},
    "dark": {"ink": "#f0f3f6", "soft": "#9198a1", "ramp": ["#ff8a4c", "#f0f3f6", "#9aa4af", "#66707b", "#3d444d"]},
}


def get(path):
    request = urllib.request.Request("https://api.github.com" + path, headers={"User-Agent": "profile-stats"})
    token = os.environ.get("GITHUB_TOKEN")
    if token:
        request.add_header("Authorization", "Bearer " + token)
    with urllib.request.urlopen(request, timeout=30) as response:
        return json.load(response)


def collect():
    languages, releases, downloads = {}, 0, 0
    for repo in get(f"/users/{USER}/repos?per_page=100&type=owner"):
        if repo["fork"] or repo["private"] or repo["name"] == USER:
            continue
        for name, size in get(f"/repos/{USER}/{repo['name']}/languages").items():
            languages[name] = languages.get(name, 0) + size
        for release in get(f"/repos/{USER}/{repo['name']}/releases?per_page=100"):
            releases += 1
            downloads += sum(asset["download_count"] for asset in release["assets"])
    return languages, releases, downloads


def draw(theme, languages, releases, downloads):
    total = sum(languages.values()) or 1
    top = sorted(languages.items(), key=lambda item: -item[1])[:4]
    shares = [(name, size / total) for name, size in top]
    shares.append(("Other", max(0.0, 1 - sum(share for _, share in shares))))

    out = []
    for x, value, label in ((0, releases, "public releases"), (400, downloads, "release downloads")):
        out.append(f'<text x="{x}" y="52" font-size="56" font-weight="600" fill="{theme["ink"]}">{value:,}</text>')
        out.append(f'<text x="{x}" y="90" font-size="26" fill="{theme["soft"]}">{label}</text>')

    x, gap = 0.0, 4
    width = 800 - gap * (len(shares) - 1)
    for (name, share), color in zip(shares, theme["ramp"]):
        out.append(f'<rect x="{x:.1f}" y="134" width="{share * width:.1f}" height="18" fill="{color}"/>')
        x += share * width + gap

    for index, ((name, share), color) in enumerate(zip(shares, theme["ramp"])):
        cx, cy = (index % 3) * 272, 204 + (index // 3) * 46
        out.append(f'<rect x="{cx}" y="{cy - 18}" width="18" height="18" fill="{color}"/>')
        out.append(f'<text x="{cx + 30}" y="{cy}" font-size="26" fill="{theme["ink"]}">{name}'
                   f'<tspan fill="{theme["soft"]}" dx="10">{share * 100:.0f}%</tspan></text>')

    summary = ", ".join(f"{name} {share * 100:.0f}%" for name, share in shares)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 800 264" role="img" font-family="{FONT}">'
            f'<title>{releases} public releases, {downloads} downloads. {summary}</title>{"".join(out)}</svg>\n')


if __name__ == "__main__":
    folder = Path(sys.argv[1] if len(sys.argv) > 1 else "out")
    folder.mkdir(parents=True, exist_ok=True)
    data = collect()
    for name, theme in THEMES.items():
        (folder / f"stats-{name}.svg").write_text(draw(theme, *data), encoding="utf-8")
    print(data)
