#!/usr/bin/env bash
# Publish the standard to GitHub, enable Pages, and create the release.
#
# Run this from your own terminal after `gh auth login`. It needs `repo` and
# `workflow` scopes (workflow because .github/workflows is pushed). It is
# idempotent: an existing repository, Pages site, tag, or release is reused.
#
# Usage:
#   scripts/publish.sh [--dry-run] [--skip-checks] [--allow-dirty]
#
# This script is intentionally not run by CI.
set -euo pipefail

OWNER="Joey727"
NAME="agents-md-standard"
REPO="$OWNER/$NAME"
SITE_URL="https://joey727.github.io/agents-md-standard/"
DESCRIPTION="A workflow and verification standard for AI coding agents: evidence, previews, and honest reports."
TOPICS=("ai-agents" "coding-agents" "agents-md" "software-engineering" "verification" "code-review" "developer-tools")

DRY_RUN=0
SKIP_CHECKS=0
ALLOW_DIRTY=0

usage() {
  cat <<'EOF'
Publish the standard to GitHub, enable Pages, and create the release.

Usage:
  scripts/publish.sh [options]

Options:
  --dry-run      Print the commands without running them.
  --skip-checks  Skip `make check` (not recommended).
  --allow-dirty  Allow publishing with uncommitted changes.
  -h, --help     Show this message.

Prerequisites: git, gh, and an authenticated gh session with `repo` and
`workflow` scopes. Run `gh auth status` first.
EOF
}

die() {
  printf 'error: %s\n' "$*" >&2
  exit 1
}

while [ $# -gt 0 ]; do
  case "$1" in
    --dry-run) DRY_RUN=1 ;;
    --skip-checks) SKIP_CHECKS=1 ;;
    --allow-dirty) ALLOW_DIRTY=1 ;;
    -h|--help) usage; exit 0 ;;
    *) die "unknown option: $1 (try --help)" ;;
  esac
  shift
done

SCRIPT_DIR=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
ROOT=$(CDPATH= cd -- "$SCRIPT_DIR/.." && pwd)
cd "$ROOT"

VERSION=$(tr -d '[:space:]' < VERSION)
TAG="v$VERSION"
ZIP_NAME="$NAME-$VERSION.zip"
DIST="$ROOT/dist"

say() { printf '\n==> %s\n' "$*"; }

run() {
  if [ "$DRY_RUN" -eq 1 ]; then
    printf 'would: %s\n' "$*"
  else
    "$@"
  fi
}

[ -f AGENTS.md ] || die "run this from the repository root"
[ -f VERSION ] || die "missing VERSION"
git rev-parse --is-inside-work-tree >/dev/null 2>&1 || die "not a git repository"

say "Repository: $REPO"
say "Version:    $VERSION ($TAG)"
say "Site:       $SITE_URL"

if [ "$DRY_RUN" -eq 0 ]; then
  command -v gh >/dev/null 2>&1 || die "gh is not installed"
  gh auth status >/dev/null 2>&1 || die "gh is not authenticated; run: gh auth login"
fi

BRANCH=$(git branch --show-current)
[ "$BRANCH" = "main" ] || die "publish from main (currently on '$BRANCH')"

if [ "$ALLOW_DIRTY" -eq 0 ] && [ -n "$(git status --porcelain)" ]; then
  git status --short >&2
  die "working tree is dirty; commit first or pass --allow-dirty"
fi

if [ "$SKIP_CHECKS" -eq 0 ]; then
  say "Running the full local gate"
  run make check
  run make test
fi

say "Checking GitHub authentication"
if [ "$DRY_RUN" -eq 0 ]; then
  gh auth status
fi

say "Creating or reusing the repository"
if [ "$DRY_RUN" -eq 0 ] && gh repo view "$REPO" >/dev/null 2>&1; then
  echo "repository already exists"
  if git remote get-url origin >/dev/null 2>&1; then
    ORIGIN=$(git remote get-url origin)
    case "$ORIGIN" in
      *"$REPO"*) ;;
      *) die "origin points at $ORIGIN, not $REPO" ;;
    esac
  else
    run git remote add origin "https://github.com/$REPO.git"
  fi
else
  run gh repo create "$REPO" --public --source . --remote origin --description "$DESCRIPTION"
fi

say "Pushing main"
run git push -u origin main

say "Setting repository metadata"
run gh repo edit "$REPO" --description "$DESCRIPTION" --homepage "$SITE_URL"
for topic in "${TOPICS[@]}"; do
  run gh repo edit "$REPO" --add-topic "$topic"
done

say "Enabling GitHub Pages (main branch, /docs)"
if [ "$DRY_RUN" -eq 1 ]; then
  echo "would: PUT /repos/$REPO/pages {\"source\":{\"branch\":\"main\",\"path\":\"/docs\"}}"
else
  PAGES_JSON='{"source":{"branch":"main","path":"/docs"},"build_type":"legacy"}'
  if ! printf '%s' "$PAGES_JSON" | gh api --method POST "repos/$REPO/pages" --input - >/dev/null 2>&1; then
    printf '%s' "$PAGES_JSON" | gh api --method PUT "repos/$REPO/pages" --input - >/dev/null
  fi
  echo "Pages source: main /docs"
fi

say "Creating tag $TAG"
if git rev-parse "$TAG" >/dev/null 2>&1; then
  echo "tag already exists"
  run git push origin "$TAG"
else
  run git tag -a "$TAG" -m "AGENTS.md Standard $VERSION"
  run git push origin "$TAG"
fi

say "Building release assets"
run mkdir -p "$DIST"
run git archive --format=zip --prefix="$NAME-$VERSION/" -o "$DIST/$ZIP_NAME" HEAD
if [ "$DRY_RUN" -eq 0 ]; then
  ( cd "$DIST" && shasum -a 256 "$ZIP_NAME" > SHA256SUMS && cat SHA256SUMS )
else
  echo "would: shasum -a 256 $ZIP_NAME > $DIST/SHA256SUMS"
fi

say "Creating or updating the GitHub release"
if [ "$DRY_RUN" -eq 0 ] && gh release view "$TAG" --repo "$REPO" >/dev/null 2>&1; then
  gh release upload "$TAG" "$DIST/$ZIP_NAME" "$DIST/SHA256SUMS" --repo "$REPO" --clobber
else
  run gh release create "$TAG" "$DIST/$ZIP_NAME" "$DIST/SHA256SUMS" \
    --repo "$REPO" \
    --title "AGENTS.md Standard $VERSION" \
    --generate-notes
fi

say "Done"
cat <<EOF

Repository: https://github.com/$REPO
Site:       $SITE_URL
Release:    https://github.com/$REPO/releases/tag/$TAG

Manual follow-ups:
  1. Upload site/assets/img/social-preview.png in Settings -> Social preview.
  2. Check Settings -> Pages after the first build finishes.
  3. Add branch protection for main and require the CI checks.
EOF
