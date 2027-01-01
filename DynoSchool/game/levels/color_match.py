import pygame
import random
from game.levels.base_level import BaseLevel
from utils.config import (
    TILE_SIZE, GAME_AREA_TOP, WIDTH, HEIGHT, UI_HEIGHT,
    C_BLACK, C_WHITE, C_GOLD,
)
from utils.effects import ParticleSystem

# (object_name, correct_color_name, correct_color_rgb)
OBJECT_SETS = [
    [("Mela",      "Rosso",   (220, 50,  50 )),
     ("Banana",    "Giallo",  (240, 210, 50 )),
     ("Mare",      "Blu",     (50,  100, 220))],

    [("Sole",      "Giallo",  (240, 210, 50 )),
     ("Erba",      "Verde",   (60,  180, 60 )),
     ("Cielo",     "Blu",     (50,  100, 220))],

    [("Rosa",      "Rosso",   (220, 50,  50 )),
     ("Limone",    "Giallo",  (240, 210, 50 )),
     ("Delfino",   "Blu",     (50,  100, 220))],

    [("Fragola",   "Rosso",   (220, 50,  50 )),
     ("Foglia",    "Verde",   (60,  180, 60 )),
     ("Stella",    "Giallo",  (240, 210, 50 ))],

    [("Pomodoro",  "Rosso",   (220, 50,  50 )),
     ("Rana",      "Verde",   (60,  180, 60 )),
     ("Uva",       "Viola",   (180, 60,  220))],

    [("Arancia",   "Arancio", (255, 140, 30 )),
     ("Oceano",    "Blu",     (50,  100, 220)),
     ("Smeraldo",  "Verde",   (60,  180, 60 ))],

    [("Fuoco",     "Rosso",   (220, 50,  50 )),
     ("Lampo",     "Giallo",  (240, 210, 50 )),
     ("Notte",     "Viola",   (180, 60,  220))],
]

GREY = (160, 160, 160)

# Fixed positions for buckets and objects (col, row)
BUCKET_TILES  = [(3, 2), (9, 2), (15, 2)]
OBJECT_TILES  = [(3, 7), (9, 7), (15, 7)]


class Bucket:
    W, H = 52, 52

    def __init__(self, color: tuple, label: str, col: int, row: int):
        self.color  = color
        self.label  = label
        cx = col * TILE_SIZE + TILE_SIZE // 2
        cy = GAME_AREA_TOP + row * TILE_SIZE + TILE_SIZE // 2
        self.rect   = pygame.Rect(cx - self.W // 2, cy - self.H // 2, self.W, self.H)

    def draw(self, screen: pygame.Surface, font: pygame.font.Font) -> None:
        pygame.draw.rect(screen, self.color, self.rect, border_radius=8)
        pygame.draw.rect(screen, C_BLACK, self.rect, 2, border_radius=8)
        # Handle
        hx = self.rect.centerx
        hy = self.rect.top - 10
        pygame.draw.arc(screen, C_BLACK,
                        (hx - 18, hy - 8, 36, 18), 0, 3.14, 3)
        s = font.render(self.label, True, C_BLACK)
        screen.blit(s, s.get_rect(center=self.rect.center))


class ColorObject:
    W, H = 60, 60

    def __init__(self, name: str, target_color: tuple, col: int, row: int):
        self.name         = name
        self.target_color = target_color
        cx = col * TILE_SIZE + TILE_SIZE // 2
        cy = GAME_AREA_TOP + row * TILE_SIZE + TILE_SIZE // 2
        self.rect         = pygame.Rect(cx - self.W // 2, cy - self.H // 2, self.W, self.H)
        self.current_color = GREY
        self.done         = False

    def draw(self, screen: pygame.Surface, font: pygame.font.Font) -> None:
        pygame.draw.rect(screen, self.current_color, self.rect, border_radius=10)
        pygame.draw.rect(screen, C_BLACK, self.rect, 2, border_radius=10)
        if self.done:
            check = font.render("✓", True, C_WHITE)
            screen.blit(check, check.get_rect(center=self.rect.center))
        else:
            s = font.render(self.name, True, C_BLACK)
            screen.blit(s, s.get_rect(center=self.rect.center))


class ColorMatch(BaseLevel):
    def __init__(self, sounds=None):
        super().__init__(sounds=sounds)
        self.particles = ParticleSystem()
        self.font      = pygame.font.SysFont("dejavusans,arial", 22, bold=True)

        obj_set = random.choice(OBJECT_SETS)
        colors  = [o[2] for o in obj_set]
        labels  = [o[1] for o in obj_set]
        names   = [o[0] for o in obj_set]
        bucket_tiles = random.sample(BUCKET_TILES, len(colors))
        object_tiles = random.sample(OBJECT_TILES, len(names))

        self.buckets: list[Bucket] = [
            Bucket(colors[i], labels[i], *bucket_tiles[i]) for i in range(3)
        ]
        self.objects: list[ColorObject] = [
            ColorObject(names[i], colors[i], *object_tiles[i]) for i in range(3)
        ]

    def update(self, dt: float, players: list, effects) -> None:
        self._tick_timer(dt)
        self.particles.update(dt)

        if self.complete or self.failed:
            return

        for player in players:
            # Pick up colour from bucket
            for bucket in self.buckets:
                if player.rect.colliderect(bucket.rect):
                    player.carried_color = bucket.color

            # Apply colour to object
            if player.carried_color:
                for obj in self.objects:
                    if obj.done:
                        continue
                    if player.rect.colliderect(obj.rect):
                        if player.carried_color == obj.target_color:
                            obj.current_color = obj.target_color
                            obj.done = True
                            player.score += 20
                            player.carried_color = None
                            effects.burst(obj.rect.centerx, obj.rect.centery, C_GOLD, 30)
                            if self.sounds: self.sounds.play('pickup')
                        else:
                            if player.take_damage(10):
                                effects.burst(obj.rect.centerx, obj.rect.centery, (220, 60, 60), 12)
                                if self.sounds: self.sounds.play('wrong')
                            player.carried_color = None

        if all(o.done for o in self.objects):
            self.complete = True
            effects.burst(WIDTH // 2, HEIGHT // 2, C_GOLD, 60)
            if self.sounds: self.sounds.play('complete')

    def draw(self, screen: pygame.Surface) -> None:
        self._draw_background(screen)
        self._draw_decorations(screen)
        self._draw_tiles(screen)
        self._draw_life_star(screen)
        for bucket in self.buckets:
            bucket.draw(screen, self.font)
        for obj in self.objects:
            obj.draw(screen, self.font)
        self.particles.draw(screen)
        self._draw_progress(screen)

    def _draw_progress(self, screen: pygame.Surface) -> None:
        done  = sum(1 for o in self.objects if o.done)
        total = len(self.objects)
        font  = pygame.font.SysFont("dejavusans,arial", 22, bold=True)
        s     = font.render(f"Oggetti: {done}/{total}", True, C_WHITE)
        screen.blit(s, (20, UI_HEIGHT + 8))
