#!/bin/bash

# Legal Contract Analyzer - Setup Script

echo "=================================="
echo "Legal Contract Analyzer Setup"
echo "=================================="
echo ""

# Check for Docker
if ! command -v docker &> /dev/null; then
    echo "❌ Docker is not installed. Please install Docker first."
    echo "Visit: https://docs.docker.com/get-docker/"
    exit 1
fi

if ! command -v docker-compose &> /dev/null; then
    echo "❌ Docker Compose is not installed. Please install Docker Compose first."
    echo "Visit: https://docs.docker.com/compose/install/"
    exit 1
fi

echo "✅ Docker and Docker Compose are installed"
echo ""

# Create environment files
echo "Creating environment files..."

if [ ! -f backend/.env ]; then
    cp backend/.env.example backend/.env
    echo "✅ Created backend/.env"
else
    echo "⚠️  backend/.env already exists, skipping..."
fi

if [ ! -f frontend/.env ]; then
    cp frontend/.env.example frontend/.env
    echo "✅ Created frontend/.env"
else
    echo "⚠️  frontend/.env already exists, skipping..."
fi

echo ""

# Generate secret key
echo "Generating secret key..."
SECRET_KEY=$(openssl rand -hex 32 2>/dev/null || python3 -c "import secrets; print(secrets.token_hex(32))")
sed -i.bak "s/your-secret-key-change-in-production/$SECRET_KEY/g" backend/.env
rm -f backend/.env.bak
echo "✅ Secret key generated"
echo ""

# Prompt for API keys
echo "Optional: Configure API keys for AI recommendations"
echo "You can skip this and add them later in backend/.env"
echo ""

read -p "Enter OpenAI API Key (or press Enter to skip): " OPENAI_KEY
if [ ! -z "$OPENAI_KEY" ]; then
    sed -i.bak "s/OPENAI_API_KEY=.*/OPENAI_API_KEY=$OPENAI_KEY/g" backend/.env
    rm -f backend/.env.bak
    echo "✅ OpenAI API key configured"
fi

read -p "Enter Anthropic API Key (or press Enter to skip): " ANTHROPIC_KEY
if [ ! -z "$ANTHROPIC_KEY" ]; then
    sed -i.bak "s/ANTHROPIC_API_KEY=.*/ANTHROPIC_API_KEY=$ANTHROPIC_KEY/g" backend/.env
    rm -f backend/.env.bak
    echo "✅ Anthropic API key configured"
fi

echo ""
echo "=================================="
echo "Setup Complete!"
echo "=================================="
echo ""
echo "Next steps:"
echo "1. Review and customize backend/.env if needed"
echo "2. Start the application:"
echo "   docker-compose up -d"
echo ""
echo "3. Access the application:"
echo "   - Frontend: http://localhost:3000"
echo "   - Backend API: http://localhost:8000"
echo "   - API Docs: http://localhost:8000/docs"
echo ""
echo "4. Monitor logs:"
echo "   docker-compose logs -f"
echo ""
echo "For more information, see README.md and DEPLOYMENT.md"
echo ""
