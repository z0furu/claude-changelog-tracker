#!/usr/bin/env bash
set -euo pipefail

# Ensure launchd has access to Homebrew, local AI CLIs, and system git
export PATH="$HOME/.local/bin:/opt/homebrew/bin:/usr/local/bin:/usr/bin:/bin"

REPO_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$REPO_DIR"

mkdir -p "$REPO_DIR/logs"

echo "========================================"
echo "[$(date '+%Y-%m-%d %H:%M:%S %z')] Starting local Claude Changelog sync"

# Sync latest remote commits before running
git pull --rebase --autostash origin main

# Run changelog sync using local Claude Pro/Max subscription CLI ($0 API cost)
"$REPO_DIR/.venv/bin/python" "$REPO_DIR/scripts/sync_changelog.py" --backend claude-cli "$@"

# Commit and push data.json, state, guides, and diagrams if modified (triggers GitHub Pages auto-deploy)
if [[ -n "$(git status --porcelain data.json state/known_docs_urls.json guides assets/diagrams)" ]]; then
  git add data.json
  for path in state/known_docs_urls.json guides assets/diagrams; do
    if [[ -e "$path" ]]; then
      git add "$path"
    fi
  done
  git commit -m "chore(data): sync Claude changelog ($(TZ=Asia/Taipei date +%Y-%m-%d))"
  git push origin main
  echo "[$(date '+%Y-%m-%d %H:%M:%S %z')] Pushed updated data/state/guides to origin/main."
else
  echo "[$(date '+%Y-%m-%d %H:%M:%S %z')] No data.json or state changes to push."
fi

echo "[$(date '+%Y-%m-%d %H:%M:%S %z')] Finished."
