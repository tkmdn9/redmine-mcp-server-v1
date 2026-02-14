#!/bin/bash

# Redmine AI Agent Setup Script for Linux
set -e

# Work from the project root regardless of where script is called
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
cd "$SCRIPT_DIR/.."

# Colors for output
GREEN='\033[0;32m'
BLUE='\033[0;34m'
NC='\033[0m'

echo -e "${BLUE}=== Redmine AI Agent Setup (Linux) ===${NC}"

# 1. Check Python version
echo -e "${BLUE}Checking Python version...${NC}"
if ! command -v python3 &> /dev/null; then
    echo "Error: python3 is not installed. Please install it (e.g., 'sudo apt install python3-venv')."
    exit 1
fi

# 2. Create Virtual Environment
if [ ! -d "venv" ]; then
    echo -e "${BLUE}Creating virtual environment...${NC}"
    python3 -m venv venv
else
    echo -e "${GREEN}Virtual environment already exists.${NC}"
fi

# 3. Install Dependencies
echo -e "${BLUE}Installing dependencies...${NC}"
./venv/bin/pip install --upgrade pip
./venv/bin/pip install -e .

# 4. Setup Environment File
if [ ! -f ".env" ]; then
    echo -e "${BLUE}Creating .env from .env.example...${NC}"
    cp .env.example .env
    echo -e "${GREEN}Created .env file. Please edit it with your API keys before running the app.${NC}"
else
    echo -e "${GREEN}.env file already exists.${NC}"
fi

# 5. Start VectorDB (Docker)
echo -e "${BLUE}Starting VectorDB (Qdrant) via Docker...${NC}"

# Check for docker compose or docker-compose
if command -v docker-compose &> /dev/null; then
    DOCKER_CMD="docker-compose"
elif docker compose version &> /dev/null; then
    DOCKER_CMD="docker compose"
else
    echo "Error: Neither 'docker-compose' nor 'docker compose' found. Please install Docker Compose."
    exit 1
fi

$DOCKER_CMD up -d

# 6. Start the Web UI
echo -e "${BLUE}Starting Redmine AI Agent Web UI...${NC}"
echo -e "${GREEN}Access the app at: http://localhost:8000${NC}"
echo -e "Press Ctrl+C to stop the server."

./venv/bin/python app.py
