#!/bin/bash
echo "=== Setting up SciAnalyst for GitHub ==="
cd "$(dirname "$0")"
pip install -e ".[full,dev]" 2>&1 | tail -3
echo ""
echo "Running tests..."
python3 -m pytest scianalyst/tests/ -v --tb=short 2>&1 | tail -20
echo ""
echo "Generating example figures..."
cd examples
python3 05_all_plots.py 2>&1
cd ..
echo ""
echo "=== Setup complete ==="
echo "To push to GitHub:"
echo "  git init"
echo "  git add ."
echo "  git commit -m 'Initial commit: SciAnalyst v0.2.0'"
echo "  git remote add origin https://github.com/saveena97/scianalyst.git"
echo "  git push -u origin main"
