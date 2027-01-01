"""Pygame procedural graphics, following DynoBody's renderer style."""

import math
import pygame

from game.site import (BOTTOM, DEPOT, DESTINATION, HAZARDS, LEFT, RIGHT, TOP,
                       ROCK_RADIUS)
from utils.config import HEIGHT, WIDTH

WHITE = (247, 247, 235)
GOLD = (255, 215, 83)
DARK = (39, 43, 42)
_fonts = {}


def font(size, bold=True):
    key = (size, bold)
    if key not in _fonts:
        _fonts[key] = pygame.font.SysFont("dejavusans,arial", size, bold=bold)
    return _fonts[key]


def clear_fonts():
    _fonts.clear()


def text(screen, message, size, color, x, y, centered=False):
    image = font(size).render(message, True, color)
    rect = image.get_rect(center=(x, y)) if centered else image.get_rect(topleft=(x, y))
    screen.blit(image, rect)


def background(screen):
    screen.fill((98, 153, 170))
    pygame.draw.rect(screen, (101, 151, 92), (0, 98, WIDTH, HEIGHT - 98))
    pygame.draw.rect(screen, (174, 136, 88), (LEFT, TOP, RIGHT - LEFT, BOTTOM - TOP), border_radius=18)
    pygame.draw.rect(screen, (116, 87, 60), (LEFT, TOP, RIGHT - LEFT, BOTTOM - TOP), 4, border_radius=18)
    for i in range(28):
        x = LEFT + 18 + (i * 197) % (RIGHT - LEFT - 36)
        y = TOP + 18 + (i * 79) % (BOTTOM - TOP - 36)
        pygame.draw.line(screen, (157, 121, 77), (x, y), (x + 14, y + 3), 2)


def zone(screen, position, label, color):
    x, y = position
    pygame.draw.circle(screen, color, position, 58, 4)
    pygame.draw.circle(screen, color, position, 48, 1)
    text(screen, label, 15, WHITE, x, y - 4, centered=True)


def vehicle(screen, game):
    surf = pygame.Surface((86, 66), pygame.SRCALPHA)
    # Vehicle points right before rotation; based on Tractor Sim's primitive vehicle drawing.
    pygame.draw.ellipse(surf, (43, 47, 42), (10, 4, 53, 18))
    pygame.draw.ellipse(surf, (43, 47, 42), (10, 45, 53, 18))
    color = (248, 183, 41) if game.stage != "trasporto" else (227, 120, 45)
    pygame.draw.rect(surf, color, (9, 14, 58, 39), border_radius=7)
    pygame.draw.rect(surf, (113, 81, 33), (9, 14, 58, 39), 2, border_radius=7)
    pygame.draw.rect(surf, (125, 204, 214), (25, 19, 24, 29), border_radius=5)
    pygame.draw.circle(surf, (99, 196, 94), (37, 32), 9)
    pygame.draw.circle(surf, (250, 250, 230), (41, 28), 3)
    pygame.draw.circle(surf, DARK, (42, 28), 1)
    if game.stage == "scavo":
        pygame.draw.line(surf, (110, 75, 35), (62, 31), (76, 25), 6)
        pygame.draw.rect(surf, (235, 169, 35), (72, 21, 12, 19), border_radius=3)
    elif game.stage == "trasporto":
        pygame.draw.rect(surf, (141, 72, 32), (11, 20, 17, 26), border_radius=2)
    else:
        color = (220, 220, 200) if game.blade_down else (110, 110, 100)
        pygame.draw.rect(surf, color, (70, 9, 9, 48), border_radius=3)
    if game.carrying:
        pygame.draw.circle(surf, (103, 70, 41), (16, 33), 10)
    angle = -math.degrees(math.atan2(game.facing[1], game.facing[0]))
    rotated = pygame.transform.rotate(surf, angle)
    screen.blit(rotated, rotated.get_rect(center=(int(game.x), int(game.y))))


