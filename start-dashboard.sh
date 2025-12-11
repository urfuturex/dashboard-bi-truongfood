#!/bin/bash

# Quick Start Script for Real-time Odoo Dashboard
# This script helps you set up and run the dashboard with Odoo connection

echo "🚀 Starting Real-time Odoo Dashboard Setup..."
echo ""

# Colors
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m' # No Color

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo -e "${RED}❌ Python 3 is not installed${NC}"
    echo "Please install Python 3 first: https://www.python.org/downloads/"
    exit 1
fi

echo -e "${GREEN}✅ Python 3 found${NC}"
python3 --version
echo ""

# Check if pip is installed
if ! command -v pip3 &> /dev/null; then
    echo -e "${RED}❌ pip3 is not installed${NC}"
    echo "Please install pip3 first"
    exit 1
fi

echo -e "${GREEN}✅ pip3 found${NC}"
echo ""

# Install Python dependencies
echo "📦 Installing Python dependencies..."
pip3 install psycopg2-binary flask flask-cors

if [ $? -eq 0 ]; then
    echo -e "${GREEN}✅ Dependencies installed successfully${NC}"
else
    echo -e "${RED}❌ Failed to install dependencies${NC}"
    exit 1
fi

echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""

# Check Docker containers
echo "🐳 Checking Docker containers..."
if ! command -v docker &> /dev/null; then
    echo -e "${YELLOW}⚠️  Docker not found. Make sure Odoo is running on Docker${NC}"
else
    echo -e "${GREEN}✅ Docker found${NC}"
    echo ""
    echo "Running containers:"
    docker ps --format "table {{.Names}}\t{{.Image}}\t{{.Ports}}" | grep -i -E "odoo|postgres|db"
fi

echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""

# Configuration
echo "⚙️  Configuration needed:"
echo ""
echo -e "${YELLOW}1. Edit odoo-api-server.py and update DB_CONFIG:${NC}"
echo "   - host: Your PostgreSQL host (usually 'localhost' or container IP)"
echo "   - port: PostgreSQL port (default: 5432)"
echo "   - database: Your Odoo database name"
echo "   - user: PostgreSQL username"
echo "   - password: PostgreSQL password"
echo ""

echo -e "${YELLOW}2. To find your database credentials:${NC}"
echo "   docker inspect <odoo_container_name> | grep -A 10 Env"
echo ""

echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""

# Ask if user wants to start the server
read -p "Do you want to start the API server now? (y/n) " -n 1 -r
echo ""

if [[ $REPLY =~ ^[Yy]$ ]]; then
    echo ""
    echo -e "${GREEN}🚀 Starting API server...${NC}"
    echo "The server will run on http://localhost:5000"
    echo ""
    echo -e "${YELLOW}💡 Tips:${NC}"
    echo "   - Open http://localhost/Truongfood-bi/Sales%20Analytics%20Dashboard.html in your browser"
    echo "   - Click 'Load from Odoo' button to fetch data"
    echo "   - Enable 'Auto-refresh' for real-time updates"
    echo "   - Press Ctrl+C to stop the server"
    echo ""
    echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
    echo ""
    
    python3 odoo-api-server.py
else
    echo ""
    echo -e "${YELLOW}To start the server manually, run:${NC}"
    echo "   python3 odoo-api-server.py"
    echo ""
    echo -e "${YELLOW}For detailed instructions, see:${NC}"
    echo "   REALTIME_SETUP.md"
    echo ""
fi
