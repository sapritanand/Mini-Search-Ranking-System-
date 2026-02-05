#!/bin/bash
# Quick Setup Script for Mini Search/Ranking System

echo "================================"
echo "Mini Search/Ranking System Setup"
echo "================================"
echo ""

# Check Python version
python_version=$(python3 --version 2>&1 | awk '{print $2}')
echo "✓ Python version: $python_version"

# Create virtual environment
echo ""
echo "Creating virtual environment..."
python3 -m venv venv

# Activate virtual environment
echo "Activating virtual environment..."
if [[ "$OSTYPE" == "msys" || "$OSTYPE" == "win32" ]]; then
    source venv/Scripts/activate
else
    source venv/bin/activate
fi

# Install dependencies
echo ""
echo "Installing dependencies..."
pip install --upgrade pip
pip install -r requirements.txt

echo ""
echo "================================"
echo "Setup Complete!"
echo "================================"
echo ""
echo "Next steps:"
echo ""
echo "1. Activate virtual environment:"
echo "   source venv/bin/activate  # Linux/Mac"
echo "   venv\\Scripts\\activate     # Windows"
echo ""
echo "2. Run the complete pipeline:"
echo "   python main.py"
echo ""
echo "3. Or run individual steps:"
echo "   python main.py --step 1  # Generate data"
echo "   python main.py --step 2  # Train ranker"
echo "   python main.py --step 3  # Offline eval"
echo "   python main.py --step 4  # Online simulation"
echo "   python main.py --step 5  # Benchmarks"
echo ""
echo "4. Start API server (for step 5):"
echo "   uvicorn serving.api:app --host 0.0.0.0 --port 8000"
echo ""
echo "See README.md for detailed documentation."
echo ""
