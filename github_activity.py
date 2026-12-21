'''
This script should be able to fetch data from GET /users/{username}/events endpoint of GitHub API and display the recent activity of a given user.
'''

import argparse
from urllib.request import Request, urlopen
from urllib.error import URLError
import json

from utils.format_events import format_push_event, format_issue_event, format_watch_event, format_pull_request_event, format_fork_event, format_create_event, format_issue_comment_event

def _parse_event(event: dict) -> str:
    """
    Parse a GitHub event and return a formatted string representing the activity.
    """
    event_type = event.get("type")
    if event_type == "PushEvent":
        return format_push_event(event)
    elif event_type == "IssuesEvent":
        return format_issue_event(event)
    elif event_type == "WatchEvent":
        return format_watch_event(event)
    elif event_type == "PullRequestEvent":
        return format_pull_request_event(event)
    elif event_type == "ForkEvent":
        return format_fork_event(event)
    elif event_type == "CreateEvent":
        return format_create_event(event)
    elif event_type == "IssueCommentEvent":
        return format_issue_comment_event(event)
    else:
        return f"- {event_type} in {event.get('repo', {}).get('name', 'unknown repository')}"

# fetch recent events from the GitHub API for the provided username
def fetch_user_events(username):
    github_api_url = f'https://api.github.com/users/{username}/events'
    req = Request(github_api_url, headers={'User-Agent': 'Mozilla/5.0', 'Accept': 'application/vnd.github+json'})
    try:
        with urlopen(req, timeout=10) as response:
            data = json.loads(response.read().decode("utf-8"))
            for event in data:
                activity_line = _parse_event(event)
                if activity_line:
                    print(activity_line)
            if not data:
                print(f"No recent activity found for user '{username}'.")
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







    


