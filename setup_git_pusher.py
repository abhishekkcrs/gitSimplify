#!/usr/bin/env python3
"""
Setup script for GitHub README Auto-Updater
Helps configure environment variables and test the setup
"""

import os
import getpass
import subprocess
import sys

def install_requirements():
    """Install required packages"""
    try:
        subprocess.check_call([sys.executable, '-m', 'pip', 'install', '-r', 'requirements.txt'])
        print("✅ Requirements installed successfully")
    except subprocess.CalledProcessError:
        print("❌ Failed to install requirements")
        return False
    return True

def setup_environment():
    """Setup environment variables"""
    print("🔧 Setting up GitHub credentials...")
    
    # Get GitHub username
    username = input("Enter your GitHub username: ").strip()
    if not username:
        print("❌ Username is required")
        return False
    
    # Get GitHub token
    print("\n📝 You need a GitHub Personal Access Token with 'repo' permissions")
    print("Create one at: https://github.com/settings/tokens")
    token = getpass.getpass("Enter your GitHub token: ").strip()
    if not token:
        print("❌ Token is required")
        return False
    
    # Create .env file
    with open('.env', 'w') as f:
        f.write(f"GITHUB_USERNAME={username}\n")
        f.write(f"GITHUB_TOKEN={token}\n")
    
    print("✅ Environment variables saved to .env file")
    print("\n💡 To use the script, run:")
    print("   python -c \"import os; exec(open('.env').read().replace('=', '=os.environ.setdefault(\\\"').replace('\\n', '\\\"); ')); exec(open('git_pusher.py').read())\"")
    print("\nOr set environment variables manually:")
    print(f"   set GITHUB_USERNAME={username}")
    print(f"   set GITHUB_TOKEN={token}")
    print("   python git_pusher.py")
    
    return True

def test_setup():
    """Test the GitHub API connection"""
    try:
        from git_pusher import GitHubReadmeUpdater
        
        # Load environment variables from .env if it exists
        if os.path.exists('.env'):
            with open('.env', 'r') as f:
                for line in f:
                    if '=' in line:
                        key, value = line.strip().split('=', 1)
                        os.environ[key] = value
        
        token = os.getenv('GITHUB_TOKEN')
        username = os.getenv('GITHUB_USERNAME')
        
        if not token or not username:
            print("❌ Environment variables not set")
            return False
        
        updater = GitHubReadmeUpdater(token, username)
        repos = updater.get_repositories()
        
        print(f"✅ Successfully connected! Found {len(repos)} repositories")
        return True
        
    except Exception as e:
        print(f"❌ Test failed: {e}")
        return False

def main():
    print("🚀 GitHub README Auto-Updater Setup")
    print("=" * 40)
    
    # Install requirements
    if not install_requirements():
        return
    
    # Setup environment
    if not setup_environment():
        return
    
    # Test setup
    print("\n🧪 Testing setup...")
    if test_setup():
        print("\n🎉 Setup complete! You can now run git_pusher.py")
    else:
        print("\n❌ Setup test failed. Please check your credentials.")

if __name__ == "__main__":
    main()