#!/bin/bash

# Redmine AI Agent Cleanup Script for macOS
set -e

# Work from the project root regardless of where script is called
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
cd "$SCRIPT_DIR/.."

# Colors for output
RED='\033[0;31m'
NC='\033[0m'

echo -e "${RED}=== Redmine AI Agent Cleanup (macOS) ===${NC}"

# 1. Stop Web Server (Port 8000)
echo "Stopping Web Server on port 8000..."
PID=$(lsof -t -i:8000)
if [ -n "$PID" ]; then
    kill -9 $PID
    echo "Server process (PID: $PID) terminated."
else
    echo "No server process found on port 8000."
fi

# 2. Stop VectorDB (Docker)
echo "Stopping Docker containers..."
docker-compose down

# 3. Remove Virtual Environment
if [ -d "venv" ]; then
    echo "Removing virtual environment (venv)..."
    rm -rf venv
else
    echo "No virtual environment found."
fi

echo -e "${RED}Cleanup complete. Environment is now clean.${NC}"
