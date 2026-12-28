#!/usr/bin/env bash
set -euo pipefail

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
AGENTS_SKILLS_DIR="${AGENTS_SKILLS_DIR:-$HOME/.agents/skills}"
CLAUDE_SKILLS_DIR="${CLAUDE_SKILLS_DIR:-$HOME/.claude/skills}"
SKILLS=(easyeda-cli lceda-sch-rules hw-review lceda-layout-skill)

mkdir -p "$AGENTS_SKILLS_DIR" "$CLAUDE_SKILLS_DIR"

for name in "${SKILLS[@]}"; do
  src="$REPO_ROOT/skills/$name"
  dst="$AGENTS_SKILLS_DIR/$name"
  link="$CLAUDE_SKILLS_DIR/$name"

  rm -rf "$dst"
  cp -R "$src" "$dst"
  find "$dst" -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true

  rm -rf "$link"
  ln -s "$dst" "$link"
  echo "[OK] Installed $name -> $dst (linked at $link)"
done

echo "All 4 LCEDA skills installed successfully."
