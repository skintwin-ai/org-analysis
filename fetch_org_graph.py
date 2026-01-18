#!/usr/bin/env python3
"""
Fetch comprehensive organization graph data using GitHub GraphQL API
"""
import json
import os
import sys
from datetime import datetime

try:
    import requests
except ImportError:
    print("Installing requests...")
    os.system("sudo pip3 install requests")
    import requests


class GitHubGraphQLClient:
    def __init__(self, token):
        self.token = token
        self.endpoint = "https://api.github.com/graphql"
        self.headers = {
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json"
        }
    
    def execute(self, query, variables=None):
        """Execute a GraphQL query"""
        payload = {"query": query}
        if variables:
            payload["variables"] = variables
        
        response = requests.post(
            self.endpoint,
            headers=self.headers,
            json=payload
        )
        
        if response.status_code != 200:
            raise Exception(f"Query failed: {response.status_code} - {response.text}")
        
        result = response.json()
        if "errors" in result:
            raise Exception(f"GraphQL errors: {result['errors']}")
        
        return result["data"]


def fetch_organization_graph(org_name, token):
    """Fetch comprehensive organization graph"""
    client = GitHubGraphQLClient(token)
    
    # Main organization query with comprehensive data
    query = """
    query($org: String!, $repoCount: Int!, $memberCount: Int!) {
      organization(login: $org) {
        id
        login
        name
        description
        websiteUrl
        email
        location
        createdAt
        updatedAt
        url
        avatarUrl
        isVerified
        
        repositories(first: $repoCount, orderBy: {field: UPDATED_AT, direction: DESC}) {
          totalCount
          nodes {
            id
            name
            nameWithOwner
            description
            url
            homepageUrl
            createdAt
            updatedAt
            pushedAt
            isPrivate
            isFork
            isArchived
            isTemplate
            isLocked
            isDisabled
            isEmpty
            
            defaultBranchRef {
              name
              target {
                ... on Commit {
                  oid
                  committedDate
                  message
                  author {
                    name
                    email
                    date
                  }
                }
              }
            }
            
            primaryLanguage {
              name
              color
            }
            
            languages(first: 10) {
              edges {
                size
                node {
                  name
                  color
                }
              }
            }
            
            repositoryTopics(first: 10) {
              nodes {
                topic {
                  name
                }
              }
            }
            
            licenseInfo {
              name
              spdxId
            }
            
            stargazerCount
            forkCount
            watchers {
              totalCount
            }
            
            issues(states: OPEN) {
              totalCount
            }
            
            pullRequests(states: OPEN) {
              totalCount
            }
            
            diskUsage
            
            vulnerabilityAlerts(first: 5) {
              totalCount
            }
            
            hasIssuesEnabled
            hasProjectsEnabled
            hasWikiEnabled
            hasDiscussionsEnabled
            
            collaborators {
              totalCount
            }
            
            deployments(first: 1, orderBy: {field: CREATED_AT, direction: DESC}) {
              totalCount
              nodes {
                environment
                createdAt
                state
              }
            }
            
            releases(first: 1, orderBy: {field: CREATED_AT, direction: DESC}) {
              totalCount
              nodes {
                name
                tagName
                createdAt
                isLatest
              }
            }
            
            packages(first: 5) {
              totalCount
            }
            
            branchProtectionRules(first: 5) {
              totalCount
              nodes {
                pattern
                requiresApprovingReviews
                requiredApprovingReviewCount
                requiresStatusChecks
                requiresStrictStatusChecks
                requiresCodeOwnerReviews
              }
            }
          }
          pageInfo {
            hasNextPage
            endCursor
          }
        }
        
        membersWithRole(first: $memberCount) {
          totalCount
          edges {
            role
            node {
              id
              login
              name
              email
              bio
              company
              location
              websiteUrl
              createdAt
              updatedAt
              avatarUrl
              
              contributionsCollection {
                totalCommitContributions
                totalIssueContributions
                totalPullRequestContributions
                totalPullRequestReviewContributions
              }
            }
          }
        }
        
        teams(first: 50) {
          totalCount
          nodes {
            id
            name
            description
            slug
            privacy
            createdAt
            updatedAt
            
            members {
              totalCount
            }
            
            repositories {
              totalCount
            }
          }
        }
        

        packages(first: 10) {
          totalCount
          nodes {
            id
            name
            packageType
            latestVersion {
              version
            }
          }
        }
        

      }
      
      rateLimit {
        limit
        cost
        remaining
        resetAt
      }
    }
    """
    
    variables = {
        "org": org_name,
        "repoCount": 100,
        "memberCount": 100
    }
    
    print(f"Fetching organization graph for {org_name}...")
    data = client.execute(query, variables)
    
    # Add metadata
    result = {
        "metadata": {
            "fetched_at": datetime.utcnow().isoformat(),
            "organization": org_name,
            "api_version": "v4",
            "query_type": "comprehensive_org_graph"
        },
        "data": data
    }
    
    return result


