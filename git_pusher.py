#!/usr/bin/env python3
"""
GitHub Repository README Auto-Updater
Automatically pushes random updates to README files across multiple repositories
"""

import os
import random
import requests
import subprocess
import tempfile
import time
from datetime import datetime
from typing import List, Dict
import json

class GitHubReadmeUpdater:
    def __init__(self, github_token: str, username: str, target_repos: List[str]):
        """
        Initialize the GitHub README updater
        
        Args:
            github_token: GitHub personal access token
            username: GitHub username
            target_repos: List of repository names to update (e.g., ['repo1', 'repo2'])
        """
        self.github_token = github_token
        self.username = username
        self.target_repos = target_repos
        self.headers = {
            'Authorization': f'token {github_token}',
            'Accept': 'application/vnd.github.v3+json'
        }
        self.base_url = 'https://api.github.com'
        
    def get_target_repositories(self) -> List[Dict]:
        """Get information for target repositories"""
        repos = []
        
        for repo_name in self.target_repos:
            url = f"{self.base_url}/repos/{self.username}/{repo_name}"
            response = requests.get(url, headers=self.headers)
            
            if response.status_code == 200:
                repo_data = response.json()
                repos.append(repo_data)
                print(f"✅ Found repository: {repo_name}")
            else:
                print(f"❌ Could not access repository: {repo_name} (Status: {response.status_code})")
                
        return repos
    
    def get_random_update_content(self) -> Dict[str, str]:
        """Generate random content for README updates"""
        updates = {
            'badge': {
                'content': f"\n![Last Updated](https://img.shields.io/badge/Last%20Updated-{datetime.now().strftime('%Y--%m--%d')}-blue)\n",
                'description': 'Added last updated badge'
            },
            'stats': {
                'content': f"\n## 📊 Repository Stats\n- Last activity: {datetime.now().strftime('%B %d, %Y')}\n- Status: Active\n\n",
                'description': 'Updated repository statistics'
            },
            'timestamp': {
                'content': f"\n---\n*Last updated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S UTC')}*\n",
                'description': 'Updated timestamp'
            },
            'activity': {
                'content': f"\n## 🔄 Recent Activity\n- Repository maintenance on {datetime.now().strftime('%B %d, %Y')}\n- Automated updates active\n\n",
                'description': 'Added activity log'
            },
            'version': {
                'content': f"\n## Version\nCurrent version: v{random.randint(1,9)}.{random.randint(0,9)}.{random.randint(0,9)}\n\n",
                'description': 'Updated version information'
            }
        }
        
        return random.choice(list(updates.values())) 
   
    def clone_and_update_repo(self, repo: Dict) -> bool:
        """Clone repository, update README, and push changes"""
        repo_name = repo['name']
        clone_url = repo['clone_url']
        original_dir = os.getcwd()  # Save current directory
        
        with tempfile.TemporaryDirectory() as temp_dir:
            try:
                # Clone repository
                print(f"Cloning {repo_name}...")
                subprocess.run([
                    'git', 'clone', clone_url, temp_dir
                ], check=True, capture_output=True)
                
                # Change to repo directory
                os.chdir(temp_dir)
                
                # Configure git user
                subprocess.run(['git', 'config', 'user.name', self.username], check=True)
                subprocess.run(['git', 'config', 'user.email', f'{self.username}@users.noreply.github.com'], check=True)
                
                # Find README file
                readme_files = ['README.md', 'readme.md', 'Readme.md', 'README.txt', 'readme.txt']
                readme_path = None
                
                for readme_file in readme_files:
                    if os.path.exists(readme_file):
                        readme_path = readme_file
                        break
                
                if not readme_path:
                    # Create a new README if none exists
                    readme_path = 'README.md'
                    with open(readme_path, 'w') as f:
                        f.write(f"# {repo_name}\n\nThis repository was automatically updated.\n")
                
                # Read current README content
                with open(readme_path, 'r', encoding='utf-8') as f:
                    current_content = f.read()
                
                # Get random update
                update = self.get_random_update_content()
                
                # Add update to README
                updated_content = current_content + update['content']
                
                # Write updated content
                with open(readme_path, 'w', encoding='utf-8') as f:
                    f.write(updated_content)
                
                # Check if there are changes
                result = subprocess.run(['git', 'status', '--porcelain'], 
                                      capture_output=True, text=True)
                
                if not result.stdout.strip():
                    print(f"No changes needed for {repo_name}")
                    return False
                
                # Stage changes
                subprocess.run(['git', 'add', readme_path], check=True)
                
                # Commit changes
                commit_message = f"docs: {update['description']}"
                subprocess.run(['git', 'commit', '-m', commit_message], check=True)
                
                # Push changes
                push_url = clone_url.replace('https://', f'https://{self.github_token}@')
                subprocess.run(['git', 'push', push_url, 'main'], check=True)
                
                print(f"✅ Successfully updated {repo_name}")
                return True
                
            except subprocess.CalledProcessError as e:
                print(f"❌ Error updating {repo_name}: {e}")
                return False
            except Exception as e:
                print(f"❌ Unexpected error with {repo_name}: {e}")
                return False
            finally:
                # Always return to original directory
                os.chdir(original_dir)
    
    def update_target_repositories(self, random_selection: bool = True, count: int = None):
        """Update target repositories"""
        print("Fetching target repositories...")
        repos = self.get_target_repositories()
        
        if not repos:
            print("No accessible repositories found!")
            return
        
        print(f"Found {len(repos)} accessible repositories")
        
        # Select repositories to update
        if random_selection and count:
            selected_repos = random.sample(repos, min(count, len(repos)))
            print(f"Randomly selected {len(selected_repos)} repositories to update...")
        else:
            selected_repos = repos
            print(f"Updating all {len(selected_repos)} target repositories...")
        
        successful_updates = 0
        for repo in selected_repos:
            print(f"\n📝 Processing: {repo['name']}")
            if self.clone_and_update_repo(repo):
                successful_updates += 1
            
            # Add delay between updates to avoid rate limiting
            time.sleep(2)
        
        print(f"\n🎉 Successfully updated {successful_updates}/{len(selected_repos)} repositories")


