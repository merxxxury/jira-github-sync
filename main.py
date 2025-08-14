#!/usr/bin/env python3

import os
import sys
from requests.auth import HTTPBasicAuth

from sync_close_issue import sync_close_issue
from sync_open_issue import sync_open_issue


class JiraActionError(Exception):
    """Custom exception for Jira Action errors"""

    pass


class MissingEnvironmentVariableError(JiraActionError):
    """Raised when required environment variable is missing"""

    pass


def set_github_output(name: str, value: str):
    """Set GitHub Action output"""
    github_output = os.getenv("GITHUB_OUTPUT")
    if github_output:
        with open(github_output, "a") as f:
            f.write(f"{name}={value}\n")
    else:
        print(f"::set-output name={name}::{value}")


def get_required_env_var(var_name: str) -> str:
    """Get required environment variable or raise exception"""
    value = os.getenv(var_name)
    if not value:
        raise MissingEnvironmentVariableError(
            f"Required environment variable '{var_name}' is not set"
        )
    return value


def get_optional_env_var(var_name: str, default: str = "") -> str:
    """Get optional environment variable with default value"""
    return os.getenv(var_name, default)


def main():
    """Main function to execute the Jira sync action"""
    try:
        # Get required environment variables
        domain = get_required_env_var("JIRA_DOMAIN")
        api_token = get_required_env_var("JIRA_API_TOKEN")
        email = get_required_env_var("JIRA_EMAIL")
        action_type = get_required_env_var("ACTION_TYPE")

        # Validate action type
        if action_type not in ["open_issue", "close_issue"]:
            raise JiraActionError(
                f'Invalid ACTION_TYPE: "{action_type}". Must be "open_issue" or "close_issue"'
            )

        # Create authentication
        auth = HTTPBasicAuth(email, api_token)

        # Execute based on action type
        issue_key = None
        if action_type == "open_issue":
            issue_key = execute_open_issue(domain, auth)
            if issue_key:
                set_github_output("jira-issue-key", issue_key)
        elif action_type == "close_issue":
            execute_close_issue(domain, auth)

        print(f"✅ Successfully executed {action_type}")

    except MissingEnvironmentVariableError as e:
        print(f"Configuration Error: {e}", file=sys.stderr)
        sys.exit(1)
    except JiraActionError as e:
        print(f"Jira Action Error: {e}", file=sys.stderr)
        sys.exit(1)
    except Exception as e:
        print(f"Unexpected Error: {e}", file=sys.stderr)
        sys.exit(1)


def execute_open_issue(domain: str, auth: HTTPBasicAuth) -> str:
    """Execute open issue action"""
    try:
        # Get required variables for opening issue
        jira_project_key = get_required_env_var("JIRA_PROJECT_KEY")
        github_issue_title = get_required_env_var("GITHUB_ISSUE_TITLE")

        # Optional: issue type (defaults to Bug)
        issue_type = get_optional_env_var("JIRA_ISSUE_TYPE", "Bug")
        github_issue_body = get_optional_env_var("GITHUB_ISSUE_BODY")
        github_issue_url = get_optional_env_var("GITHUB_ISSUE_URL")

        return sync_open_issue(
            domain=domain,
            auth=auth,
            jira_project_key=jira_project_key,
            github_issue_title=github_issue_title,
            github_issue_body=github_issue_body,
            github_issue_url=github_issue_url,
            issue_type=issue_type,
        )
    except Exception as e:
        raise JiraActionError(f"Failed to open issue: {e}")


def execute_close_issue(domain: str, auth: HTTPBasicAuth):
    """Execute close issue action"""
    try:
        # Get required variables for closing issue
        jira_issue_key = get_required_env_var("JIRA_ISSUE_KEY")

        # Optional: status name (defaults to Done)
        jira_closed_status_name = get_optional_env_var(
            "JIRA_CLOSED_STATUS_NAME", "Done"
        )

        sync_close_issue(
            domain=domain,
            auth=auth,
            issue_id_or_key=jira_issue_key,
            status_name=jira_closed_status_name,
        )
    except Exception as e:
        raise JiraActionError(f"Failed to close issue: {e}")


if __name__ == "__main__":
    main()