def analyze_graph_structure(graph_data):
    """Analyze the graph structure and generate insights"""
    org = graph_data["data"]["organization"]
    
    analysis = {
        "organization_summary": {
            "name": org["name"],
            "login": org["login"],
            "created_at": org["createdAt"],
            "total_repositories": org["repositories"]["totalCount"],
            "total_members": org["membersWithRole"]["totalCount"],
            "total_teams": org["teams"]["totalCount"],
            "total_packages": org["packages"]["totalCount"]
        },
        "repository_analysis": {
            "total": org["repositories"]["totalCount"],
            "public": sum(1 for r in org["repositories"]["nodes"] if not r["isPrivate"]),
            "private": sum(1 for r in org["repositories"]["nodes"] if r["isPrivate"]),
            "archived": sum(1 for r in org["repositories"]["nodes"] if r["isArchived"]),
            "forks": sum(1 for r in org["repositories"]["nodes"] if r["isFork"]),
            "templates": sum(1 for r in org["repositories"]["nodes"] if r["isTemplate"]),
            "empty": sum(1 for r in org["repositories"]["nodes"] if r["isEmpty"]),
            "with_issues": sum(1 for r in org["repositories"]["nodes"] if r["hasIssuesEnabled"]),
            "with_wiki": sum(1 for r in org["repositories"]["nodes"] if r["hasWikiEnabled"]),
            "with_discussions": sum(1 for r in org["repositories"]["nodes"] if r["hasDiscussionsEnabled"])
        },
        "language_distribution": {},
        "topic_distribution": {},
        "license_distribution": {},
        "activity_metrics": {
            "total_stars": sum(r["stargazerCount"] for r in org["repositories"]["nodes"]),
            "total_forks": sum(r["forkCount"] for r in org["repositories"]["nodes"]),
            "total_watchers": sum(r["watchers"]["totalCount"] for r in org["repositories"]["nodes"]),
            "total_open_issues": sum(r["issues"]["totalCount"] for r in org["repositories"]["nodes"]),
            "total_open_prs": sum(r["pullRequests"]["totalCount"] for r in org["repositories"]["nodes"])
        },
        "security_metrics": {
            "repos_with_vulnerability_alerts": sum(1 for r in org["repositories"]["nodes"] 
                                                   if r["vulnerabilityAlerts"]["totalCount"] > 0),
            "total_vulnerability_alerts": sum(r["vulnerabilityAlerts"]["totalCount"] 
                                             for r in org["repositories"]["nodes"]),
            "repos_with_branch_protection": sum(1 for r in org["repositories"]["nodes"] 
                                               if r["branchProtectionRules"]["totalCount"] > 0)
        },
        "repositories": []
    }
    
    # Analyze languages
    for repo in org["repositories"]["nodes"]:
        if repo["primaryLanguage"]:
            lang = repo["primaryLanguage"]["name"]
            analysis["language_distribution"][lang] = analysis["language_distribution"].get(lang, 0) + 1
        
        # Topics
        for topic_node in repo["repositoryTopics"]["nodes"]:
            topic = topic_node["topic"]["name"]
            analysis["topic_distribution"][topic] = analysis["topic_distribution"].get(topic, 0) + 1
        
        # License
        if repo["licenseInfo"]:
            license_name = repo["licenseInfo"]["name"]
            analysis["license_distribution"][license_name] = analysis["license_distribution"].get(license_name, 0) + 1
        
        # Repository details
        repo_info = {
            "name": repo["name"],
            "description": repo["description"],
            "url": repo["url"],
            "is_private": repo["isPrivate"],
            "is_archived": repo["isArchived"],
            "is_fork": repo["isFork"],
            "is_template": repo["isTemplate"],
            "primary_language": repo["primaryLanguage"]["name"] if repo["primaryLanguage"] else None,
            "stars": repo["stargazerCount"],
            "forks": repo["forkCount"],
            "open_issues": repo["issues"]["totalCount"],
            "open_prs": repo["pullRequests"]["totalCount"],
            "created_at": repo["createdAt"],
            "updated_at": repo["updatedAt"],
            "pushed_at": repo["pushedAt"],
            "default_branch": repo["defaultBranchRef"]["name"] if repo["defaultBranchRef"] else None,
            "has_vulnerability_alerts": repo["vulnerabilityAlerts"]["totalCount"] > 0,
            "has_branch_protection": repo["branchProtectionRules"]["totalCount"] > 0
        }
        analysis["repositories"].append(repo_info)
    
    # Sort languages by usage
    analysis["language_distribution"] = dict(sorted(
        analysis["language_distribution"].items(), 
        key=lambda x: x[1], 
        reverse=True
    ))
    
    # Sort topics by usage
    analysis["topic_distribution"] = dict(sorted(
        analysis["topic_distribution"].items(), 
        key=lambda x: x[1], 
        reverse=True
    ))
    
    return analysis


