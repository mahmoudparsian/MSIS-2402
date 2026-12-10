#!/usr/bin/env bash
# Render notebooks 01-06 as read-only HTML pages for the "👁️ View" links in README.md.
#
#   bash build_view_pages.sh          (run from this folder; needs flights.duckdb)
#
# GitHub Pages can't run these notebooks (flights.duckdb and the data are not in the
# repository), so the pages are rendered here, committed in view_pages/, and copied to
# GitHub Pages by .github/scripts/build_notebook_pages.sh. Re-run after editing a notebook.
#
# The notebooks run from a temporary copy of this folder WITHOUT .env, so notebook 06
# shows "API key: missing" and the pages never contain anything from your .env.
set -eu
here="$(cd "$(dirname "$0")" && pwd)"
[ -f "$here/flights.duckdb" ] || { echo "flights.duckdb not found: build it first (see README.md)"; exit 1; }

tmp="$(mktemp -d)"
trap 'rm -rf "$tmp"' EXIT
cp "$here"/0[1-6]_*.py "$here/plot_helpers.py" "$tmp/"
ln -s "$here/flights.duckdb" "$tmp/flights.duckdb"
mkdir -p "$here/view_pages"

cd "$tmp"
for nb in 0[1-6]_*.py; do
  env -u ANTHROPIC_API_KEY python3 -m marimo export html "$nb" -o "$here/view_pages/${nb%.py}.html" > /dev/null
  echo "ok  view_pages/${nb%.py}.html"
done
