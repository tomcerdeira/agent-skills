#!/usr/bin/env bash
# List or delete leftover files/dirs that git once tracked and the remote later
# removed, including ignored junk (node_modules, .DS_Store) sitting in those
# paths. git pull does not remove that junk, so the folder survives.
#
# Default is dry-run. Pass --apply to delete GHOST lines, plus junk/leftover
# tracked-then-deleted files inside MIXED dirs. Never deletes PROTECT or
# never-in-git local files.
set -euo pipefail

usage() {
  echo "usage: ghost-sweep.sh <repo> [--apply]" >&2
  exit 2
}

APPLY=0
REPO=""
for arg in "$@"; do
  case "$arg" in
    --apply) APPLY=1 ;;
    -h|--help) usage ;;
    *)
      if [ -n "$REPO" ]; then usage; fi
      REPO="$arg"
      ;;
  esac
done

[ -n "${REPO}" ] || usage

if [ ! -d "$REPO" ]; then
  echo "not a directory: $REPO" >&2
  exit 1
fi

REPO="$(cd "$REPO" && pwd)"

if ! git -C "$REPO" rev-parse --is-inside-work-tree >/dev/null 2>&1; then
  echo "not a git repo: $REPO" >&2
  exit 1
fi

TOP="$(git -C "$REPO" rev-parse --show-toplevel)"
cd "$TOP"

BRANCH="$(git rev-parse --abbrev-ref HEAD)"
SHA="$(git rev-parse --short HEAD)"
MODE="dry-run"
if [ "$APPLY" -eq 1 ]; then
  MODE="apply"
fi

echo "# ghost-sweep ${MODE} repo=${TOP} branch=${BRANCH} sha=${SHA}"

is_protected() {
  local rel="$1"
  local base
  base="$(basename "$rel")"
  case "$base" in
    .env|.env.*|*.pem|*.key|id_rsa|id_ed25519|credentials.json|secrets.json|.git)
      return 0
      ;;
  esac
  case "$rel" in
    node_modules|.next|.turbo|dist|build|coverage|.vercel|.venv|venv|vendor|.idea|.vscode|__pycache__)
      return 0
      ;;
  esac
  return 1
}

is_junk_name() {
  local base
  base="$(basename "$1")"
  case "$base" in
    node_modules|.DS_Store|.next|.turbo|dist|build|coverage|__pycache__|.vercel|*.pyc)
      return 0
      ;;
  esac
  return 1
}

is_safe_rel() {
  local rel="$1"
  case "$rel" in
    ""|.|/) return 1 ;;
    /*|..|../*|*/..|*/../*) return 1 ;;
  esac
  return 0
}

has_tracked_under() {
  local dir="$1"
  if [ -z "$dir" ]; then
    return 0
  fi
  local hit
  hit="$(git ls-files -- "$dir" | head -n 1 || true)"
  [ -n "$hit" ]
}

was_deleted() {
  grep -Fxq "$1" "$DELETED"
}

parents_of() {
  local path="$1"
  while [[ "$path" == */* ]]; do
    path="${path%/*}"
    if [ -n "$path" ]; then
      printf '%s\n' "$path"
    fi
  done
}

dir_local_files() {
  local dir="$1"
  local path
  while IFS= read -r path; do
    [ -n "$path" ] || continue
    if was_deleted "$path"; then
      continue
    fi
    if is_junk_name "$path"; then
      continue
    fi
    printf '%s\n' "$path"
  done < <(git ls-files --others --exclude-standard -- "$dir")
}

remove_path() {
  local rel="$1"
  if ! is_safe_rel "$rel"; then
    echo "refusing unsafe path: $rel" >&2
    return 1
  fi
  if [ -d "$TOP/$rel" ] && [ ! -L "$TOP/$rel" ]; then
    rm -rf "$TOP/$rel"
  else
    rm -f "$TOP/$rel"
  fi
}

