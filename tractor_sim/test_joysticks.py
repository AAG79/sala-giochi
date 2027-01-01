"""Test script to check joystick detection and input."""
import pygame
import time
import sys

pygame.init()
pygame.joystick.init()

joystick_count = pygame.joystick.get_count()
print(f"Number of joysticks detected: {joystick_count}")

if joystick_count == 0:
    print("No joysticks found!")
    sys.exit()

joysticks = []
for i in range(joystick_count):
    joystick = pygame.joystick.Joystick(i)
    joystick.init()
    joysticks.append(joystick)
    print(f"Joystick {i}: {joystick.get_name()}")
    print(f"  Axes: {joystick.get_numaxes()}")
    print(f"  Buttons: {joystick.get_numbuttons()}")

print("\nPress Ctrl+C to exit")
print("Move sticks and press buttons to test input...")

try:
    while True:
        pygame.event.pump()
        
        output = []
        for i, joystick in enumerate(joysticks):
            # Read axes
            axes_str = []
            for axis in range(min(4, joystick.get_numaxes())):
                val = joystick.get_axis(axis)
                if abs(val) > 0.1:  # Only show active axes
                    axes_str.append(f"A{axis}:{val:.2f}")
            
            # Read buttons
            buttons_str = []
            for btn in range(min(16, joystick.get_numbuttons())):
                if joystick.get_button(btn):
                    buttons_str.append(f"B{btn}")
            
            status = f"J{i}: "
            if axes_str:
                status += " ".join(axes_str) + " "
            if buttons_str:
                status += " ".join(buttons_str)
            
            if axes_str or buttons_str:
                output.append(status)
        
        if output:
            print(" | ".join(output))
            
        time.sleep(0.1)

except KeyboardInterrupt:
    print("\nExiting...")
    pygame.quit()
