#!/bin/bash
cd "$(dirname "$0")"

echo "=== Activity 2: Setting up project-setup branch ==="
git fetch origin 2>/dev/null || true
git branch -a | grep -q "project-setup" && echo "Branch exists" || git checkout -b project-setup
git checkout project-setup
git push -u origin project-setup 2>/dev/null || true
echo "✓ On project-setup branch"
