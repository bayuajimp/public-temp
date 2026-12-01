#!/usr/bin/env python3
"""Builds the public pages from _src/ with pandoc (brew install pandoc / apt install pandoc).

  _src/<app>/app.env           APP_NAME, TAGLINE, PLATFORMS, EFFECTIVE_DATE (overrides site.env)
  _src/<app>/privacy.md        -> <app>/privacy/index.html
  _src/<app>/terms.md          -> <app>/terms/index.html
  _src/<app>/support.md        -> <app>/support/index.html
                               -> <app>/index.html (links to the three pages)
  all apps                     -> index.html (home page)

{{KEY}} placeholders are filled from site.env, then the app's app.env. WEBSITE_URL is set to
<SITE_URL>/<app>. Folders starting with "_" (like _template) are skipped.

Usage: python3 tools/build.py
"""
import html
import pathlib
import re
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
SRC = ROOT / "_src"
PAGES = [("privacy", "privacy.md", "Privacy Policy"), ("terms", "terms.md", "Terms of Use"),
         ("support", "support.md", "Support")]


def read_env(path: pathlib.Path) -> dict:
    out = {}
    if path.exists():
        for line in path.read_text(encoding="utf-8").splitlines():
            if "=" in line and not line.strip().startswith("#"):
                k, v = line.split("=", 1)
                out[k.strip()] = v.strip()
    return out


def fill(text: str, values: dict) -> str:
    for k, v in values.items():
        text = text.replace("{{%s}}" % k, v)
    return text


def page(title: str, css: str, nav: str, body: str) -> str:
    return (f'<!doctype html>\n<html lang="en">\n<head>\n<meta charset="utf-8">\n'
            f'<meta name="viewport" content="width=device-width, initial-scale=1">\n'
            f'<title>{html.escape(title)}</title>\n<link rel="stylesheet" href="{css}">\n</head>\n'
            f'<body>\n{nav}\n<main>\n{body}\n</main>\n</body>\n</html>\n')


def main() -> int:
    site = read_env(ROOT / "site.env")
    base = site.get("SITE_URL", "").rstrip("/")
    missing, apps = set(), []
    for app_dir in sorted(p for p in SRC.iterdir() if p.is_dir() and not p.name.startswith("_")):
        slug = app_dir.name
        values = {**site, **read_env(app_dir / "app.env"), "WEBSITE_URL": f"{base}/{slug}"}
        name = values.get("APP_NAME", slug)
        apps.append((slug, name, values.get("TAGLINE", "")))
        links = []
        for sub, src, label in PAGES:
            if not (app_dir / src).exists():
                continue
            md = fill((app_dir / src).read_text(encoding="utf-8"), values)
            missing |= {f"{slug}: {m}" for m in re.findall(r"\{\{([A-Z_]+)\}\}", md)}
            body = subprocess.run(["pandoc", "-f", "gfm", "-t", "html"], input=md, text=True,
                                  capture_output=True, check=True).stdout
            title = md.splitlines()[0].lstrip("# ").strip()
            nav = ('<nav><a href="../">' + html.escape(name) + '</a>'
                   + "".join(f'<a href="../{s}/">{l}</a>' for s, _, l in PAGES) + "</nav>")
            out = ROOT / slug / sub / "index.html"
            out.parent.mkdir(parents=True, exist_ok=True)
            out.write_text(page(title, "../../style.css", nav, body), encoding="utf-8")
            links.append(f'<li><a href="{sub}/">{label}</a></li>')
        body = (f"<h1>{html.escape(name)}</h1>\n<p>{html.escape(values.get('TAGLINE', ''))}</p>\n"
                f'<ul class="links">{"".join(links)}</ul>')
        (ROOT / slug / "index.html").write_text(
            page(name, "../style.css", '<nav><a href="../">All apps</a></nav>', body), encoding="utf-8")
    dev = site.get("DEVELOPER_NAME", "")
    heading = "Games and apps" if "{{" in dev else dev
    cards = "".join(f'<li><a href="{s}/"><strong>{html.escape(n)}</strong><span>{html.escape(t)}</span></a></li>'
                    for s, n, t in apps)
    body = (f"<h1>{html.escape(heading)}</h1>\n<p>Privacy policies, terms and support for my games and apps.</p>\n"
            f'<ul class="apps">{cards}</ul>')
    (ROOT / "index.html").write_text(page(heading, "style.css", "", body), encoding="utf-8")
    if "{{" in dev:
        missing.add("site: DEVELOPER_NAME")
    if missing:
        print("Placeholders still to fill:\n  " + "\n  ".join(sorted(missing)))
    print("Built", len(apps), "app(s):", ", ".join(s for s, _, _ in apps))
    return 0


if __name__ == "__main__":
    sys.exit(main())
