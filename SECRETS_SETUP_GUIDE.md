# GitHub Secrets Setup Guide for SkinTwin AI Organization

## Overview

This guide provides step-by-step instructions for adding GitHub Personal Access Token (PAT) as secrets to enable GitHub Actions, Copilot sessions, and automated workflows across the skintwin-ai organization.

---

## Why Add GitHub Secrets?

GitHub secrets are encrypted environment variables that allow you to:

1. **Enable GitHub Actions workflows** - Automate CI/CD pipelines, testing, and deployments
2. **Support Copilot sessions** - Enable AI-assisted development with API access
3. **Automate repository operations** - Create issues, PRs, and manage repositories programmatically
4. **Secure API access** - Store tokens without exposing them in code

---

## Prerequisites

- **Admin access** to the skintwin-ai organization or individual repositories
- **GitHub Personal Access Token (PAT)** with appropriate permissions

---

## Option 1: Organization-Level Secret (Recommended)

Organization-level secrets are available to all repositories in the organization, making them ideal for shared credentials.

### Steps:

1. **Navigate to Organization Settings**
   - Go to https://github.com/skintwin-ai
   - Click on **Settings** (requires admin access)

2. **Access Secrets and Variables**
   - In the left sidebar, expand **Secrets and variables**
   - Click on **Actions**

3. **Create New Organization Secret**
   - Click the **New organization secret** button
   - Fill in the details:
     - **Name:** `GH_PAT`
     - **Secret:** Paste your GitHub Personal Access Token
     - **Repository access:** Select **All repositories** (or choose specific repositories)

4. **Save the Secret**
   - Click **Add secret**
   - The secret is now available to all workflows in the organization

### Additional Recommended Secrets:

| Secret Name | Description | Value Source |
|-------------|-------------|--------------|
| `GH_PAT` | GitHub Personal Access Token for API access | Your GitHub PAT |
| `GITHUB_TOKEN` | Alternative name for GitHub token | Your GitHub PAT |
| `OPENAI_API_KEY` | OpenAI API key for AI features | Your OpenAI API key |
| `CODECOV_TOKEN` | Code coverage reporting | Codecov.io token |

---

## Option 2: Repository-Level Secrets

If you prefer to add secrets to individual repositories, follow these steps for each repository.

### Steps:

