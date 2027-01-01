"""Joypad-only hotplug and analog movement, adapted from fishGame."""

import logging
import math

import pygame

LOG = logging.getLogger("Acquarium")


class Controls:
    def __init__(self):
        pygame.joystick.init()
        self.devices = {}
        self.refresh()

    def refresh(self):
        devices = {}
        for index in range(pygame.joystick.get_count()):
            try:
                pad = pygame.joystick.Joystick(index)
                pad.init()
                if pad.get_numbuttons() >= 4 and (pad.get_numaxes() >= 2 or pad.get_numhats()):
                    devices[pad.get_instance_id()] = pad
            except pygame.error as exc:
                LOG.warning("Impossibile inizializzare il joypad %d: %s", index, exc)
        self.devices = devices

    def handle(self, event):
        if event.type in (pygame.JOYDEVICEADDED, pygame.JOYDEVICEREMOVED):
            self.refresh()
        elif event.type == pygame.JOYBUTTONDOWN and event.instance_id in self.devices:
            return {0: "accept", 1: "back", 2: "audio", 3: "help",
                    6: "back", 7: "pause"}.get(event.button)
        return None

    def direction(self):
        for pad in list(self.devices.values()):
            try:
                x, y = pad.get_hat(0) if pad.get_numhats() else (0, 0)
                if x or y:
                    length = math.hypot(x, y)
                    return x / length, -y / length
                if pad.get_numaxes() >= 2:
                    x, y = pad.get_axis(0), pad.get_axis(1)
                    length = math.hypot(x, y)
                    if length > 0.18:
                        strength = min(1, (length - 0.18) / 0.82)
                        return x / length * strength, y / length * strength
            except pygame.error as exc:
                LOG.warning("Joypad disconnesso durante la lettura: %s", exc)
                self.refresh()
        return 0.0, 0.0
