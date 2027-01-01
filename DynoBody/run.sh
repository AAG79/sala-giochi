#!/bin/bash
# DynoBody — launch script
cd "$(dirname "$0")"

python3 -c "import pygame, numpy, cv2" 2>/dev/null
if [ $? -ne 0 ]; then
    echo "Dipendenze mancanti. Installazione..."
    pip3 install --break-system-packages -r requirements.txt
fi

python3 main.py "$@"