1. **Navigate to Repository Settings**
   - Go to the repository (e.g., https://github.com/skintwin-ai/org-skin)
   - Click on **Settings**

2. **Access Secrets and Variables**
   - In the left sidebar, expand **Secrets and variables**
   - Click on **Actions**

3. **Create New Repository Secret**
   - Click the **New repository secret** button
   - Fill in the details:
     - **Name:** `GH_PAT`
     - **Secret:** Paste your GitHub Personal Access Token

4. **Save the Secret**
   - Click **Add secret**

### Priority Repositories:

Add secrets to these repositories first:

1. **org-skin** - Organization management SDK
2. **skintwin-asi** - AI cognitive architecture
3. **neuro-symbolic-core** - Hybrid AI foundation
4. **skintwin-customer-portal** - Customer portal application
5. **cognitive-architecture** - Cognitive architecture framework

---

## Creating a GitHub Personal Access Token (PAT)

If you don't have a GitHub PAT yet, follow these steps:

### Classic Token (Recommended for Organization Use):

1. **Navigate to Token Settings**
   - Go to https://github.com/settings/tokens
   - Click **Generate new token** → **Generate new token (classic)**

2. **Configure Token**
   - **Note:** "SkinTwin AI Organization Token"
   - **Expiration:** Choose appropriate expiration (90 days or custom)
   - **Select scopes:**
     - ✅ `repo` (Full control of private repositories)
     - ✅ `workflow` (Update GitHub Action workflows)
     - ✅ `admin:org` (Full control of orgs and teams)
     - ✅ `admin:repo_hook` (Full control of repository hooks)
     - ✅ `delete_repo` (Delete repositories)
     - ✅ `admin:public_key` (Full control of user public keys)

3. **Generate and Copy Token**
   - Click **Generate token**
   - **Important:** Copy the token immediately (you won't be able to see it again)
   - Store it securely (e.g., in a password manager)

### Fine-Grained Token (Alternative):

1. **Navigate to Token Settings**
   - Go to https://github.com/settings/tokens?type=beta
   - Click **Generate new token**

2. **Configure Token**
   - **Token name:** "SkinTwin AI Organization Token"
   - **Expiration:** Choose appropriate expiration
   - **Repository access:** Select **All repositories** or specific repositories
   - **Permissions:**
     - Repository permissions:
       - ✅ Actions: Read and write
       - ✅ Contents: Read and write
       - ✅ Metadata: Read-only
       - ✅ Pull requests: Read and write
       - ✅ Secrets: Read and write
       - ✅ Workflows: Read and write
     - Organization permissions:
       - ✅ Members: Read and write
       - ✅ Secrets: Read and write

3. **Generate and Copy Token**
   - Click **Generate token**
   - Copy and store securely

---

## Using Secrets in GitHub Actions

Once secrets are configured, you can use them in GitHub Actions workflows:

```yaml
name: Example Workflow

on:
  push:
    branches: [ main ]

jobs:
  build:
    runs-on: ubuntu-latest
    
    steps:
    - uses: actions/checkout@v3
    
    - name: Use GitHub PAT
      env:
        GITHUB_TOKEN: ${{ secrets.GH_PAT }}
      run: |
        gh api user
        
    - name: Run automated tasks
      env:
        GH_PAT: ${{ secrets.GH_PAT }}
      run: |
        # Your automation scripts here
        python scripts/update_org_graph.py
```

---

## Security Best Practices

### ✅ Do's:

1. **Use descriptive names** for secrets (e.g., `GH_PAT`, not `TOKEN1`)
2. **Set appropriate expiration** dates for tokens
3. **Use minimal permissions** required for the task
4. **Rotate tokens regularly** (every 90 days recommended)
5. **Use organization secrets** for shared credentials
6. **Monitor token usage** in GitHub audit logs

### ❌ Don'ts:

1. **Never commit secrets** to repositories (even in private repos)
2. **Never log secrets** in GitHub Actions output
3. **Never share secrets** via insecure channels
4. **Never use the same token** for multiple purposes
5. **Never store secrets** in code or configuration files

---

## Verification

After adding secrets, verify they're working:

### Test with GitHub CLI:

```bash
# This should work in GitHub Actions with the secret configured
gh api user --token ${{ secrets.GH_PAT }}
```

### Test with Python:

```python
import os
import requests

token = os.environ.get('GH_PAT')
headers = {'Authorization': f'Bearer {token}'}

response = requests.get('https://api.github.com/user', headers=headers)
print(f"Status: {response.status_code}")
print(f"User: {response.json()['login']}")
```

---

## Troubleshooting

### Issue: "Resource not accessible by integration"

**Cause:** Insufficient permissions or not an admin  
**Solution:** Ensure you have admin access to the organization/repository

### Issue: "Secret not found in workflow"

**Cause:** Secret name mismatch or not configured  
**Solution:** Verify secret name matches exactly (case-sensitive)

### Issue: "Token expired"

**Cause:** PAT has expired  
**Solution:** Generate a new token and update the secret

### Issue: "Insufficient permissions"

**Cause:** Token doesn't have required scopes  
**Solution:** Regenerate token with appropriate permissions

---

## Automation Script

For repositories where you have admin access, you can use this script:

```bash
#!/bin/bash
# add_secrets_to_repos.sh

ORG="skintwin-ai"
SECRET_NAME="GH_PAT"
SECRET_VALUE="your_github_pat_here"

REPOS=(
  "org-skin"
  "skintwin-asi"
  "neuro-symbolic-core"
  "skintwin-customer-portal"
  "cognitive-architecture"
)

for REPO in "${REPOS[@]}"; do
  echo "Adding secret to $ORG/$REPO..."
  gh secret set "$SECRET_NAME" \
    --repo "$ORG/$REPO" \
    --body "$SECRET_VALUE"
done
```

**Note:** Replace `your_github_pat_here` with your actual token before running.

---

## Next Steps

After configuring secrets:

1. ✅ **Enable GitHub Actions** on repositories
2. ✅ **Create workflow files** for CI/CD
3. ✅ **Set up automated testing** pipelines
4. ✅ **Configure Dependabot** for security updates
5. ✅ **Enable branch protection** rules
6. ✅ **Set up automated deployments**

---

## Support

If you encounter issues:

1. Check GitHub's [official documentation](https://docs.github.com/en/actions/security-guides/encrypted-secrets)
2. Review organization audit logs for permission issues
3. Verify token permissions and expiration
4. Contact organization administrators for access issues

---

**Last Updated:** January 18, 2026  
**Maintained By:** SkinTwin AI Organization
