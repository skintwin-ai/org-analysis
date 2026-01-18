#!/usr/bin/env python3
"""
Visualize organization graph with insights
"""
import json
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from datetime import datetime
import os

# Set style
plt.style.use('seaborn-v0_8-darkgrid')

def load_data():
    """Load analysis data"""
    with open('/home/ubuntu/skintwin-analysis/org_graph_analysis.json', 'r') as f:
        return json.load(f)

def create_visualizations(data):
    """Create comprehensive visualization dashboard"""
    
    # Create figure with subplots
    fig = plt.figure(figsize=(20, 12))
    fig.suptitle('SkinTwin AI Organization Analysis Dashboard', 
                 fontsize=20, fontweight='bold', y=0.98)
    
    # 1. Repository Distribution (Pie Chart)
    ax1 = plt.subplot(2, 3, 1)
    repo_analysis = data['repository_analysis']
    sizes = [repo_analysis['public'], repo_analysis['private']]
    labels = [f"Public\n({repo_analysis['public']})", 
              f"Private\n({repo_analysis['private']})"]
    colors = ['#2ecc71', '#e74c3c']
    explode = (0.1, 0)
    
    ax1.pie(sizes, explode=explode, labels=labels, colors=colors,
            autopct='%1.1f%%', shadow=True, startangle=90,
            textprops={'fontsize': 11, 'fontweight': 'bold'})
    ax1.set_title('Repository Visibility Distribution', fontsize=13, fontweight='bold', pad=15)
    
    # 2. Language Distribution (Horizontal Bar Chart)
    ax2 = plt.subplot(2, 3, 2)
    languages = data['language_distribution']
    lang_names = list(languages.keys())
    lang_counts = list(languages.values())
    
    colors_lang = ['#3498db', '#e67e22', '#9b59b6', '#1abc9c', '#f39c12', '#95a5a6']
    bars = ax2.barh(lang_names, lang_counts, color=colors_lang[:len(lang_names)])
    
    ax2.set_xlabel('Number of Repositories', fontsize=11, fontweight='bold')
    ax2.set_title('Programming Language Distribution', fontsize=13, fontweight='bold', pad=15)
    ax2.grid(axis='x', alpha=0.3)
    
    # Add value labels on bars
    for i, (bar, count) in enumerate(zip(bars, lang_counts)):
        ax2.text(count + 0.1, i, str(count), va='center', fontsize=10, fontweight='bold')
    
    # 3. Repository Features (Stacked Bar Chart)
    ax3 = plt.subplot(2, 3, 3)
    features = {
        'Issues': repo_analysis['with_issues'],
        'Wiki': repo_analysis['with_wiki'],
        'Discussions': repo_analysis['with_discussions'],
        'Templates': repo_analysis['templates']
    }
    
    feature_names = list(features.keys())
    feature_counts = list(features.values())
    total_repos = repo_analysis['total']
    
    # Calculate percentages
    percentages = [(count / total_repos) * 100 for count in feature_counts]
    
    colors_features = ['#3498db', '#2ecc71', '#f39c12', '#9b59b6']
    bars = ax3.bar(feature_names, percentages, color=colors_features)
    
    ax3.set_ylabel('Percentage of Repositories (%)', fontsize=11, fontweight='bold')
    ax3.set_title('Repository Features Enabled', fontsize=13, fontweight='bold', pad=15)
    ax3.set_ylim(0, 110)
    ax3.grid(axis='y', alpha=0.3)
    
    # Add value labels on bars
    for bar, pct, count in zip(bars, percentages, feature_counts):
        height = bar.get_height()
        ax3.text(bar.get_x() + bar.get_width()/2., height + 2,
                f'{pct:.0f}%\n({count}/{total_repos})',
                ha='center', va='bottom', fontsize=9, fontweight='bold')
    
    # 4. Activity Metrics (Bar Chart)
    ax4 = plt.subplot(2, 3, 4)
    activity = data['activity_metrics']
    
    metrics = ['Stars', 'Forks', 'Watchers', 'Open\nIssues', 'Open\nPRs']
    values = [
        activity['total_stars'],
        activity['total_forks'],
        activity['total_watchers'],
        activity['total_open_issues'],
        activity['total_open_prs']
    ]
    
    colors_activity = ['#f39c12', '#e74c3c', '#3498db', '#2ecc71', '#9b59b6']
    bars = ax4.bar(metrics, values, color=colors_activity)
    
    ax4.set_ylabel('Count', fontsize=11, fontweight='bold')
    ax4.set_title('Activity Metrics', fontsize=13, fontweight='bold', pad=15)
    ax4.grid(axis='y', alpha=0.3)
    
    # Add value labels on bars
    for bar, val in zip(bars, values):
        height = bar.get_height()
        ax4.text(bar.get_x() + bar.get_width()/2., height + 0.05,
                str(val), ha='center', va='bottom', fontsize=10, fontweight='bold')
    
    # 5. Security Status (Gauge-style visualization)
    ax5 = plt.subplot(2, 3, 5)
    security = data['security_metrics']
    
    categories = ['Vulnerability\nAlerts', 'Branch\nProtection']
    repos_affected = [
        security['repos_with_vulnerability_alerts'],
        security['repos_with_branch_protection']
    ]
    
    # Calculate percentages
    sec_percentages = [(count / total_repos) * 100 for count in repos_affected]
    
    colors_security = ['#e74c3c', '#f39c12']
    bars = ax5.bar(categories, sec_percentages, color=colors_security)
    
    ax5.set_ylabel('Percentage of Repositories (%)', fontsize=11, fontweight='bold')
    ax5.set_title('Security Configuration Status', fontsize=13, fontweight='bold', pad=15)
    ax5.set_ylim(0, 110)
    ax5.grid(axis='y', alpha=0.3)
    
    # Add value labels and status indicators
    for bar, pct, count in zip(bars, sec_percentages, repos_affected):
        height = bar.get_height()
        status = '✓ Good' if count == 0 and 'Vulnerability' in categories[bars.index(bar)] else '✗ Needs Attention'
        ax5.text(bar.get_x() + bar.get_width()/2., height + 2,
                f'{pct:.0f}%\n({count}/{total_repos})\n{status}',
                ha='center', va='bottom', fontsize=9, fontweight='bold')
    
    # 6. License Distribution (Pie Chart)
    ax6 = plt.subplot(2, 3, 6)
    licenses = data['license_distribution']
    
    # Add "No License" category
    total_licensed = sum(licenses.values())
    unlicensed = total_repos - total_licensed
    
    license_data = list(licenses.items())
    license_data.append(('No License', unlicensed))
    
    license_names = [name for name, _ in license_data]
    license_counts = [count for _, count in license_data]
    
    colors_license = ['#2ecc71', '#3498db', '#e74c3c']
    
    wedges, texts, autotexts = ax6.pie(license_counts, labels=license_names, colors=colors_license,
                                        autopct='%1.1f%%', shadow=True, startangle=45,
                                        textprops={'fontsize': 9})
    
    # Make percentage text bold
    for autotext in autotexts:
        autotext.set_color('white')
        autotext.set_fontweight('bold')
        autotext.set_fontsize(10)
    
    ax6.set_title('License Distribution', fontsize=13, fontweight='bold', pad=15)
    
    # Add summary statistics box
    summary_text = f"""
    Organization: {data['organization_summary']['name']}
    Total Repositories: {data['organization_summary']['total_repositories']}
    Total Members: {data['organization_summary']['total_members']}
    Total Teams: {data['organization_summary']['total_teams']}
    Created: {data['organization_summary']['created_at'][:10]}
    """
    
    fig.text(0.02, 0.02, summary_text, fontsize=10, 
             bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.3),
             verticalalignment='bottom', family='monospace')
    
    plt.tight_layout(rect=[0, 0.03, 1, 0.96])
    
    # Save figure
    output_path = '/home/ubuntu/skintwin-analysis/org_graph_visualization.png'
    plt.savefig(output_path, dpi=300, bbox_inches='tight', facecolor='white')
    print(f"✓ Visualization saved to {output_path}")
    
    return output_path

