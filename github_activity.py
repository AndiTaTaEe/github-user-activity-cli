'''
This script should be able to fetch data from GET /users/{username}/events endpoint of GitHub API and display the recent activity of a given user.
'''

import argparse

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



    


