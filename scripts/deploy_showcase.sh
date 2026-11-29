#!/usr/bin/env bash
# ==============================================================================
# scripts/deploy_showcase.sh
# 
# Automated zero-cost deployment script for AI Holding Company V8 Showcase.
# Safely commits and syncs the contents of 'site/' to the 'gh-pages' branch
# using git subtree or isolated temporary branch without dirtying working directory.
#
# Usage:
#   ./scripts/deploy_showcase.sh           # Commit to local gh-pages branch only
#   ./scripts/deploy_showcase.sh --push    # Commit and push to origin/gh-pages
# ==============================================================================

set -euo pipefail

PUSH_REMOTE=false
if [[ "${1:-}" == "--push" ]]; then
  PUSH_REMOTE=true
fi

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
SITE_DIR="$REPO_ROOT/site"
cd "$REPO_ROOT"

echo "======================================================================"
echo "🚀 AI Holding Company V8 — Showcase Deployment Engine"
echo "======================================================================"

if [[ ! -d "$SITE_DIR" ]]; then
  echo "❌ Error: site/ directory not found at $SITE_DIR"
  exit 1
fi

if [[ ! -f "$SITE_DIR/index.html" ]]; then
  echo "❌ Error: site/index.html not found!"
  exit 1
fi

# Ensure .nojekyll exists in site/ so GitHub Pages serves raw files properly
touch "$SITE_DIR/.nojekyll"

CURRENT_BRANCH="$(git rev-parse --abbrev-ref HEAD)"
echo "📦 Current branch: $CURRENT_BRANCH"

# Check if gh-pages branch exists locally or remotely
HAS_LOCAL_GHPAGES=false
HAS_REMOTE_GHPAGES=false

if git show-ref --quiet refs/heads/gh-pages; then
  HAS_LOCAL_GHPAGES=true
fi

if git ls-remote --quiet --exit-code origin gh-pages >/dev/null 2>&1; then
  HAS_REMOTE_GHPAGES=true
fi

echo "📦 Preparing deployment to 'gh-pages' branch..."

# Use git subtree split to synthesize a commit with site/ as root
echo "   - Splitting 'site/' prefix into commit tree..."
SUBTREE_COMMIT="$(git subtree split --prefix=site HEAD)"

if [[ "$HAS_LOCAL_GHPAGES" == "true" ]]; then
  echo "   - Updating local 'gh-pages' branch to tree: $SUBTREE_COMMIT"
  git branch -f gh-pages "$SUBTREE_COMMIT"
elif [[ "$HAS_REMOTE_GHPAGES" == "true" ]]; then
  echo "   - Initializing 'gh-pages' tracking origin/gh-pages..."
  git branch -f gh-pages "$SUBTREE_COMMIT"
else
  echo "   - Creating 'gh-pages' branch at commit: $SUBTREE_COMMIT"
  git branch gh-pages "$SUBTREE_COMMIT"
fi

echo "✅ 'gh-pages' branch is ready locally."

# Push if requested
if [[ "$PUSH_REMOTE" == "true" ]]; then
  echo "🌐 Pushing 'gh-pages' branch to origin..."
  # Read GITHUB_TOKEN or GH_TOKEN from .env if present
  GITHUB_TOKEN=""
  if [ -f ".env" ]; then
    ENV_TOKEN=$(grep -E '^(GITHUB_TOKEN|GH_TOKEN)=' .env | head -n 1 | cut -d'=' -f2- | tr -d '\r"' | tr -d "'")
    if [ -n "$ENV_TOKEN" ]; then
      GITHUB_TOKEN="$ENV_TOKEN"
    fi
  fi

  CLEAN_REMOTE="$(git config --get remote.origin.url || true)"
  if [[ -n "$GITHUB_TOKEN" && "$CLEAN_REMOTE" =~ github\.com[:/]([^/]+)/([^/.]+)(\.git)?$ ]]; then
    GH_USER="${BASH_REMATCH[1]}"
    GH_REPO="${BASH_REMATCH[2]}"
    AUTH_REMOTE="https://${GH_USER}:${GITHUB_TOKEN}@github.com/${GH_USER}/${GH_REPO}.git"
    git remote set-url origin "$AUTH_REMOTE" 2>/dev/null || true
    cleanup() {
      git remote set-url origin "$CLEAN_REMOTE" 2>/dev/null || true
    }
    trap cleanup EXIT
    git push origin gh-pages:gh-pages
    cleanup
    trap - EXIT
  else
    git push origin gh-pages:gh-pages
  fi
  echo "🎉 Pushed to origin/gh-pages successfully!"
else
  echo "💡 Note: Remote push was skipped. Run with '--push' to publish to origin:"
  echo "   ./scripts/deploy_showcase.sh --push"
fi

# Print Zero-Cost Deployment Guides
GITHUB_USER=""
GITHUB_REPO=""
ORIGIN_URL="$(git config --get remote.origin.url || true)"
if [[ "$ORIGIN_URL" =~ github\.com[:/]([^/]+)/([^/.]+)(\.git)?$ ]]; then
  GITHUB_USER="${BASH_REMATCH[1]}"
  GITHUB_REPO="${BASH_REMATCH[2]}"
fi

echo ""
echo "======================================================================"
echo "🌐 Zero-Cost Global Hosting Instructions"
echo "======================================================================"
echo ""
echo "1️⃣  GitHub Pages (Free & Built-in)"
if [[ -n "$GITHUB_USER" && -n "$GITHUB_REPO" ]]; then
  echo "   - URL: https://${GITHUB_USER}.github.io/${GITHUB_REPO}/"
  echo "   - Activation: GitHub -> Repo Settings -> Pages"
  echo "       * Source: 'Deploy from a branch'"
  echo "       * Branch: 'gh-pages' / '/ (root)'"
else
  echo "   - URL: https://<github-user>.github.io/<repo>/"
  echo "   - Activation: Settings -> Pages -> Branch: 'gh-pages' -> / (root)"
fi
echo ""
echo "2️⃣  Cloudflare Pages (100% Free, Unlimited Bandwidth, Fast Global CDN, Custom Domains)"
echo "   - Connect your GitHub repository in Cloudflare Pages dashboard"
echo "   - Build settings:"
echo "       * Framework preset: None"
echo "       * Build output directory: 'site/' (if production branch is 'main') OR '/' (if branch is 'gh-pages')"
echo "       * Production branch: 'gh-pages' or 'main'"
echo "   - Free custom domain: store.yourdomain.com with automatic SSL"
echo ""
echo "3️⃣  Vercel (Free Tier, Global Edge Network)"
echo "   - Import GitHub Repository in Vercel Dashboard"
echo "   - Project Settings:"
echo "       * Root Directory: 'site/'"
echo "       * Framework Preset: Other"
echo "======================================================================"
