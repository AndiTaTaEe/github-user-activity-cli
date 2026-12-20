'''
This script should be able to fetch data from GET /users/{username}/events endpoint of GitHub API and display the recent activity of a given user.
'''

import argparse
from urllib.request import Request, urlopen
from urllib.error import URLError
import json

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

username = args.username[0]

# fetch recent events from the GitHub API for the provided username
github_api_url = f'https://api.github.com/users/{username}/events'
req = Request(github_api_url, headers={'User-Agent': 'Mozilla/5.0'})
try:
    response = urlopen(req)
    data = json.loads(response.read().decode())
    print(data)
except URLError as e:
    if hasattr(e, 'reason'):
        print(f"Failed to reach the server. Reason: {e.reason}")
    elif hasattr(e, 'code'):
        print(f"The server couldn't fulfill the request. Error code: {e.code}")







    


