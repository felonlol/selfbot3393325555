#!/bin/bash

echo "Discord Bot - Installation Script"
echo "=========================================="

echo ""
echo "Installing Python dependencies..."
python3 -m pip install --upgrade pip

echo ""
echo "Creating necessary directories..."
mkdir -p data
mkdir -p config

echo ""
echo "Setting up permissions..."
chmod +x main.py

echo ""
echo "Installation complete!"
echo ""
echo "To run the application:"
echo "python3 main.py"
echo ""
