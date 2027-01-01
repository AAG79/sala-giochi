import pygame
import random
from game.levels.base_level import BaseLevel
from utils.config import (
    TILE_SIZE, GAME_AREA_TOP, WIDTH, HEIGHT, UI_HEIGHT,
    C_BLACK, C_WHITE, C_GOLD,
)
from utils.effects import ParticleSystem

# Word pool: (display_word, hint_label)
WORDS = [
    ("SOLE",     "SOLE"),
    ("LUNA",     "LUNA"),
    ("GATTO",    "GATTO"),
    ("CANE",     "CANE"),
    ("MELA",     "MELA"),
    ("CASA",     "CASA"),
    ("LIBRO",    "LIBRO"),
    ("FIORE",    "FIORE"),
    ("TRENO",    "TRENO"),
    ("ISOLA",    "ISOLA"),
    ("DINO",     "DINO"),
    ("LEONE",    "LEONE"),
    ("ORSO",     "ORSO"),
    ("AMICO",    "AMICO"),
    ("PIRATA",   "PIRATA"),
    ("REGALO",   "REGALO"),
    ("SCUOLA",   "SCUOLA"),
    ("MUSICA",   "MUSICA"),
    ("NATURA",   "NATURA"),
    ("DELFINO",  "DELFINO"),
    ("MATITA",   "MATITA"),
    ("STELVI",   "STELVI"),
    ("CASTELLO", "CASTELLO"),
    ("FARFALLA", "FARFALLA"),
    ("PIANETA",  "PIANETA"),
]

TOKEN_COLORS = [
    (255, 92, 92),
    (255, 174, 66),
    (255, 230, 50),
    (92, 210, 110),
    (80, 170, 255),
    (205, 110, 255),
]

# Tile positions (col, row) where objects can be placed — avoid border walls
_SPAWN_TILES = [
    (c, r) for r in range(1, 9) for c in range(1, 19)
    if not (r in (0, 9) or c in (0, 19))
]


def _tile_rect(col, row):
    return pygame.Rect(
        col * TILE_SIZE + 8,
        GAME_AREA_TOP + row * TILE_SIZE + 8,
        TILE_SIZE - 16, TILE_SIZE - 16,
    )


class LetterToken:
    """A letter object sitting on the floor."""
    RADIUS = 22

    def __init__(self, letter: str, col: int, row: int):
        self.letter    = letter
        self.col, self.row = col, row
        cx = col * TILE_SIZE + TILE_SIZE // 2
        cy = GAME_AREA_TOP + row * TILE_SIZE + TILE_SIZE // 2
        self.rect      = pygame.Rect(cx - self.RADIUS, cy - self.RADIUS,
                                     self.RADIUS * 2, self.RADIUS * 2)
        self.color     = random.choice(TOKEN_COLORS)
        self.collected = False
        self._bob      = random.uniform(0, 6.28)

    def update(self, dt: float) -> None:
        self._bob += dt * 2.5

    def draw(self, screen: pygame.Surface, font: pygame.font.Font) -> None:
        if self.collected:
            return
        bob_y = int(3 * pygame.math.Vector2(0, 1).rotate(
            pygame.math.Vector2(1, 0).angle_to(pygame.math.Vector2(
                pygame.math.Vector2(1, 0).x, 0)) + self._bob * 57.3).y)
        import math
        bob_offset = int(3 * math.sin(self._bob))
        cx = self.rect.centerx
        cy = self.rect.centery + bob_offset
        shadow = pygame.Rect(cx - self.RADIUS + 4, cy - self.RADIUS + 4,
                             self.RADIUS * 2, self.RADIUS * 2)
        pygame.draw.ellipse(screen, (0, 0, 0, 80), shadow)
        pygame.draw.circle(screen, self.color, (cx, cy), self.RADIUS)
        pygame.draw.circle(screen, C_BLACK, (cx, cy), self.RADIUS, 2)
        surf = font.render(self.letter, True, C_BLACK)
        screen.blit(surf, surf.get_rect(center=(cx, cy)))


