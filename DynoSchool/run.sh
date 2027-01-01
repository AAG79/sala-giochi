#!/bin/bash
# DynoSchool — launch script

echo "Avvio DynoSchool..."
echo "==================="

if ! command -v python3 &> /dev/null; then
    echo "Errore: Python 3 non trovato. Installa Python 3.7 o superiore."
    exit 1
fi

python3 -c "import pygame" 2>/dev/null
if [ $? -ne 0 ]; then
    echo "Pygame non trovato. Installazione dipendenze..."
    pip3 install -r requirements.txt
fi

cd "$(dirname "$0")"
python3 main.py

echo ""
echo "Grazie per aver giocato!"
