'''
This script should be able to fetch data from GET /users/{username}/events endpoint of GitHub API and display the recent activity of a given user.
'''

import argparse
from urllib.request import Request, urlopen
from urllib.error import URLError
import json

def _get_commit_count(repo_name: str, payload: dict) -> int | None:
    """
    return the number of commits in the payload if the repo_name matches, else return None
    """
    # fallback in case size/commits are still present in the payload (for older data)
    if isinstance(payload.get("size"), int):
        return payload["size"]
    if isinstance(payload.get("commits"), list):
        return len(payload["commits"])

    # current Github API - compare 'before' and 'head' hashes
    before_hash = payload.get("before")
    head_hash = payload.get("head")
    if not before_hash or not head_hash or before_hash == "0" * 40 or head_hash == "0" * 40:
        return None

    url = f"https://api.github.com/repos/{repo_name}/compare/{before_hash}...{head_hash}"
    req = Request(url, headers={'User-Agent': 'Mozilla/5.0', 'Accept': 'application/vnd.github+json'})

    try:
        with urlopen(req, timeout=10) as response:
            data = json.loads(response.read().decode("utf-8"))
            return data.get("ahead_by")
    except (URLError, json.JSONDecodeError, TimeoutError) as e:
        return None

def format_push_event(event: dict, fetch_count: bool = True) -> str:
    """
    format a PushEvent dictionary into a readable activity line
    """
    repo_name = event.get("repo", {}).get("name", "unknown repository")
    payload = event.get("payload", {})

    commit_count = _get_commit_count(repo_name, payload) if fetch_count else None
    if commit_count is None:
        return f"- Pushed commits to {repo_name}"

    label = "commit" if commit_count == 1 else "commits"
    return f"- Pushed {commit_count} {label} to {repo_name}"


def format_issue_event(event: dict) -> str:
    """
    format an IssuesEvent dictionary into a readable activity line
    """
    action = event.get("payload", {}).get("action", "performed an action on")
    issue_number = event.get("payload", {}).get("issue", {}).get("number", "unknown issue")
    repo_name = event.get("repo", {}).get("name", "unknown repository")
    return f"- {action.capitalize()} issue #{issue_number} in {repo_name}"

def format_watch_event(event: dict) -> str:
    """
    format a WatchEvent dictionary (starred) into a readable activity line
    """
    repo_name = event.get("repo", {}).get("name", "unknown repository")
    return f"- Starred {repo_name}"


# fetch recent events from the GitHub API for the provided username
def fetch_user_events(username):
    github_api_url = f'https://api.github.com/users/{username}/events'
    req = Request(github_api_url, headers={'User-Agent': 'Mozilla/5.0', 'Accept': 'application/vnd.github+json'})
    try:
        with urlopen(req, timeout=10) as response:
            data = json.loads(response.read().decode("utf-8"))
            for event in data:
                if event.get("type") == "PushEvent":
                    print(format_push_event(event))
                elif event.get("type") == "IssuesEvent":
                    print(format_issue_event(event))
                elif event.get("type") == "WatchEvent":
                    print(format_watch_event(event))
        
    except URLError as e:
        if hasattr(e, 'code'):
            print(f"The server couldn't fulfill the request. Error code: {e.code}")
        elif hasattr(e, 'reason'):
            print(f"Failed to reach the server. Reason: {e.reason}")


def main():
    # provide a GitHub username as a command-line argument
    github_parser = argparse.ArgumentParser(description='Fetch recent activity of a GitHub user.')

    # capture the GitHub username from the command line
    github_parser.add_argument('username', nargs='*', help='GitHub username to fetch activity for')
    args = github_parser.parse_args()

    # exit with a custom message if the username isn't provided / or too many args
    if not args.username:
        print("Error: Please provide a GitHub username.")
        exit(1)
    elif len(args.username) > 1:
        print("Error: Too many arguments provided. Please provide only the GitHub username.")
        exit(1)

    # fetch and display the recent activity of the provided GitHub username
    username = args.username[0]
    fetch_user_events(username)

if __name__ == "__main__":
    main()







    


