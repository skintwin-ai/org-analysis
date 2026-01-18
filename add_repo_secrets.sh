#!/bin/bash
# Script to add GitHub PAT as repository secret
# Note: This requires admin access to repositories

ORG="skintwin-ai"
SECRET_NAME="GH_PAT"
SECRET_VALUE="$GIT_PAT_FULL"

# List of key repositories to add secrets to
REPOS=(
  "org-skin"
  "skintwin-asi"
  "neuro-symbolic-core"
  "skintwin-customer-portal"
  "cognitive-architecture"
)

echo "================================================"
echo "GitHub Repository Secrets Configuration"
echo "================================================"
echo ""
echo "Organization: $ORG"
echo "Secret Name: $SECRET_NAME"
echo ""

# Check if we have the secret value
if [ -z "$SECRET_VALUE" ]; then
  echo "❌ Error: GIT_PAT_FULL environment variable not set"
  exit 1
fi

echo "✓ Secret value found"
echo ""

# Try to add secret to each repository
for REPO in "${REPOS[@]}"; do
  echo "Processing: $ORG/$REPO"
  
  # Try to add the secret
  RESULT=$(gh secret set "$SECRET_NAME" --repo "$ORG/$REPO" --body "$SECRET_VALUE" 2>&1)
  
  if [ $? -eq 0 ]; then
    echo "  ✓ Secret added successfully"
  else
    echo "  ❌ Failed to add secret"
    echo "  Error: $RESULT"
    
    # Check if it's a permissions issue
    if echo "$RESULT" | grep -q "403"; then
      echo "  Note: Requires admin access to repository"
    fi
  fi
  echo ""
done

echo "================================================"
echo "Summary"
echo "================================================"
echo ""
echo "The script attempted to add the GH_PAT secret to key repositories."
echo ""
echo "If you received 403 errors, you need to:"
echo "1. Ensure you have admin access to the repositories"
echo "2. Or manually add the secret via GitHub web interface:"
echo "   - Go to repository Settings > Secrets and variables > Actions"
echo "   - Click 'New repository secret'"
echo "   - Name: GH_PAT"
echo "   - Value: [Your GitHub PAT]"
echo ""
echo "For organization-level secrets:"
echo "   - Go to Organization Settings > Secrets and variables > Actions"
echo "   - Click 'New organization secret'"
echo "   - Name: GH_PAT"
echo "   - Value: [Your GitHub PAT]"
echo "   - Repository access: All repositories"
echo ""
