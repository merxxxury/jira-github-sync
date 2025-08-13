FROM python:3.11-slim

LABEL "com.github.actions.name"="Jira GitHub Sync"
LABEL "com.github.actions.description"="Synchronize GitHub issues with Jira"
LABEL "com.github.actions.icon"="link-2"
LABEL "com.github.actions.color"="blue"

# Install dependencies
COPY requirements.txt /requirements.txt
RUN pip install --no-cache-dir -r /requirements.txt

# Copy source code
COPY . /app
WORKDIR /app

# Make the script executable
RUN chmod +x main.py

# Run the action
ENTRYPOINT ["python", "/app/main.py"]