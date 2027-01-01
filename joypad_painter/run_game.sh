#!/bin/bash

echo "🎨 Starting Joypad Painter..."
echo ""

# Check if pygame is installed
if ! python3 -c "import pygame" 2>/dev/null; then
    echo "Installing dependencies..."
    pip install -r requirements.txt
fi

# Run the game
python3 main.py

