#!/usr/bin/env bash
# Install the AGENTS.md standard into a repository.
#
# Usage:
#   scripts/install.sh [--modular] [--force] [--dry-run] [TARGET]
#
# TARGET defaults to the current directory. The script verifies the checksum of
# the standard before copying it, refuses to overwrite an existing AGENTS.md
# (or .agents/ directory) unless --force is passed, and never writes outside
# TARGET.
set -euo pipefail

usage() {
  cat <<'EOF'
Install the AGENTS.md standard into a repository.

Usage:
  scripts/install.sh [options] [TARGET]

Options:
  --modular   Install the modular core (AGENTS.md + .agents/) instead of the
              canonical monolith.
  --force     Overwrite AGENTS.md and .agents/ if they already exist.
  --dry-run   Print what would happen without writing anything.
  -h, --help  Show this message.

TARGET defaults to the current directory.

The canonical monolith is the recommended install. The modular variant is a
derived convenience; see variants/modular/README.md.
EOF
}

die() {
  printf 'error: %s\n' "$*" >&2
  exit 1
}

MODULAR=0
FORCE=0
DRY_RUN=0
TARGET=""

while [ $# -gt 0 ]; do
  case "$1" in
    --modular) MODULAR=1 ;;
    --force) FORCE=1 ;;
    --dry-run) DRY_RUN=1 ;;
    -h|--help) usage; exit 0 ;;
    --*) die "unknown option: $1 (try --help)" ;;
    *)
      [ -z "$TARGET" ] || die "only one TARGET may be given"
      TARGET="$1"
      ;;
  esac
  shift
done

SCRIPT_DIR=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
REPO_ROOT=$(CDPATH= cd -- "$SCRIPT_DIR/.." && pwd)
TARGET=${TARGET:-$PWD}

[ -d "$TARGET" ] || die "target is not a directory: $TARGET"
TARGET=$(CDPATH= cd -- "$TARGET" && pwd)

if [ "$TARGET" = "$REPO_ROOT" ]; then
  die "refusing to install into the standard's own repository ($TARGET)"
fi

if [ "$MODULAR" -eq 1 ]; then
  SOURCE_DIR="$REPO_ROOT/variants/modular"
  LABEL="modular core"
else
  SOURCE_DIR="$REPO_ROOT"
  LABEL="canonical monolith"
fi

[ -f "$SOURCE_DIR/AGENTS.md" ] || die "missing $SOURCE_DIR/AGENTS.md"
[ -f "$SOURCE_DIR/AGENTS.sha256" ] || die "missing $SOURCE_DIR/AGENTS.sha256"

# ---- verify the checksum ----------------------------------------------------
cd "$SOURCE_DIR"
if command -v shasum >/dev/null 2>&1; then
  shasum -a 256 -c AGENTS.sha256 >/dev/null || die "checksum verification failed for $SOURCE_DIR/AGENTS.md"
elif command -v sha256sum >/dev/null 2>&1; then
  sha256sum -c AGENTS.sha256 >/dev/null || die "checksum verification failed for $SOURCE_DIR/AGENTS.md"
else
  die "need shasum or sha256sum to verify the standard"
fi

if [ "$MODULAR" -eq 1 ]; then
  [ -d "$SOURCE_DIR/.agents" ] || die "missing $SOURCE_DIR/.agents"
fi

# ---- collision checks -------------------------------------------------------
if [ -e "$TARGET/AGENTS.md" ] && [ "$FORCE" -ne 1 ]; then
  die "$TARGET/AGENTS.md already exists; move it aside or pass --force"
fi
if [ "$MODULAR" -eq 1 ] && [ -e "$TARGET/.agents" ] && [ "$FORCE" -ne 1 ]; then
  die "$TARGET/.agents already exists; move it aside or pass --force"
fi

say() {
  printf '%s\n' "$*"
}

run() {
  if [ "$DRY_RUN" -eq 1 ]; then
    printf 'would: %s\n' "$*"
  else
    "$@"
  fi
}

say "Installing the $LABEL into $TARGET"

run cp -f "$SOURCE_DIR/AGENTS.md" "$TARGET/AGENTS.md"
run cp -f "$SOURCE_DIR/AGENTS.sha256" "$TARGET/AGENTS.sha256"

if [ "$MODULAR" -eq 1 ]; then
  run mkdir -p "$TARGET/.agents"
  run cp -f "$SOURCE_DIR"/.agents/*.md "$TARGET/.agents/"
fi

if [ -f "$REPO_ROOT/PROJECT.template.md" ]; then
  if [ -e "$TARGET/PROJECT.template.md" ] && [ "$FORCE" -ne 1 ]; then
    say "Keeping existing PROJECT.template.md"
  else
    run cp -f "$REPO_ROOT/PROJECT.template.md" "$TARGET/PROJECT.template.md"
  fi
  if [ ! -e "$TARGET/PROJECT.md" ]; then
    run cp -f "$REPO_ROOT/PROJECT.template.md" "$TARGET/PROJECT.md"
    if [ "$DRY_RUN" -eq 1 ]; then
      say "Would create PROJECT.md from the template."
    else
      say "Created PROJECT.md from the template; fill it in before the first task."
    fi
  else
    say "Keeping existing PROJECT.md"
  fi
fi

if [ "$MODULAR" -eq 0 ] && [ -f "$REPO_ROOT/REVIEW-PROMPT.md" ]; then
  if [ -e "$TARGET/REVIEW-PROMPT.md" ] && [ "$FORCE" -ne 1 ]; then
    say "Keeping existing REVIEW-PROMPT.md"
  else
    run cp -f "$REPO_ROOT/REVIEW-PROMPT.md" "$TARGET/REVIEW-PROMPT.md"
  fi
fi

# Verify the installed copy, not only the source.
if [ "$DRY_RUN" -ne 1 ]; then
  if command -v shasum >/dev/null 2>&1; then
    ( cd "$TARGET" && shasum -a 256 -c AGENTS.sha256 >/dev/null ) || die "installed checksum verification failed"
  elif command -v sha256sum >/dev/null 2>&1; then
    ( cd "$TARGET" && sha256sum -c AGENTS.sha256 >/dev/null ) || die "installed checksum verification failed"
  fi
fi

if [ "$DRY_RUN" -eq 1 ]; then
  cat <<EOF

Dry run complete; nothing was written.

Re-run without --dry-run to install.
EOF
  exit 0
fi

cat <<EOF

Installed.

Next steps:
  1. Fill in PROJECT.md (created from PROJECT.template.md if it was missing).
     Ask your agent to run the bootstrap procedure (Section 0.2).
  2. Make AGENTS.md read-only:  chmod 444 AGENTS.md
  3. Commit AGENTS.md, AGENTS.sha256, and PROJECT.md together.
  4. Optional: add a CI check that fails if AGENTS.md changes unexpectedly.

The standard is read-only for agents. Change it by hand, outside an agent task.
EOF
