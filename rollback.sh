#!/bin/bash
# rollback.sh — Pine Tree G.C. Version Manager
# BMH Solutions LLC
#
# Usage:
#   ./rollback.sh list          — show all versions
#   ./rollback.sh show v2.0     — show what changed in a version
#   ./rollback.sh deploy v2.0   — roll back to a version (deploys to GitHub Pages)
#   ./rollback.sh current       — show current version
#   ./rollback.sh tag v2.2 "Description of changes"  — tag current state as new version

REPO_DIR="$(cd "$(dirname "$0")" && pwd)"
cd "$REPO_DIR" || exit 1

case "${1:-}" in
  list)
    echo "=== Pine Tree G.C. — All Versions ==="
    echo ""
    git tag -l 'v*' --sort=-version:refname | while read tag; do
      date=$(git log -1 --format='%ai' "$tag" 2>/dev/null | cut -d' ' -f1)
      msg=$(git tag -n1 "$tag" | sed "s/^$tag\s*//")
      current=""
      if git describe --tags --exact-match HEAD 2>/dev/null | grep -q "^${tag}$"; then
        current=" ← CURRENT"
      fi
      echo "  $tag  ($date)  $msg$current"
    done
    echo ""
    echo "Run: ./rollback.sh deploy <version> to roll back"
    ;;

  show)
    if [ -z "${2:-}" ]; then echo "Usage: ./rollback.sh show <version>"; exit 1; fi
    echo "=== Version $2 ==="
    git log -1 --format='Date: %ai%nCommit: %H%n%n%s%n%b' "$2" 2>/dev/null || echo "Version $2 not found"
    echo ""
    echo "--- Files changed ---"
    git diff --stat "$2^..$2" 2>/dev/null
    ;;

  deploy)
    if [ -z "${2:-}" ]; then echo "Usage: ./rollback.sh deploy <version>"; exit 1; fi
    echo "=== Rolling back to $2 ==="
    echo ""
    # Verify tag exists
    if ! git rev-parse "$2" >/dev/null 2>&1; then
      echo "ERROR: Version $2 not found. Run ./rollback.sh list to see versions."
      exit 1
    fi
    # Show what we're rolling back from
    echo "Current HEAD: $(git log -1 --oneline)"
    echo "Rolling to:   $(git log -1 --oneline $2)"
    echo ""
    read -p "Deploy $2 to GitHub Pages? (y/n) " confirm
    if [ "$confirm" != "y" ]; then echo "Cancelled."; exit 0; fi
    # Create rollback commit (preserves history — no destructive resets)
    git checkout "$2" -- . 2>/dev/null
    git add -A
    git commit -m "Rollback to $2 — $(git tag -n1 $2 | sed "s/^$2\s*//")" || { echo "No changes (already at $2)"; exit 0; }
    git push
    echo ""
    echo "Deployed $2 to GitHub Pages."
    echo "To undo: ./rollback.sh deploy <previous-version>"
    ;;

  current)
    tag=$(git describe --tags --exact-match HEAD 2>/dev/null || echo "untagged")
    echo "Current: $tag ($(git log -1 --oneline))"
    ;;

  tag)
    if [ -z "${2:-}" ] || [ -z "${3:-}" ]; then
      echo "Usage: ./rollback.sh tag <version> \"Description\""
      exit 1
    fi
    git tag -a "$2" -m "$3"
    git push --tags
    echo "Tagged current state as $2: $3"
    ;;

  *)
    echo "Pine Tree G.C. — Version Manager"
    echo ""
    echo "  ./rollback.sh list              Show all versions"
    echo "  ./rollback.sh current           Show current version"
    echo "  ./rollback.sh show <version>    Show version details"
    echo "  ./rollback.sh deploy <version>  Roll back and deploy"
    echo "  ./rollback.sh tag <ver> \"msg\"   Tag current as new version"
    ;;
esac