class LetterHunt(BaseLevel):
    SLOT_W, SLOT_H = 48, 48

    def __init__(self, sounds=None):
        super().__init__(sounds=sounds)
        self.particles  = ParticleSystem()
        self.font       = pygame.font.SysFont("dejavusans,arial", 26, bold=True)
        self.font_big   = pygame.font.SysFont("dejavusans,arial", 36, bold=True)

        word_data       = random.choice(WORDS)
        self.target     = word_data[0]
        self.hint       = word_data[1]
        self.collected  = []       # letters grabbed so far (in order)
        self.tokens: list[LetterToken] = []
        self._spawn_tokens()

    def _spawn_tokens(self) -> None:
        positions = random.sample(_SPAWN_TILES, len(self.target) + 6)
        # Wall tiles in DEFAULT_MAP — skip occupied
        wall_set = set()
        for r, row in enumerate(self.tile_map):
            for c, ch in enumerate(row):
                if ch == 'W':
                    wall_set.add((c, r))
        positions = [p for p in positions if p not in wall_set]

        decoy_letters = [chr(ord('A') + i) for i in range(26)
                         if chr(ord('A') + i) not in self.target]

        idx = 0
        for i, letter in enumerate(self.target):
            col, row = positions[idx]; idx += 1
            self.tokens.append(LetterToken(letter, col, row))
        for _ in range(min(6, len(positions) - idx)):
            col, row = positions[idx]; idx += 1
            dl = random.choice(decoy_letters)
            self.tokens.append(LetterToken(dl, col, row))
        random.shuffle(self.tokens)

    def update(self, dt: float, players: list, effects) -> None:
        self._tick_timer(dt)
        self.particles.update(dt)

        for token in self.tokens:
            token.update(dt)

        if self.complete or self.failed:
            return

        next_letter = self.target[len(self.collected)] if len(self.collected) < len(self.target) else None

        for player in players:
            for token in self.tokens:
                if token.collected:
                    continue
                if player.rect.colliderect(token.rect):
                    if token.letter == next_letter:
                        token.collected = True
                        self.collected.append(token.letter)
                        player.score += 10
                        effects.burst(token.rect.centerx, token.rect.centery, C_GOLD, 25)
                        if self.sounds: self.sounds.play('pickup')
                        next_letter = (self.target[len(self.collected)]
                                       if len(self.collected) < len(self.target) else None)
                        if len(self.collected) == len(self.target):
                            self.complete = True
                            effects.burst(WIDTH // 2, HEIGHT // 2, C_GOLD, 60)
                            if self.sounds: self.sounds.play('complete')
                    else:
                        if player.take_damage(10):
                            effects.burst(token.rect.centerx, token.rect.centery, (220, 60, 60), 10)
                            if self.sounds: self.sounds.play('wrong')

    def draw(self, screen: pygame.Surface) -> None:
        self._draw_background(screen)
        self._draw_decorations(screen)
        self._draw_tiles(screen)
        self._draw_life_star(screen)

        for token in self.tokens:
            token.draw(screen, self.font)

        self.particles.draw(screen)

        # Word hint + collected slots
        self._draw_word_ui(screen)

    def _draw_word_ui(self, screen: pygame.Surface) -> None:
        n        = len(self.target)
        slot_gap = 8
        panel_w  = n * (self.SLOT_W + slot_gap) + slot_gap + 160  # room for label
        panel_h  = self.SLOT_H + 24
        panel_x  = WIDTH // 2 - panel_w // 2
        panel_y  = HEIGHT - panel_h - 12  # bottom of screen, above edge

        # Panel background
        panel_surf = pygame.Surface((panel_w, panel_h), pygame.SRCALPHA)
        panel_surf.fill((20, 15, 10, 210))
        screen.blit(panel_surf, (panel_x, panel_y))
        pygame.draw.rect(screen, C_GOLD, (panel_x, panel_y, panel_w, panel_h), 2, border_radius=8)

        # "Componi:" label on the left of the panel
        label = self.font.render("Componi:", True, C_WHITE)
        screen.blit(label, (panel_x + 10, panel_y + panel_h // 2 - label.get_height() // 2))

        # Letter slots
        slots_x = panel_x + 150
        for i, letter in enumerate(self.target):
            x = slots_x + i * (self.SLOT_W + slot_gap)
            y = panel_y + 12
            filled  = i < len(self.collected)
            is_next = i == len(self.collected)  # highlight the next needed letter
            if filled:
                bg = C_GOLD
            elif is_next:
                bg = (80, 80, 140)  # blue-ish glow for next expected slot
            else:
                bg = (50, 50, 50)
            pygame.draw.rect(screen, bg, (x, y, self.SLOT_W, self.SLOT_H), border_radius=6)
            pygame.draw.rect(screen, C_WHITE, (x, y, self.SLOT_W, self.SLOT_H), 2, border_radius=6)
            if filled:
                s = self.font_big.render(self.collected[i], True, C_BLACK)
                screen.blit(s, s.get_rect(center=(x + self.SLOT_W // 2, y + self.SLOT_H // 2)))
            elif is_next:
                # Show the letter dimmed so the child knows what to look for
                s = self.font_big.render(letter, True, (220, 220, 80))
                screen.blit(s, s.get_rect(center=(x + self.SLOT_W // 2, y + self.SLOT_H // 2)))
                arrow = self.font.render("▼", True, C_GOLD)
                screen.blit(arrow, arrow.get_rect(center=(x + self.SLOT_W // 2, y - 14)))
            else:
                # Future letters shown very dim so the child can see the full word
                s = self.font_big.render(letter, True, (80, 80, 80))
                screen.blit(s, s.get_rect(center=(x + self.SLOT_W // 2, y + self.SLOT_H // 2)))
