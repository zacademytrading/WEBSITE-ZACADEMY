#!/bin/bash

# Setup script untuk ZAcademy AI - Local Development

echo "🤖 ZAcademy AI - Setup Script"
echo "================================"

# Colors
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Check Python
echo -e "${YELLOW}Checking Python installation...${NC}"
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 tidak terinstall"
    exit 1
fi
echo -e "${GREEN}✓ Python terinstall${NC}"

# Check Node
echo -e "${YELLOW}Checking Node.js installation...${NC}"
if ! command -v node &> /dev/null; then
    echo "❌ Node.js tidak terinstall"
    exit 1
fi
echo -e "${GREEN}✓ Node.js terinstall${NC}"

# Setup Backend
echo -e "\n${YELLOW}Setting up Backend...${NC}"
cd backend

# Create virtual environment
echo "Creating virtual environment..."
python3 -m venv venv
source venv/bin/activate

# Install dependencies
echo "Installing Python dependencies..."
pip install --upgrade pip
pip install -r requirements.txt

# Create .env
if [ ! -f .env ]; then
    echo "Creating .env file..."
    cp /dev/null .env
    echo 'DATABASE_URL=sqlite:///./zacademy.db' >> .env
    echo 'TWELVE_DATA_KEYS=["your_api_key_1","your_api_key_2"]' >> .env
    echo 'SYMBOL=XAU/USD' >> .env
    echo 'SECRET_KEY=your-secret-key-change-this' >> .env
    echo 'DEBUG=True' >> .env
    echo -e "${GREEN}✓ .env created (please update with your API keys)${NC}"
fi

# Initialize database
echo "Initializing database..."
python -c "from app.core.database import init_db; init_db()"
echo -e "${GREEN}✓ Database initialized${NC}"

cd ..

# Setup Frontend
echo -e "\n${YELLOW}Setting up Frontend...${NC}"
cd frontend

# Create .env
if [ ! -f .env ]; then
    echo "Creating .env file..."
    cp /dev/null .env
    echo 'REACT_APP_API_URL=http://localhost:8000/api' >> .env
    echo 'REACT_APP_WS_PORT=8000' >> .env
    echo -e "${GREEN}✓ .env created${NC}"
fi

# Install dependencies
echo "Installing Node dependencies..."
npm install

cd ..

echo -e "\n${GREEN}================================${NC}"
echo -e "${GREEN}✓ Setup completed successfully!${NC}"
echo -e "${GREEN}================================${NC}"

echo -e "\n${YELLOW}Next steps:${NC}"
echo "1. Update backend/.env dengan Twelve Data API keys"
echo "2. Terminal 1 (Backend):"
echo "   cd backend && source venv/bin/activate && python -m uvicorn app.main:app --reload"
echo "3. Terminal 2 (Frontend):"
echo "   cd frontend && npm run dev"
echo -e "\n${YELLOW}URLs:${NC}"
echo "Frontend: http://localhost:3000"
echo "Backend:  http://localhost:8000"
echo "API Docs: http://localhost:8000/docs"