def main():
    """Main function to run the updater"""
    # Configuration - EDIT THESE REPOSITORIES
    TARGET_REPOSITORIES = [
        "AegisAI",    # Replace with your actual repository names
        "Gestura",    # Example: "my-awesome-project"
        # "your-repo-name-3",    # Example: "python-scripts"
        # Add more repositories as needed
    ]
    
    GITHUB_TOKEN = os.getenv('GITHUB_TOKEN')
    GITHUB_USERNAME = os.getenv('GITHUB_USERNAME')
    
    # For testing only - remove these lines and use environment variables instead
    if not GITHUB_TOKEN:
        GITHUB_TOKEN = "YOUR-TOKEN"  # Replace with your fresh token
    if not GITHUB_USERNAME:
        GITHUB_USERNAME = "abhishekkcrs"
    
    if not GITHUB_TOKEN:
        print("❌ Please set GITHUB_TOKEN environment variable")
        print("Create a personal access token at: https://github.com/settings/tokens")
        return
    
    if not GITHUB_USERNAME:
        print("❌ Please set GITHUB_USERNAME environment variable")
        return
    
    if not TARGET_REPOSITORIES or TARGET_REPOSITORIES == ["repo1", "repo2", "repo3"]:
        print("❌ Please edit TARGET_REPOSITORIES list in the main() function")
        print("Add your actual repository names to the list")
        return
    
    print(f"🎯 Target repositories: {', '.join(TARGET_REPOSITORIES)}")
    
    # Initialize updater
    updater = GitHubReadmeUpdater(GITHUB_TOKEN, GITHUB_USERNAME, TARGET_REPOSITORIES)
    
    # Update repositories
    try:
        # Options:
        # 1. Update all target repos: updater.update_target_repositories(random_selection=False)
        # 2. Update random selection: updater.update_target_repositories(random_selection=True, count=2)
        updater.update_target_repositories(random_selection=True, count=2)
    except KeyboardInterrupt:
        print("\n⏹️ Operation cancelled by user")
    except Exception as e:
        print(f"❌ Error: {e}")


if __name__ == "__main__":
    main()