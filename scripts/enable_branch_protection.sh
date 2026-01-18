#!/bin/bash
# Enable branch protection rules for all repositories in the organization
# Requires admin access to repositories

set -e

ORG="skintwin-ai"
BRANCH="main"

echo "================================================"
echo "Enable Branch Protection for SkinTwin AI"
echo "================================================"
echo ""

# Get list of all repositories
echo "Fetching repositories..."
REPOS=$(GH_TOKEN="$GIT_PAT_FULL" gh repo list "$ORG" --limit 100 --json name -q '.[].name')

if [ -z "$REPOS" ]; then
  echo "❌ No repositories found or insufficient permissions"
  exit 1
fi

echo "✓ Found repositories"
echo ""

# Counter for success/failure
SUCCESS=0
FAILED=0
SKIPPED=0

# Process each repository
for REPO in $REPOS; do
  echo "Processing: $ORG/$REPO"
  
  # Check default branch name
  DEFAULT_BRANCH=$(GH_TOKEN="$GIT_PAT_FULL" gh api "/repos/$ORG/$REPO" -q '.default_branch')
  
  if [ "$DEFAULT_BRANCH" != "main" ] && [ "$DEFAULT_BRANCH" != "master" ]; then
    echo "  ⚠️  Skipping: unusual default branch '$DEFAULT_BRANCH'"
    ((SKIPPED++))
    echo ""
    continue
  fi
  
  # Try to enable branch protection
  RESULT=$(GH_TOKEN="$GIT_PAT_FULL" gh api -X PUT \
    "/repos/$ORG/$REPO/branches/$DEFAULT_BRANCH/protection" \
    -f required_status_checks='{"strict":true,"contexts":[]}' \
    -f enforce_admins=true \
    -f required_pull_request_reviews='{"required_approving_review_count":1,"dismiss_stale_reviews":true,"require_code_owner_reviews":false}' \
    -f restrictions=null \
    -f allow_force_pushes=false \
    -f allow_deletions=false \
    2>&1)
  
  if [ $? -eq 0 ]; then
    echo "  ✓ Branch protection enabled on '$DEFAULT_BRANCH'"
    ((SUCCESS++))
  else
    echo "  ❌ Failed to enable branch protection"
    if echo "$RESULT" | grep -q "403"; then
      echo "  Error: Insufficient permissions (requires admin access)"
    elif echo "$RESULT" | grep -q "404"; then
      echo "  Error: Branch not found or repository not accessible"
    else
      echo "  Error: $RESULT"
    fi
    ((FAILED++))
  fi
  
  echo ""
done

echo "================================================"
echo "Summary"
echo "================================================"
echo "✓ Success: $SUCCESS"
echo "❌ Failed: $FAILED"
echo "⚠️  Skipped: $SKIPPED"
echo ""

if [ $FAILED -gt 0 ]; then
  echo "Some repositories failed. Common reasons:"
  echo "1. Insufficient permissions (requires admin access)"
  echo "2. Repository is empty (no commits on default branch)"
  echo "3. Branch protection already enabled"
  echo ""
  echo "To enable manually:"
  echo "1. Go to repository Settings > Branches"
  echo "2. Add branch protection rule for default branch"
  echo "3. Enable: Require pull request reviews, Require status checks"
  echo "4. Disable: Allow force pushes, Allow deletions"
fi

exit 0
