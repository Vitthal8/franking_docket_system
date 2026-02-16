#!/bin/bash
# Installation Script for India Post Franking Docket System (Linux/Mac)

echo "================================================================================"
echo "India Post Franking Docket Management System - Installation"
echo "================================================================================"
echo ""

# Check Python installation
echo "Checking Python installation..."
if ! command -v python3 &> /dev/null; then
    echo "ERROR: Python 3 is not installed"
    echo "Please install Python 3.8 or higher"
    exit 1
fi

python3 --version
echo ""

# Create virtual environment
echo "Creating virtual environment..."
if [ ! -d "venv" ]; then
    python3 -m venv venv
    echo "Virtual environment created."
else
    echo "Virtual environment already exists."
fi
echo ""

# Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate
echo ""

# Upgrade pip
echo "Upgrading pip..."
pip install --upgrade pip
echo ""

# Install dependencies
echo "Installing dependencies..."
pip install -r requirements.txt
if [ $? -ne 0 ]; then
    echo "ERROR: Failed to install dependencies"
    exit 1
fi
echo ""

# Create necessary directories
echo "Creating directories..."
mkdir -p database reports backups exports
echo "Directories created."
echo ""

# Generate sample data (optional)
read -p "Generate sample data? (y/n): " GENERATE_SAMPLE
if [ "$GENERATE_SAMPLE" = "y" ] || [ "$GENERATE_SAMPLE" = "Y" ]; then
    echo "Generating sample data..."
    python create_sample_data.py
    echo ""
fi

# Make scripts executable
chmod +x run.sh
chmod +x install.sh

# Installation complete
echo "================================================================================"
echo "Installation Complete!"
echo "================================================================================"
echo ""
echo "To run the application:"
echo "  1. Activate virtual environment: source venv/bin/activate"
echo "  2. Run: python main.py"
echo ""
echo "Or use the provided run.sh script: ./run.sh"
echo ""
