#!/usr/bin/env python3
"""Test script for new sound effects."""
import pygame
import sys
import os

# Add project root to path
sys.path.append(os.path.dirname(__file__))

from utils.sound_manager import SoundManager

pygame.init()
pygame.display.set_mode((400, 300))

print("=" * 60)
print("TRACTOR SIM - SOUND TEST")
print("=" * 60)

sound_manager = SoundManager()

sounds = [
    ('horn', 'Horn P1 (two-tone)'),
    ('horn2', 'Horn P2 (single tone) - NEW'),
    ('crash', 'Crash (both players)'),
    ('pickup', 'Pickup (both players)'),
    ('delivery', 'Delivery (both players)'),
    ('lights', 'Lights P1 (single click)'),
    ('lights2', 'Lights P2 (double click) - NEW'),
    ('reverse_beep', 'Reverse Beep P1 (three beeps)'),
    ('reverse_beep2', 'Reverse Beep P2 (continuous) - NEW'),
    ('turbo', 'Turbo P1 (rising)'),
    ('turbo2', 'Turbo P2 (descending) - NEW'),
    ('bell', 'Bell P1 (high chime)'),
    ('bell2', 'Bell P2 (low chime) - NEW'),
    ('radio', 'Radio P1 (static sweep)'),
    ('radio2', 'Radio P2 (digital beep) - NEW'),
    ('wiper', 'Wiper P1 (slow swish)'),
    ('wiper2', 'Wiper P2 (fast swish) - NEW'),
]

print("\nTesting all sounds:")
print("-" * 60)

for sound_name, description in sounds:
    print(f"Playing: {description}")
    sound_manager.play_sound(sound_name)
    pygame.time.wait(800)  # Wait between sounds

print("\n" + "=" * 60)
print("✅ SOUND TEST COMPLETE!")
print("=" * 60)
print("\nPlayer 1 (Green Tractor) controls:")
print("  Button 1 / H key  : Horn (two-tone)")
print("  Button 2 / L key  : Lights (single click)")
print("  Button 3 / B key  : Reverse beep (three beeps)")
print("  Button 4 / T key  : Turbo boost (rising)")
print("  Button 5 / N key  : Bell (high chime)")
print("  Button 6 / I key  : Radio (static sweep)")
print("  Button 7 / P key  : Windshield wiper (slow)")
print("\nPlayer 2 (Blue Tractor) controls:")
print("  Button 1         : Horn (single tone)")
print("  Button 2         : Lights (double click)")
print("  Button 3         : Reverse beep (continuous)")
print("  Button 4         : Turbo boost (descending)")
print("  Button 5         : Bell (low chime)")
print("  Button 6         : Radio (digital beep)")
print("  Button 7         : Wiper (fast)")
print("\nVibration: Controllers will rumble when hitting obstacles!")
print()

pygame.quit()
