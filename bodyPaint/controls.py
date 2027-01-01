"""Hot-pluggable joypad input adapted from Sala giochi and fishGame."""

import logging

import pygame

LOG = logging.getLogger("bodyPaint")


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
                if pad.get_numbuttons() >= 2 and (pad.get_numaxes() >= 2 or pad.get_numhats()):
                    devices[pad.get_instance_id()] = pad
            except pygame.error as exc:
                LOG.warning("Impossibile inizializzare il joypad %d: %s", index, exc)
        self.devices = devices

    def handle(self, event):
        if event.type in (pygame.JOYDEVICEADDED, pygame.JOYDEVICEREMOVED):
            self.refresh()
        elif event.type == pygame.JOYBUTTONDOWN and event.instance_id in self.devices:
            return {0: "pause", 1: "back", 2: "next", 3: "clear",
                    4: "previous", 5: "next", 6: "back", 7: "help",
                    8: "surprise", 9: "retry"}.get(event.button)
        elif event.type == pygame.JOYHATMOTION and event.instance_id in self.devices:
            if event.value[0]:
                return "next" if event.value[0] > 0 else "previous"
        elif event.type == pygame.KEYDOWN:
            return {
                pygame.K_SPACE: "pause", pygame.K_RETURN: "pause", pygame.K_KP_ENTER: "pause",
                pygame.K_ESCAPE: "back", pygame.K_e: "next", pygame.K_RIGHT: "next",
                pygame.K_LEFT: "previous", pygame.K_c: "clear", pygame.K_h: "help",
                pygame.K_r: "retry", pygame.K_F11: "fullscreen",
                pygame.K_s: "surprise",
                pygame.K_1: "effect:0", pygame.K_2: "effect:1", pygame.K_3: "effect:2",
                pygame.K_4: "effect:3", pygame.K_5: "effect:4", pygame.K_6: "effect:5",
                pygame.K_7: "effect:6", pygame.K_8: "effect:7", pygame.K_9: "effect:8",
                pygame.K_0: "effect:9", pygame.K_MINUS: "effect:10",
            }.get(event.key)
        return None
