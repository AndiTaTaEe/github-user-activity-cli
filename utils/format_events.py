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

def format_pull_request_event(event: dict) -> str:
    """
    format a PullRequestEvent dictionary into a readable activity line
    """
    action = event.get("payload", {}).get("action", "performed an action on")
    pr_number = event.get("payload", {}).get("pull_request", {}).get("number", "unknown pull request")
    repo_name = event.get("repo", {}).get("name", "unknown repository")
    return f"- {action.capitalize()} pull request #{pr_number} in {repo_name}"

def format_fork_event(event: dict) -> str:
    """
    format a ForkEvent dictionary into a readable activity line
    """
    action = event.get("payload", {}).get("action", "forked")
    repo_name = event.get("repo", {}).get("name", "unknown repository")
    forkee_name = event.get("payload", {}).get("forkee", {}).get("full_name", "unknown fork")

    return f"- {action.capitalize()} {repo_name} to {forkee_name}"

def format_create_event(event: dict) -> str:
    """
    format a CreateEvent dictionary into a readable activity line
    """
    ref_type = event.get("payload", {}).get("ref_type", "unknown type")
    ref_name = event.get("payload", {}).get("ref", "unknown reference")
    repo_name = event.get("repo", {}).get("name", "unknown repository")

    return f"- Created {ref_type} '{ref_name}' in {repo_name}"

def format_issue_comment_event(event: dict) -> str:
    """
    format an IssueCommentEvent dictionary into a readable activity line
    """
    action = event.get("payload", {}).get("action", "created a comment on")
    issue_number = event.get("payload", {}).get("issue", {}).get("number", "unknown issue")
    repo_name = event.get("repo", {}).get("name", "unknown repository")
    return f"- {action.capitalize()} comment on issue #{issue_number} in {repo_name}"