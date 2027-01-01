"""Joypad detection and repeat timing adapted from Sala giochi."""

import logging

import pygame

LOG = logging.getLogger("fishGame")


class Navigation:
    def __init__(self):
        self.previous = (0, 0)
        self.next_repeat = 0.0

    def step(self, direction, now):
        if direction == (0, 0):
            self.previous = direction
            return (0, 0)
        if direction != self.previous:
            self.previous = direction
            self.next_repeat = now + 0.30
            return direction
        if now >= self.next_repeat:
            self.next_repeat = now + 0.12
            return direction
        return (0, 0)


class Controls:
    def __init__(self):
        pygame.joystick.init()
        self.devices = {}
        self.navigation = Navigation()
        self.refresh()

    def refresh(self):
        devices = {}
        for index in range(pygame.joystick.get_count()):
            try:
                pad = pygame.joystick.Joystick(index)
                pad.init()
                if pad.get_numbuttons() and (pad.get_numaxes() >= 2 or pad.get_numhats()):
                    devices[pad.get_instance_id()] = pad
            except pygame.error as exc:
                LOG.warning("Impossibile inizializzare il joypad %d: %s", index, exc)
        self.devices = devices
        self.navigation = Navigation()

    def handle(self, event):
        if event.type in (pygame.JOYDEVICEADDED, pygame.JOYDEVICEREMOVED):
            self.refresh()
        elif event.type == pygame.JOYBUTTONDOWN and event.instance_id in self.devices:
            return {0: "accept", 1: "back", 2: "shop", 3: "hint",
                    4: "previous_page", 5: "next_page",
                    6: "back", 7: "play"}.get(event.button)
        elif event.type == pygame.KEYDOWN:
            return {
                pygame.K_RETURN: "accept", pygame.K_KP_ENTER: "accept",
                pygame.K_SPACE: "accept", pygame.K_ESCAPE: "back",
                pygame.K_TAB: "shop", pygame.K_h: "hint", pygame.K_p: "play",
                pygame.K_m: "mute", pygame.K_F11: "fullscreen",
                pygame.K_PAGEUP: "previous_page", pygame.K_PAGEDOWN: "next_page",
            }.get(event.key)
        return None

    def direction(self, now):
        keys = pygame.key.get_pressed()
        x = int(keys[pygame.K_RIGHT] or keys[pygame.K_d]) - int(keys[pygame.K_LEFT] or keys[pygame.K_a])
        y = int(keys[pygame.K_DOWN] or keys[pygame.K_s]) - int(keys[pygame.K_UP] or keys[pygame.K_w])
        for pad in list(self.devices.values()):
            if x or y:
                break
            try:
                hx, hy = pad.get_hat(0) if pad.get_numhats() else (0, 0)
                if hx or hy:
                    x, y = hx, -hy
                elif pad.get_numaxes() >= 2:
                    ax, ay = pad.get_axis(0), pad.get_axis(1)
                    if max(abs(ax), abs(ay)) > 0.5:
                        if abs(ax) >= abs(ay):
                            x = 1 if ax > 0 else -1
                        else:
                            y = 1 if ay > 0 else -1
            except pygame.error as exc:
                LOG.warning("Joypad disconnesso durante la lettura: %s", exc)
                self.refresh()
        return self.navigation.step((x, 0) if x else (0, y), now)
