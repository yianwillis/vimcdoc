#!/bin/bash
# Explicitly commit and publish the current document changes and HTML.
set -euo pipefail
if [[ $# != 1 ]]; then
    echo "Usage: $0 'commit message'" >&2
    exit 1
fi

root=$(git rev-parse --show-toplevel)
cd "$root"
make check
git commit -a -m "$1"
git push

site=$(mktemp -d)
cleanup() {
    git -C "$root" worktree remove --force "$site" 2>/dev/null || rmdir "$site" 2>/dev/null || true
}
trap cleanup EXIT
if git show-ref --verify --quiet refs/heads/gh-pages; then
    git worktree add "$site" gh-pages
else
    git worktree add -b gh-pages "$site" origin/gh-pages
fi
cp build/html/*.html build/html/*.css build/html/*.js "$site/doc/"
git -C "$site" add -- 'doc/*.html' 'doc/*.css' 'doc/*.js'
if ! git -C "$site" diff --cached --quiet; then
    git -C "$site" commit -m "$1"
fi
git -C "$site" push origin HEAD:gh-pages
