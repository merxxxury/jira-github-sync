import requests
from requests.auth import HTTPBasicAuth
import json
from typing import Optional, Dict, Any, List


class JiraAPIError(Exception):
    """Exception raised for Jira API errors"""

    pass


def sync_close_issue(
    domain: str, auth: HTTPBasicAuth, issue_id_or_key: str, status_name: str
) -> bool:
    """
    Close a Jira issue by transitioning it to the specified status.

    Returns:
        bool: True if the issue was successfully closed, False otherwise

    Raises:
        JiraAPIError: If the API request fails
    """
    transitions_url = f"https://{domain}/rest/api/3/issue/{issue_id_or_key}/transitions"
    headers = {"Accept": "application/json", "Content-Type": "application/json"}

    try:
        # Get available transitions
        print(f"🔍 Getting available transitions for issue: {issue_id_or_key}")
        transitions_response = requests.get(
            transitions_url, headers=headers, auth=auth, timeout=30
        )

        if not transitions_response.ok:
            raise JiraAPIError(
                f"Failed to get transitions for issue {issue_id_or_key}. "
                f"Status: {transitions_response.status_code}, "
                f"Response: {transitions_response.text}"
            )

        transitions_data = transitions_response.json()
        transition_id = get_transition_id_by_name(transitions_data, status_name)

        # Fallback to "Done" if the specified status is not found
        if transition_id is None:
            print(
                f"⚠️  Transition '{status_name}' not found. Trying 'Done' as fallback..."
            )
            transition_id = get_transition_id_by_name(transitions_data, "done")

        if transition_id is None:
            available_transitions = get_available_transition_names(transitions_data)
            raise JiraAPIError(
                f"Neither '{status_name}' nor 'Done' transitions are available for issue {issue_id_or_key}. "
                f"Available transitions: {', '.join(available_transitions)}"
            )

        # Execute the transition
        payload = {"transition": {"id": transition_id}}

        print(
            f"🔄 Transitioning issue {issue_id_or_key} to status '{status_name}' (ID: {transition_id})"
        )
        response = requests.post(
            transitions_url,
            data=json.dumps(payload),
            headers=headers,
            auth=auth,
            timeout=30,
        )

        if response.status_code == 204:
            print(f"✅ Successfully transitioned issue {issue_id_or_key}")
            print(f"🔗 Issue URL: https://{domain}/browse/{issue_id_or_key}")
            return True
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
                f"Failed to transition issue {issue_id_or_key}. "
                f"Status: {response.status_code}, Error: {error_details}"
            )

    except requests.exceptions.RequestException as e:
        raise JiraAPIError(f"Network error while closing Jira issue: {e}")
    except json.JSONDecodeError as e:
        raise JiraAPIError(f"Invalid JSON response from Jira API: {e}")


def get_transition_id_by_name(
    transitions_data: Dict[str, Any], status_name: str
) -> Optional[int]:
    """
    Get transition ID by status name (case-insensitive).

    Args:
        transitions_data: Response from Jira transitions API
        status_name: Name of the target status

    Returns:
        int: Transition ID if found, None otherwise
    """
    status_name_lower = status_name.lower().strip()

    for transition in transitions_data.get("transitions", []):
        transition_name = transition.get("name", "").lower().strip()
        if transition_name == status_name_lower:
            return int(transition["id"])

    return None


def get_available_transition_names(transitions_data: Dict[str, Any]) -> List[str]:
    """
    Get list of available transition names.

    Args:
        transitions_data: Response from Jira transitions API

    Returns:
        List[str]: List of available transition names
    """
    return [
        transition.get("name", "Unknown")
        for transition in transitions_data.get("transitions", [])
    ]
