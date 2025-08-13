# Jira GitHub Sync Action

A GitHub Action to synchronize GitHub issues with Jira. This action can create Jira issues from GitHub issues or close existing Jira issues.

## Features

- 🔗 **Create Jira issues** from GitHub issues with automatic linking
- ✅ **Close Jira issues** by transitioning them to specified status
- 🛡️ **Robust error handling** with detailed error messages
- 🔧 **Flexible configuration** with required and optional parameters
- 📝 **Detailed logging** for debugging and monitoring

## Supported Actions

1. **`open_issue`** - Create a new Jira issue linked to a GitHub issue
2. **`close_issue`** - Close an existing Jira issue by transitioning its status

## Usage

### Prerequisites

1. **Jira API Token**: Generate an API token from your Jira account settings
2. **Jira Domain**: Your Atlassian domain (e.g., `company.atlassian.net`)
3. **Jira Email**: Email address associated with your Jira account

### Basic Setup

Add the following secrets to your GitHub repository:
- `JIRA_DOMAIN`: Your Jira domain
- `JIRA_EMAIL`: Your Jira email address  
- `JIRA_API_TOKEN`: Your Jira API token

## Examples

### 1. Create Jira Issue from GitHub Issue

```yaml
name: Create Jira Issue
on:
  issues:
    types: [opened]

jobs:
  create-jira-issue:
    runs-on: ubuntu-latest
    steps:
      - name: Create Jira Issue
        uses: merxxxury/jira-github-sync@v1
        with:
          jira-domain: ${{ secrets.JIRA_DOMAIN }}
          jira-email: ${{ secrets.JIRA_EMAIL }}
          jira-api-token: ${{ secrets.JIRA_API_TOKEN }}
          action-type: 'open_issue'
          jira-project-key: 'PROJ'
          github-issue-title: ${{ github.event.issue.title }}
          github-issue-body: ${{ github.event.issue.body }}
          github-issue-url: ${{ github.event.issue.html_url }}
          jira-issue-type: 'Bug'  # Optional, defaults to 'Bug'
```

### 2. Close Jira Issue

```yaml
name: Close Jira Issue
on:
  issues:
    types: [closed]

jobs:
  close-jira-issue:
    runs-on: ubuntu-latest
    steps:
      - name: Close Jira Issue
        uses: merxxxury/jira-github-sync@v1
        with:
          jira-domain: ${{ secrets.JIRA_DOMAIN }}
          jira-email: ${{ secrets.JIRA_EMAIL }}
          jira-api-token: ${{ secrets.JIRA_API_TOKEN }}
          action-type: 'close_issue'
          jira-issue-key: 'PROJ-123'
          jira-closed-status-name: 'Done'  # Optional, defaults to 'Done'
```

### 3. Advanced Workflow with Issue Parsing

```yaml
name: Sync GitHub Issues with Jira
on:
  issues:
    types: [opened, closed]
  issue_comment:
    types: [created]

jobs:
  sync-with-jira:
    runs-on: ubuntu-latest
    steps:
      - name: Parse Issue for Jira Key
        id: parse
        run: |
          # Extract Jira key from issue title or body
          JIRA_KEY=$(echo "${{ github.event.issue.title }} ${{ github.event.issue.body }}" | grep -oE '[A-Z]+-[0-9]+' | head -1)
          echo "jira_key=$JIRA_KEY" >> $GITHUB_OUTPUT
      
      - name: Create Jira Issue
        if: github.event.action == 'opened' && steps.parse.outputs.jira_key == ''
        uses: merxxxury/jira-github-sync@v1
        with:
          jira-domain: ${{ secrets.JIRA_DOMAIN }}
          jira-email: ${{ secrets.JIRA_EMAIL }}
          jira-api-token: ${{ secrets.JIRA_API_TOKEN }}
          action-type: 'open_issue'
          jira-project-key: 'SUPPORT'
          github-issue-title: ${{ github.event.issue.title }}
          github-issue-body: ${{ github.event.issue.body }}
          github-issue-url: ${{ github.event.issue.html_url }}
          jira-issue-type: 'Task'
      
      - name: Close Jira Issue
        if: github.event.action == 'closed' && steps.parse.outputs.jira_key != ''
        uses: merxxxury/jira-github-sync@v1
        with:
          jira-domain: ${{ secrets.JIRA_DOMAIN }}
          jira-email: ${{ secrets.JIRA_EMAIL }}
          jira-api-token: ${{ secrets.JIRA_API_TOKEN }}
          action-type: 'close_issue'
          jira-issue-key: ${{ steps.parse.outputs.jira_key }}
          jira-closed-status-name: 'Resolved'
```

### 4. Manual Trigger with Inputs

```yaml
name: Manual Jira Sync
on:
  workflow_dispatch:
    inputs:
      action_type:
        description: 'Action to perform'
        required: true
        default: 'open_issue'
        type: choice
        options:
          - open_issue
          - close_issue
      jira_issue_key:
        description: 'Jira Issue Key (for close_issue)'
        required: false
      github_issue_number:
        description: 'GitHub Issue Number (for open_issue)'
        required: false

jobs:
  manual-sync:
    runs-on: ubuntu-latest
    steps:
      - name: Get GitHub Issue Details
        if: github.event.inputs.action_type == 'open_issue'
        id: issue
        uses: actions/github-script@v7
        with:
          script: |
            const issue = await github.rest.issues.get({
              owner: context.repo.owner,
              repo: context.repo.repo,
              issue_number: ${{ github.event.inputs.github_issue_number }}
            });
            return issue.data;
      
      - name: Sync with Jira
        uses: merxxxury/jira-github-sync@v1
        with:
          jira-domain: ${{ secrets.JIRA_DOMAIN }}
          jira-email: ${{ secrets.JIRA_EMAIL }}
          jira-api-token: ${{ secrets.JIRA_API_TOKEN }}
          action-type: ${{ github.event.inputs.action_type }}
          jira-project-key: 'PROJ'
          jira-issue-key: ${{ github.event.inputs.jira_issue_key }}
          github-issue-title: ${{ fromJson(steps.issue.outputs.result).title }}
          github-issue-body: ${{ fromJson(steps.issue.outputs.result).body }}
          github-issue-url: ${{ fromJson(steps.issue.outputs.result).html_url }}
```

## Input Parameters

### Required for all actions:
- `jira-domain`: Your Jira domain (e.g., `company.atlassian.net`)
- `jira-email`: Jira user email address
- `jira-api-token`: Jira API token
- `action-type`: Either `open_issue` or `close_issue`

### Required for `open_issue`:
- `jira-project-key`: Jira project key where the issue will be created
- `github-issue-title`: Title of the GitHub issue
- `github-issue-body`: Body content of the GitHub issue
- `github-issue-url`: URL of the GitHub issue

### Required for `close_issue`:
- `jira-issue-key`: Key of the Jira issue to close

### Optional parameters:
- `jira-issue-type`: Issue type for new Jira issues (default: `Bug`)
- `jira-closed-status-name`: Status name for closing issues (default: `Done`)

## Error Handling

The action includes comprehensive error handling:

- **Configuration errors**: Missing required environment variables
- **API errors**: Invalid credentials, network issues, malformed requests  
- **Validation errors**: Invalid action types, missing issue keys
- **Transition errors**: Unavailable status transitions with fallback to "Done"

All errors are logged with detailed messages to help with debugging.

## Development

### Local Testing

1. Clone the repository
2. Install dependencies: `pip install -r requirements.txt`
3. Set environment variables
4. Run: `python main.py`

### Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.