remove_junk_under() {
  local dir="$1"
  local path
  while IFS= read -r path; do
    [ -n "$path" ] || continue
    if is_protected "$path"; then
      continue
    fi
    remove_path "$path"
  done < <(git ls-files --others -i --exclude-standard -- "$dir")

  local junk
  while IFS= read -r junk; do
    [ -n "$junk" ] || continue
    rel="${junk#"$TOP"/}"
    if is_protected "$rel"; then
      continue
    fi
    remove_path "$rel"
  done < <(find "$TOP/$dir" \( \
    -name node_modules -o \
    -name .DS_Store -o \
    -name .next -o \
    -name .turbo -o \
    -name __pycache__ \
  \) -print 2>/dev/null || true)
}

DELETED="$(mktemp)"
CANDIDATES="$(mktemp)"
GHOSTS="$(mktemp)"
MIXED="$(mktemp)"
trap 'rm -f "$DELETED" "$CANDIDATES" "$GHOSTS" "$MIXED"' EXIT

git log --name-status --diff-filter=DR --pretty=format: --all \
  | awk -F'\t' '$1 ~ /^D/ {print $2} $1 ~ /^R/ {print $2}' \
  | sed '/^$/d' \
  | sort -u > "$DELETED"

while IFS= read -r path; do
  [ -n "$path" ] || continue
  printf '%s\n' "$path"
  parents_of "$path"
done < "$DELETED" | sort -u > "$CANDIDATES"

while IFS= read -r rel; do
  [ -n "$rel" ] || continue
  if ! is_safe_rel "$rel"; then
    continue
  fi
  if [ ! -e "$TOP/$rel" ] && [ ! -L "$TOP/$rel" ]; then
    continue
  fi
  if is_protected "$rel"; then
    printf 'PROTECT\t%s\n' "$rel"
    continue
  fi
  if has_tracked_under "$rel"; then
    continue
  fi
  if [ -d "$TOP/$rel" ] && [ ! -L "$TOP/$rel" ]; then
    if [ -n "$(dir_local_files "$rel")" ]; then
      printf '%s\n' "$rel" >> "$MIXED"
      continue
    fi
  fi
  printf '%s\n' "$rel" >> "$GHOSTS"
done < "$CANDIDATES"

if [ -s "$GHOSTS" ]; then
  prev=""
  sort -u "$GHOSTS" | while IFS= read -r rel; do
    if [ -n "$prev" ] && [[ "$rel" == "$prev"/* ]]; then
      continue
    fi
    printf 'GHOST\t%s\n' "$rel"
    if [ "$APPLY" -eq 1 ]; then
      remove_path "$rel"
    fi
    prev="$rel"
  done
fi

if [ -s "$MIXED" ]; then
  while IFS= read -r rel; do
    [ -n "$rel" ] || continue
    printf 'MIXED\t%s\n' "$rel"
    if [ "$APPLY" -eq 1 ]; then
      while IFS= read -r deleted; do
        [ -n "$deleted" ] || continue
        if [ "$deleted" = "$rel" ] || [[ "$deleted" == "$rel"/* ]]; then
          if [ -e "$TOP/$deleted" ] || [ -L "$TOP/$deleted" ]; then
            if ! is_protected "$deleted"; then
              remove_path "$deleted"
            fi
          fi
        fi
      done < "$DELETED"
      remove_junk_under "$rel"
    fi
  done < "$MIXED"
fi

git status --porcelain --untracked-files=normal | awk -v ghosts="$GHOSTS" '
  function under_ghost(p,    line) {
    if (ghosts == "") return 0
    while ((getline line < ghosts) > 0) {
      if (p == line || index(p, line "/") == 1) {
        close(ghosts)
        return 1
      }
    }
    close(ghosts)
    return 0
  }
  $1 == "??" {
    path = substr($0, 4)
    sub(/\/$/, "", path)
    if (!under_ghost(path)) print "LOCAL\t" path
  }
'
