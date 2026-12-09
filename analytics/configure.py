#!/usr/bin/env python3
"""Activate or disable Cloudflare Web Analytics on this GitHub Pages site.

The site's Cloudflare Web Analytics token is intended to be embedded in publicly
served HTML. Never use a Cloudflare API key here.
"""
from __future__ import annotations

import argparse
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
START = "<!-- SITE_ANALYTICS_BEGIN -->"
END = "<!-- SITE_ANALYTICS_END -->"
REGION = re.compile(re.escape(START) + r".*?" + re.escape(END), re.DOTALL)
TOKEN = re.compile(r"[a-zA-Z0-9_-]{16,128}\Z")
SCRIPT = "https://static.cloudflareinsights.com/beacon.min.js"
EMPTY = (
    START + "\n"
    "<!-- Activate Cloudflare Web Analytics using analytics/configure.py after adding your site. -->\n"
    + END
)


def content(token: str | None, is_fstring: bool) -> str:
    if not token:
        return EMPTY
    json_token = '{"token":"' + token + '"}'
    # blog/build.py emits HTML from an f-string, where literal braces are doubled.
    if is_fstring:
        json_token = json_token.replace("{", "{{").replace("}", "}}")
    tag = (
        '<script type="module" defer src="' + SCRIPT +
        '" data-cf-beacon=\'' + json_token + "'></script>"
    )
    return START + "\n" + tag + "\n" + END


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--token", help="Public Web Analytics site token from Cloudflare (not an API key)")
    mode.add_argument("--disable", action="store_true", help="Remove the beacon from marked pages")
    parser.add_argument("--dry-run", action="store_true", help="Show proposed changes without editing")
    args = parser.parse_args()

    if args.token and not TOKEN.fullmatch(args.token):
        parser.error("Unexpected token format. Use the site token from Cloudflare Web Analytics.")

    targets = sorted(ROOT.rglob("*.html")) + [ROOT / "blog" / "build.py"]
    changed = []
    skipped = []
    for path in targets:
        if ".git" in path.parts:
            continue
        original = path.read_text(encoding="utf-8")
        matches = list(REGION.finditer(original))
        if len(matches) != 1:
            if path.name == "index.html" or path.name == "build.py":
                raise ValueError(f"Expected exactly one analytics marker in {path}")
            skipped.append(path.relative_to(ROOT))
            continue

        replacement = content(None if args.disable else args.token, path.name == "build.py")
        updated = REGION.sub(lambda _: replacement, original)
        if updated != original:
            changed.append(path.relative_to(ROOT))
            if not args.dry_run:
                path.write_text(updated, encoding="utf-8")

    operation = "Would update" if args.dry_run else "Updated"
    print(f"{operation} {len(changed)} source files. {len(skipped)} unmarked HTML files skipped.")
    for item in changed:
        print(f"  {item}")
    print("Tracking is not live until the configured site is deployed and the Cloudflare account is active.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