def main():
    # Get token from environment
    token = os.getenv("GIT_PAT_FULL")
    if not token:
        print("Error: GIT_PAT_FULL environment variable not set")
        sys.exit(1)
    
    org_name = "skintwin-ai"
    
    # Fetch organization graph
    graph_data = fetch_organization_graph(org_name, token)
    
    # Save raw graph data
    output_file = "/home/ubuntu/skintwin-analysis/org_graph_data.json"
    with open(output_file, "w") as f:
        json.dump(graph_data, f, indent=2)
    print(f"✓ Organization graph data saved to {output_file}")
    
    # Analyze graph structure
    analysis = analyze_graph_structure(graph_data)
    
    # Save analysis
    analysis_file = "/home/ubuntu/skintwin-analysis/org_graph_analysis.json"
    with open(analysis_file, "w") as f:
        json.dump(analysis, f, indent=2)
    print(f"✓ Organization graph analysis saved to {analysis_file}")
    
    # Print summary
    print("\n" + "="*60)
    print("ORGANIZATION GRAPH SUMMARY")
    print("="*60)
    print(f"Organization: {analysis['organization_summary']['name']}")
    print(f"Total Repositories: {analysis['organization_summary']['total_repositories']}")
    print(f"Total Members: {analysis['organization_summary']['total_members']}")
    print(f"Total Teams: {analysis['organization_summary']['total_teams']}")
    print(f"\nRepository Breakdown:")
    print(f"  Public: {analysis['repository_analysis']['public']}")
    print(f"  Private: {analysis['repository_analysis']['private']}")
    print(f"  Archived: {analysis['repository_analysis']['archived']}")
    print(f"  Forks: {analysis['repository_analysis']['forks']}")
    print(f"  Templates: {analysis['repository_analysis']['templates']}")
    print(f"\nActivity Metrics:")
    print(f"  Total Stars: {analysis['activity_metrics']['total_stars']}")
    print(f"  Total Forks: {analysis['activity_metrics']['total_forks']}")
    print(f"  Open Issues: {analysis['activity_metrics']['total_open_issues']}")
    print(f"  Open PRs: {analysis['activity_metrics']['total_open_prs']}")
    print(f"\nTop Languages:")
    for lang, count in list(analysis['language_distribution'].items())[:5]:
        print(f"  {lang}: {count} repos")
    print(f"\nSecurity:")
    print(f"  Repos with vulnerability alerts: {analysis['security_metrics']['repos_with_vulnerability_alerts']}")
    print(f"  Repos with branch protection: {analysis['security_metrics']['repos_with_branch_protection']}")
    print("="*60)


if __name__ == "__main__":
    main()