def create_timeline_visualization(data):
    """Create repository creation timeline"""
    
    fig, ax = plt.subplots(figsize=(16, 10))
    
    # Extract repository creation dates
    repos = data['repositories']
    repo_dates = []
    
    for repo in repos:
        created_at = datetime.fromisoformat(repo['created_at'].replace('Z', '+00:00'))
        repo_dates.append({
            'name': repo['name'],
            'date': created_at,
            'language': repo['primary_language'] or 'None',
            'is_template': repo['is_template']
        })
    
    # Sort by date
    repo_dates.sort(key=lambda x: x['date'])
    
    # Create timeline
    dates = [r['date'] for r in repo_dates]
    names = [r['name'] for r in repo_dates]
    languages = [r['language'] for r in repo_dates]
    
    # Color mapping for languages
    lang_colors = {
        'Python': '#3498db',
        'TypeScript': '#e67e22',
        'Mermaid': '#9b59b6',
        'PHP': '#1abc9c',
        'HTML': '#f39c12',
        'None': '#95a5a6'
    }
    
    colors = [lang_colors.get(lang, '#95a5a6') for lang in languages]
    
    # Plot timeline
    y_positions = range(len(names))
    
    for i, (date, name, color, repo_info) in enumerate(zip(dates, names, colors, repo_dates)):
        marker = 's' if repo_info['is_template'] else 'o'
        markersize = 12 if repo_info['is_template'] else 10
        
        ax.scatter(date, i, c=color, s=200, marker=marker, 
                  edgecolors='black', linewidth=1.5, zorder=3)
        
        # Add repository name
        ax.text(date, i, f"  {name}", va='center', ha='left', 
               fontsize=9, fontweight='bold')
    
    ax.set_yticks(y_positions)
    ax.set_yticklabels([''] * len(names))
    ax.set_xlabel('Date', fontsize=12, fontweight='bold')
    ax.set_title('Repository Creation Timeline', fontsize=16, fontweight='bold', pad=20)
    ax.grid(axis='x', alpha=0.3)
    
    # Add legend
    legend_elements = [
        mpatches.Patch(color=color, label=lang) 
        for lang, color in lang_colors.items()
    ]
    legend_elements.extend([
        plt.Line2D([0], [0], marker='o', color='w', markerfacecolor='gray', 
                  markersize=10, label='Regular Repo'),
        plt.Line2D([0], [0], marker='s', color='w', markerfacecolor='gray', 
                  markersize=10, label='Template Repo')
    ])
    
    ax.legend(handles=legend_elements, loc='upper left', 
             bbox_to_anchor=(1.02, 1), fontsize=10)
    
    plt.tight_layout()
    
    # Save figure
    output_path = '/home/ubuntu/skintwin-analysis/repo_timeline.png'
    plt.savefig(output_path, dpi=300, bbox_inches='tight', facecolor='white')
    print(f"✓ Timeline visualization saved to {output_path}")
    
    return output_path

def main():
    print("Loading organization graph data...")
    data = load_data()
    
    print("Creating visualizations...")
    viz_path = create_visualizations(data)
    timeline_path = create_timeline_visualization(data)
    
    print("\n✓ All visualizations created successfully!")
    print(f"  - Dashboard: {viz_path}")
    print(f"  - Timeline: {timeline_path}")

if __name__ == "__main__":
    main()
