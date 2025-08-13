import requests
from requests.auth import HTTPBasicAuth
import json
from typing import Optional


class JiraAPIError(Exception):
    """Exception raised for Jira API errors"""

    pass


def sync_open_issue(
    domain: str,
    auth: HTTPBasicAuth,
    jira_project_key: str,
    github_issue_title: str,
    github_issue_body: str,
    github_issue_url: str,
    issue_type: str = "Bug",
) -> Optional[str]:
    """
    Create a new Jira issue linked to a GitHub issue.

    Returns:
        str: The created Jira issue key, or None if creation failed

    Raises:
        JiraAPIError: If the API request fails
    """
    url = f"https://{domain}/rest/api/3/issue"
    headers = {"Accept": "application/json", "Content-Type": "application/json"}

    payload = {
        "fields": {
            "description": {
                "content": [
                    {
                        "content": [
                            {
                                "text": github_issue_body + "\n\n",
                                "type": "text",
                            },
                            {
                                "type": "text",
                                "text": "Open GitHub Issue",
                                "marks": [
                                    {
                                        "type": "link",
                                        "attrs": {"href": github_issue_url},
                                    }
                                ],
                            },
                        ],
                        "type": "paragraph",
                    }
                ],
                "type": "doc",
                "version": 1,
            },
            "project": {"key": jira_project_key},
            "issuetype": {"name": issue_type},
            "summary": github_issue_title,
        },
        "update": {},
    }

    try:
        response = requests.post(
            url, data=json.dumps(payload), headers=headers, auth=auth, timeout=30
        )

        # Check if request was successful
        if response.status_code == 201:
            response_data = response.json()
            issue_key = response_data.get("key")
            print(f"✅ Successfully created Jira issue: {issue_key}")
            print(f"🔗 Issue URL: https://{domain}/browse/{issue_key}")
            return issue_key
        else:
            error_details = ""
            try:
                error_data = response.json()
                if "errors" in error_data:
                    error_details = json.dumps(error_data["errors"], indent=2)
                elif "errorMessages" in error_data:
                    error_details = ", ".join(error_data["errorMessages"])
                else:
                    error_details = json.dumps(error_data, indent=2)
            except json.JSONDecodeError:
                error_details = response.text

            raise JiraAPIError(
                f"Failed to create Jira issue. Status: {response.status_code}, "
                f"Error: {error_details}"
            )

    except requests.exceptions.RequestException as e:
        raise JiraAPIError(f"Network error while creating Jira issue: {e}")
    except json.JSONDecodeError as e:
        raise JiraAPIError(f"Invalid JSON response from Jira API: {e}")
