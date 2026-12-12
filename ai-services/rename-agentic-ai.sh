#!/usr/bin/env bash

set -euo pipefail

OLD_DIR="rewards-agent"
NEW_DIR="agentic-ai"

OLD_PACKAGE="rewards_agent"
NEW_PACKAGE="agentic_ai"

echo "========================================"
echo " Intelligent Rewards AI - Project Rename"
echo "========================================"

if [[ ! -d "$OLD_DIR" ]]; then
    echo "ERROR: $OLD_DIR directory not found."
    exit 1
fi

if [[ -e "$NEW_DIR" ]]; then
    echo "ERROR: $NEW_DIR already exists."
    exit 1
fi

PROJECT="$OLD_DIR"

if [[ ! -d "$PROJECT/src/$OLD_PACKAGE" ]]; then
    echo "ERROR: Python package directory not found."
    exit 1
fi

echo
echo "Current Git status:"
git -C "$PROJECT" status --short || true

echo
read -r -p "Proceed with rename? (yes/no): " CONFIRM

if [[ "$CONFIRM" != "yes" ]]; then
    echo "Rename cancelled."
    exit 0
fi

echo
echo "Step 1: Renaming Python package..."

mv "$PROJECT/src/$OLD_PACKAGE" "$PROJECT/src/$NEW_PACKAGE"

echo "Step 2: Renaming project directory..."

mv "$OLD_DIR" "$NEW_DIR"

cd "$NEW_DIR"

echo "Step 3: Updating project references..."

while IFS= read -r -d '' FILE; do
    perl -pi -e \
        's/rewards-agent/agentic-ai/g;
         s/rewards_agent/agentic_ai/g' "$FILE"
done < <(
    grep -IlZ -E 'rewards-agent|rewards_agent' \
        --exclude-dir=.git \
        --exclude-dir=.venv \
        --exclude=uv.lock \
        . || true
)

echo "Step 4: Regenerating dependency lock file..."

uv lock

echo
echo "========================================"
echo " Rename completed successfully!"
echo "========================================"

echo
echo "New project directory:"
pwd

echo
echo "Python package:"
find src/agentic_ai -maxdepth 2 -type f | sort

echo
echo "Git status:"
git status --short

echo
echo "Next: Run uv sync and verify application imports."
