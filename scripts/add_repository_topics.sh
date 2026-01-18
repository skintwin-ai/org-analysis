#!/bin/bash
# Add relevant topics to repositories for better discoverability

set -e

ORG="skintwin-ai"

echo "================================================"
echo "Add Repository Topics for SkinTwin AI"
echo "================================================"
echo ""

# Define topics for each repository
declare -A REPO_TOPICS=(
  # Core Infrastructure
  ["org-skin"]="github-api graphql ai-ml python sdk organization-management automation skintwin"
  ["org-analysis"]="github-api graphql organization-analysis automation data-visualization python github-actions devops analytics skintwin"
  
  # AI/ML Core
  ["skintwin-asi"]="ai cognitive-architecture beauty-tech python machine-learning skintwin"
  ["neuro-symbolic-core"]="neuro-symbolic hybrid-ai knowledge-graph python transformer cognitive-architecture skintwin"
  ["multiskin"]="multiscale-model opencog cognitive-architecture python biology skintwin"
  ["cognitive-architecture"]="cognitive-architecture ai visualization python financial-modeling skintwin"
  ["skin-multiscale-model"]="multiscale-model tensor-field biology mermaid documentation skintwin"
  
  # Customer Portals & Platforms
  ["skintwin-customer-portal"]="customer-portal beauty-tech typescript react multi-tenant shopify stripe skintwin"
  ["skinport"]="customer-portal beauty-tech typescript react multi-tenant shopify stripe template skintwin"
  ["skin-zone"]="marketplace beauty-tech multi-tenant appdirect hgnn database skintwin"
  
  # Business Directories
  ["bus-listing"]="business-directory typescript react google-maps tailwindcss beauty-tech skintwin"
  ["business-directory-template"]="business-directory typescript react google-maps tailwindcss template skintwin"
  
  # Integrations & Services
  ["skintwin-integrations"]="integrations python wix opencart shopify b2b beauty-tech skintwin"
  ["pcsdbx"]="database suppliers typescript beauty-tech personal-care skintwin"
  ["skinsource-pro"]="procurement ingredients python supply-chain beauty-tech skintwin"
  
  # Training & Education
  ["regima-training-lms"]="lms training scorm xapi lti shopify education beauty-tech skintwin"
  
  # Design & Documentation
  ["skintwin-ecosystem-design"]="ecosystem-design architecture mermaid documentation skintwin"
  
  # Templates
  ["ojskin"]="template php open-journal-systems skintwin"
  
  # Main Platform
  ["skintwin"]="cognitive-architecture beauty-tech ai platform integration skintwin"
)

# Counter for success/failure
SUCCESS=0
FAILED=0
SKIPPED=0

# Process each repository
for REPO in "${!REPO_TOPICS[@]}"; do
  echo "Processing: $ORG/$REPO"
  
  TOPICS="${REPO_TOPICS[$REPO]}"
  
  # Convert space-separated topics to JSON array
  TOPICS_JSON=$(echo "$TOPICS" | jq -R 'split(" ")')
  
  # Try to add topics
  RESULT=$(GH_TOKEN="$GIT_PAT_FULL" gh api -X PUT "/repos/$ORG/$REPO/topics" \
    --input - <<EOF 2>&1
{
  "names": $TOPICS_JSON
}
EOF
)
  
  if [ $? -eq 0 ]; then
    echo "  ✓ Topics added: $TOPICS"
    ((SUCCESS++))
  else
    echo "  ❌ Failed to add topics"
    if echo "$RESULT" | grep -q "404"; then
      echo "  Error: Repository not found"
      ((SKIPPED++))
    else
      echo "  Error: $RESULT"
      ((FAILED++))
    fi
  fi
  
  echo ""
done

echo "================================================"
echo "Summary"
echo "================================================"
echo "✓ Success: $SUCCESS"
echo "❌ Failed: $FAILED"
echo "⚠️  Skipped: $SKIPPED (repository not found)"
echo ""

if [ $SUCCESS -gt 0 ]; then
  echo "Topics successfully added to $SUCCESS repositories!"
  echo "These topics improve discoverability and organization."
fi

exit 0
