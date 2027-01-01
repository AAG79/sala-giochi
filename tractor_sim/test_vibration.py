#!/usr/bin/env python3
"""Test script for joypad vibration/rumble."""
import pygame
import sys
import os
import time

# Add project root to path
sys.path.append(os.path.dirname(__file__))

from utils.input_manager import InputManager

pygame.init()
pygame.display.set_mode((400, 300))

print("=" * 60)
print("TRACTOR SIM - VIBRATION TEST")
print("=" * 60)

input_manager = InputManager()

if len(input_manager.joysticks) == 0:
    print("\n❌ No joysticks detected!")
    print("Vibration requires a connected controller.")
    pygame.quit()
    sys.exit(1)

print(f"\n✓ Found {len(input_manager.joysticks)} joystick(s)")

for i, joy in enumerate(input_manager.joysticks):
    print(f"\nJoystick {i}: {joy.get_name()}")
    
    # Check if rumble is supported
    has_rumble = hasattr(joy, 'rumble')
    print(f"  Rumble support: {'✓ YES' if has_rumble else '✗ NO'}")
    
    if has_rumble:
        print(f"\n  Testing vibration on Joystick {i}...")
        
        # Test 1: Light vibration
        print("    1. Light vibration (0.3 strength, 300ms)")
        input_manager.rumble(joypad_id=i, low_frequency=0.3, high_frequency=0.3, duration=300)
        time.sleep(0.5)
        
        # Test 2: Medium vibration
        print("    2. Medium vibration (0.5 strength, 400ms)")
        input_manager.rumble(joypad_id=i, low_frequency=0.5, high_frequency=0.5, duration=400)
        time.sleep(0.6)
        
        # Test 3: Strong vibration (crash simulation)
        print("    3. Strong vibration - CRASH! (0.7/0.9 strength, 400ms)")
        input_manager.rumble(joypad_id=i, low_frequency=0.7, high_frequency=0.9, duration=400)
        time.sleep(0.6)
        
        # Test 4: Pattern - low frequency only
        print("    4. Low frequency rumble (0.8/0.0, 300ms)")
        input_manager.rumble(joypad_id=i, low_frequency=0.8, high_frequency=0.0, duration=300)
        time.sleep(0.5)
        
        # Test 5: Pattern - high frequency only
        print("    5. High frequency rumble (0.0/0.8, 300ms)")
        input_manager.rumble(joypad_id=i, low_frequency=0.0, high_frequency=0.8, duration=300)
        time.sleep(0.5)
        
        print(f"  ✓ Vibration test complete for Joystick {i}")

print("\n" + "=" * 60)
print("✅ VIBRATION TEST COMPLETE!")
print("=" * 60)
print("\nIn-game usage:")
print("  • Controllers will vibrate when tractors hit obstacles")
print("  • Vibration strength: 0.7 (low freq) / 0.9 (high freq)")
print("  • Duration: 400ms per crash")
print("  • Each player's controller vibrates independently")
print()

pygame.quit()
