#!/bin/bash
# Run script for Alphabet Dino Adventure

echo "Starting Alphabet Dino Adventure..."
echo "===================================="

# Check if Python 3 is installed
if ! command -v python3 &> /dev/null
then
    echo "Error: Python 3 is not installed"
    echo "Please install Python 3.7 or higher"
    exit 1
fi

# Check if pygame is installed
python3 -c "import pygame" 2>/dev/null
if [ $? -ne 0 ]; then
    echo "Pygame not found. Installing dependencies..."
    pip3 install -r requirements.txt
fi

# Run the game
python3 main.py

echo ""
echo "Thanks for playing!"