def draw_site(screen, game, best):
    background(screen)
    if game.stage in ("scavo", "trasporto"):
        zone(screen, DESTINATION, "CONSEGNA", (110, 232, 147))
        if game.stage == "trasporto":
            zone(screen, DEPOT, "CARICO", (110, 200, 245))
        for hx, hy, radius in HAZARDS[:game.round + 1]:
            pygame.draw.circle(screen, (87, 82, 78), (hx, hy), radius)
            pygame.draw.circle(screen, (153, 145, 128), (hx - 6, hy - 6), radius // 3)
        for x, y in game.piles if game.stage == "scavo" else []:
            pygame.draw.ellipse(screen, (112, 71, 39), (x - 24, y - 15, 48, 30))
            pygame.draw.ellipse(screen, (145, 99, 52), (x - 17, y - 12, 28, 12))
    else:
        zone(screen, DESTINATION, "DEPOSITO", (110, 232, 147))
        for rock in game.rocks:
            if not rock["done"]:
                pos = (int(rock["x"]), int(rock["y"]))
                pygame.draw.circle(screen, (80, 83, 87), pos, ROCK_RADIUS)
                pygame.draw.circle(screen, (158, 158, 150), (pos[0] - 5, pos[1] - 5), 6)
    vehicle(screen, game)
    pygame.draw.rect(screen, (34, 50, 50), (0, 0, WIDTH, 105))
    text(screen, f"GIRO {game.round}/3  |  {game.title.upper()}", 23, GOLD, 20, 10)
    text(screen, f"Obiettivo {game.completed}/{game.goal}", 20, WHITE, 20, 48)
    text(screen, f"Tempo {math.ceil(game.time_left)}s", 20,
         (255, 110, 100) if game.time_left < 15 else WHITE, 270, 48)
    text(screen, f"Punti {game.score}   Record {max(best, game.score)}", 20, WHITE, 490, 48)
    if game.message_time > 0:
        text(screen, game.message, 20, WHITE, WIDTH // 2, 119, centered=True)
    else:
        hint = ("A: scava  B: consegna" if game.stage == "scavo" else
                "A: carica  B: consegna" if game.stage == "trasporto" else
                "A: alza/abbassa lama  B: riposiziona masso")
        text(screen, hint, 18, WHITE, WIDTH // 2, 119, centered=True)
    text(screen, "P / START: pausa    ESC / BACK: menu", 15, WHITE, 17, HEIGHT - 26)


def overlay(screen, title, lines):
    shade = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    shade.fill((0, 0, 0, 190))
    screen.blit(shade, (0, 0))
    text(screen, title, 42, GOLD, WIDTH // 2, 155, centered=True)
    for index, line in enumerate(lines):
        text(screen, line, 22, WHITE, WIDTH // 2, 220 + index * 36, centered=True)


def draw_menu(screen, best, connected):
    background(screen)
    overlay(screen, "DYNOESCAVATORS", [
        "Tre mezzi, tre prove, tre giri di cantiere!",
        "A / INVIO: inizia     B / T: test joypad",
        "Levetta o D-Pad / WASD o frecce: muovi",
        "A / SPAZIO: azione     B / E: azione secondaria",
        f"Record: {best}   |   " + ("Joypad collegato" if connected else "Tastiera attiva"),
    ])


def draw_intro(screen, game):
    descriptions = {
        "scavo": ["Avvicinati ai cumuli e premi A per scavare.",
                  "Porta il carico al cerchio verde e premi B.",
                  "Evita gli ostacoli: ogni urto costa 3 secondi."],
        "trasporto": ["Premi A nella zona azzurra per caricare.",
                      "Raggiungi il cerchio verde e premi B per consegnare.",
                      "Evita gli ostacoli: ogni urto costa 3 secondi."],
        "spianamento": ["Spingi i massi nel cerchio verde con la lama abbassata.",
                        "A alza o abbassa la lama; B riposiziona il masso piu vicino.",
                        "Non rimanere tra il masso e il bordo!"],
    }
    overlay(screen, f"GIRO {game.round}: {game.title.upper()}",
            descriptions[game.stage] + [f"Obiettivo: {game.goal} consegne",
                                        "A / INVIO: inizia la prova"])


def draw_test(screen, joystick, axes, hat, buttons):
    background(screen)
    name = joystick.get_name() if joystick else "Nessun joypad rilevato: tastiera attiva"
    overlay(screen, "TEST JOYPAD", [
        name[:55],
        f"Levetta: ({axes[0]:+.2f}, {axes[1]:+.2f})    D-Pad: {hat}",
        "Pulsanti premuti: " + (", ".join(map(str, buttons)) if buttons else "-"),
        "A = pulsante 0    B = pulsante 1",
        "BACK / T / ESC: torna al menu",
    ])
