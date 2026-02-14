#!/bin/bash

# Redmine AI Agent Cleanup Script for Linux
set -e

# Work from the project root regardless of where script is called
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
cd "$SCRIPT_DIR/.."

# Colors for output
RED='\033[0;31m'
NC='\033[0m'

echo -e "${RED}=== Redmine AI Agent Cleanup (Linux) ===${NC}"

# 1. Stop Web Server (Port 8000)
echo "Stopping Web Server on port 8000..."
# Using ss and awk to find PID on Linux
PID=$(ss -lptn 'sport = :8000' | grep -o 'pid=[0-9]*' | cut -d= -f2)
if [ -n "$PID" ]; then
    kill -9 $PID
    echo "Server process (PID: $PID) terminated."
else
    echo "No server process found on port 8000."
fi

# 2. Stop VectorDB (Docker)
echo "Stopping Docker containers..."
if command -v docker-compose &> /dev/null; then
    docker-compose down
elif docker compose version &> /dev/null; then
    docker compose down
fi

# 3. Remove Virtual Environment
if [ -d "venv" ]; then
    echo "Removing virtual environment (venv)..."
    rm -rf venv
else
    echo "No virtual environment found."
fi

echo -e "${RED}Cleanup complete. Environment is now clean.${NC}"
