import math
import random
import pygame
from utils.config import WIDTH, HEIGHT, C_BLACK, C_WHITE, C_GOLD, C_P1, C_P2
from utils.effects import ParticleSystem

# Returned by update() to request a state transition
GOTO_GAME  = "game"
GOTO_DEBUG = "debug"
STAY       = None

# Letter colors for animated Title
TITLE_COLORS = [
    (255, 215, 0),   # Gold
    (255, 140, 50),  # Orange
    (80, 200, 255),  # Cyan
    (120, 220, 100), # Lime
    (255, 120, 200), # Pink
    (255, 215, 0),   # Gold
    (255, 140, 50),  # Orange
    (80, 200, 255),  # Cyan
    (120, 220, 100), # Lime
    (255, 120, 200), # Pink
]


def _draw_dino_character(screen, cx, cy, color, hat=False, bow=False, wave_offset=0.0):
    """Rich dino character drawing with waving hands, shadow, and accessories."""
    # Ground shadow
    shadow_rect = pygame.Rect(cx - 32, cy + 24, 64, 12)
    pygame.draw.ellipse(screen, (0, 0, 0, 70), shadow_rect)

    # Body
    body = pygame.Rect(cx - 30, cy - 30, 60, 60)
    pygame.draw.rect(screen, color, body, border_radius=14)
    pygame.draw.rect(screen, C_BLACK, body, 2, border_radius=14)

    # Eyes with shiny highlights
    for ox in (-11, 11):
        ex, ey = cx + ox, cy - 10
        pygame.draw.circle(screen, C_WHITE, (ex, ey), 9)
        pygame.draw.circle(screen, C_BLACK, (ex + 2, ey - 1), 4)
        pygame.draw.circle(screen, C_WHITE, (ex + 3, ey - 3), 2)

    # Happy smile
    pygame.draw.arc(screen, C_BLACK, (cx - 10, cy + 2, 20, 12), 3.14, 6.28, 2)

    # Feet
    foot_bounce = int(math.sin(wave_offset * 5) * 3)
    pygame.draw.ellipse(screen, color, (cx - 24, cy + 26 + foot_bounce, 18, 10))
    pygame.draw.ellipse(screen, color, (cx + 6, cy + 26 - foot_bounce, 18, 10))
    pygame.draw.ellipse(screen, C_BLACK, (cx - 24, cy + 26 + foot_bounce, 18, 10), 2)
    pygame.draw.ellipse(screen, C_BLACK, (cx + 6, cy + 26 - foot_bounce, 18, 10), 2)

    # Waving hand
    hand_y = cy + int(math.sin(wave_offset * 6) * 6)
    pygame.draw.circle(screen, color, (cx + 36, hand_y), 8)
    pygame.draw.circle(screen, C_BLACK, (cx + 36, hand_y), 8, 2)

    # Accessories
    if hat:
        # Explorer hat
        pygame.draw.rect(screen, (130, 85, 30), (cx - 24, cy - 48, 48, 18), border_radius=4)
        pygame.draw.rect(screen, (155, 105, 40), (cx - 30, cy - 34, 60, 8), border_radius=3)
        pygame.draw.rect(screen, C_BLACK, (cx - 24, cy - 48, 48, 18), 2, border_radius=4)
    if bow:
        # Cute pink bow
        pygame.draw.circle(screen, (230, 60, 130), (cx - 12, cy - 38), 9)
        pygame.draw.circle(screen, (230, 60, 130), (cx + 12, cy - 38), 9)
        pygame.draw.circle(screen, (255, 130, 180), (cx, cy - 38), 5)
        pygame.draw.circle(screen, C_BLACK, (cx - 12, cy - 38), 9, 2)
        pygame.draw.circle(screen, C_BLACK, (cx + 12, cy - 38), 9, 2)


class SplashScreen:
    def __init__(self, sounds=None):
        self.sounds       = sounds
        self.particles    = ParticleSystem()
        self.font_title   = pygame.font.SysFont("dejavusans,arial", 84, bold=True)
        self.font_sub     = pygame.font.SysFont("dejavusans,arial", 28, bold=True)
        self.font_start   = pygame.font.SysFont("dejavusans,arial", 32, bold=True)
        self.font_card    = pygame.font.SysFont("dejavusans,arial", 20, bold=True)
        self.font_hint    = pygame.font.SysFont("dejavusans,arial", 20)
        self._t           = 0.0
        self._blink       = 0.0

        # Background twinkling stars
        self._stars = [
            (random.randint(40, WIDTH - 40), random.randint(30, HEIGHT - 180), random.uniform(2, 5), random.uniform(0, 6.28))
            for _ in range(35)
        ]

    def update(self, dt: float, events: list) -> str | None:
        self._t     += dt
        self._blink += dt
        self.particles.update(dt)

        # Ambient floating sparkles
        if random.random() < 0.2:
            self.particles.burst(
                random.randint(100, WIDTH - 100),
                random.randint(60, HEIGHT - 200),
                C_GOLD,
                count=2
            )

        for event in events:
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_F2:
                    if self.sounds: self.sounds.play('pickup')
                    return GOTO_DEBUG
                if event.key not in (pygame.K_F11,):
                    if self.sounds: self.sounds.play('complete')
                    return GOTO_GAME
            if event.type == pygame.JOYBUTTONDOWN:
                if self.sounds: self.sounds.play('complete')
                return GOTO_GAME
        return STAY

    def draw(self, screen: pygame.Surface) -> None:
        # Sky background gradient
        screen.fill((35, 65, 85))
        pygame.draw.rect(screen, (25, 45, 60), (0, 0, WIDTH, HEIGHT // 2))

        # Twinkling stars
        for sx, sy, srad, phase in self._stars:
            alpha = int(140 + 110 * math.sin(self._t * 3.0 + phase))
            star_color = (alpha, alpha, min(255, alpha + 40))
            pygame.draw.circle(screen, star_color, (sx, sy), int(srad))

        # Sun & decorative background scene
        pygame.draw.circle(screen, (255, 230, 130), (120, 90), 55)
        pygame.draw.circle(screen, (255, 245, 180), (120, 90), 42)

        # Rolling Hills & Grass Ground
        pygame.draw.ellipse(screen, (75, 140, 85), (-100, HEIGHT // 2 - 40, WIDTH + 200, 260))
        pygame.draw.rect(screen, (55, 115, 65), (0, HEIGHT // 2 + 60, WIDTH, HEIGHT // 2 - 60))
        pygame.draw.line(screen, (95, 175, 105), (0, HEIGHT // 2 + 60), (WIDTH, HEIGHT // 2 + 60), 3)

        # Floating Particles
        self.particles.draw(screen)

        # Bouncing Dino Characters
        bob1 = math.sin(self._t * 3.0) * 12
        bob2 = math.sin(self._t * 3.0 + math.pi) * 12
        _draw_dino_character(screen, WIDTH // 2 - 200, int(HEIGHT // 2 + 10 + bob1), C_P1, hat=True, wave_offset=self._t)
        _draw_dino_character(screen, WIDTH // 2 + 200, int(HEIGHT // 2 + 10 + bob2), C_P2, bow=True, wave_offset=self._t + 1.5)

        # Speech Bubbles for Dinos
        sb1 = pygame.Rect(WIDTH // 2 - 260, int(HEIGHT // 2 - 60 + bob1), 120, 36)
        pygame.draw.rect(screen, C_WHITE, sb1, border_radius=10)
        pygame.draw.rect(screen, C_BLACK, sb1, 2, border_radius=10)
        s1_txt = self.font_card.render("Pronto P1!", True, C_BLACK)
        screen.blit(s1_txt, s1_txt.get_rect(center=sb1.center))

        sb2 = pygame.Rect(WIDTH // 2 + 140, int(HEIGHT // 2 - 60 + bob2), 120, 36)
        pygame.draw.rect(screen, C_WHITE, sb2, border_radius=10)
        pygame.draw.rect(screen, C_BLACK, sb2, 2, border_radius=10)
        s2_txt = self.font_card.render("Pronto P2!", True, C_BLACK)
        screen.blit(s2_txt, s2_txt.get_rect(center=sb2.center))

        # Animated Title: "DynoSchool" (Bouncing rainbow letters)
        title_str = "DynoSchool"
        char_surfs = [self.font_title.render(ch, True, TITLE_COLORS[i % len(TITLE_COLORS)]) for i, ch in enumerate(title_str)]
        char_shadows = [self.font_title.render(ch, True, (40, 30, 0)) for ch in title_str]

        total_title_w = sum(s.get_width() for s in char_surfs) + 6 * (len(title_str) - 1)
        start_x = WIDTH // 2 - total_title_w // 2
        base_y = 65

        for i, (surf, shadow) in enumerate(zip(char_surfs, char_shadows)):
            letter_bounce = int(math.sin(self._t * 4.0 + i * 0.4) * 8)
            lx = start_x + sum(s.get_width() for s in char_surfs[:i]) + i * 6
            ly = base_y + letter_bounce
            screen.blit(shadow, (lx + 4, ly + 4))
            screen.blit(surf, (lx, ly))

        # Subtitle Badge
        badge = pygame.Rect(WIDTH // 2 - 210, 160, 420, 40)
        pygame.draw.rect(screen, (30, 25, 45), badge, border_radius=12)
        pygame.draw.rect(screen, C_GOLD, badge, 2, border_radius=12)
        sub_txt = self.font_sub.render("★ Gioco Educativo per 2 Giocatori ★", True, C_GOLD)
        screen.blit(sub_txt, sub_txt.get_rect(center=badge.center))

        # Player Controls & Info Cards
        p1_card = pygame.Rect(WIDTH // 2 - 380, HEIGHT - 180, 340, 75)
        pygame.draw.rect(screen, (40, 70, 50), p1_card, border_radius=12)
        pygame.draw.rect(screen, C_P1, p1_card, 2, border_radius=12)
        p1_lbl1 = self.font_card.render("GIOCATORE 1 (Dino Verde)", True, C_P1)
        p1_lbl2 = self.font_hint.render("Controlli: Joypad 1 o Tastiera (WASD)", True, C_WHITE)
        screen.blit(p1_lbl1, (p1_card.x + 15, p1_card.y + 12))
        screen.blit(p1_lbl2, (p1_card.x + 15, p1_card.y + 40))

        p2_card = pygame.Rect(WIDTH // 2 + 40, HEIGHT - 180, 340, 75)
        pygame.draw.rect(screen, (40, 55, 80), p2_card, border_radius=12)
        pygame.draw.rect(screen, C_P2, p2_card, 2, border_radius=12)
        p2_lbl1 = self.font_card.render("GIOCATORE 2 (Dino Blu)", True, C_P2)
        p2_lbl2 = self.font_hint.render("Controlli: Joypad 2 o Tastiera (Frecce)", True, C_WHITE)
        screen.blit(p2_lbl1, (p2_card.x + 15, p2_card.y + 12))
        screen.blit(p2_lbl2, (p2_card.x + 15, p2_card.y + 40))

        # Glowing & Pulsing "PREMI START PER GIOCARE" Banner
        pulse = 0.5 + 0.5 * math.sin(self._blink * 5.0)
        start_w, start_h = 460, 54
        start_rect = pygame.Rect(WIDTH // 2 - start_w // 2, HEIGHT - 92, start_w, start_h)

        bg_glow_val = int(180 + pulse * 60)
        pygame.draw.rect(screen, (20, 20, 20), start_rect, border_radius=14)
        border_col = (255, bg_glow_val, int(pulse * 100))
        pygame.draw.rect(screen, border_col, start_rect, 3, border_radius=14)

        if int(self._blink * 3) % 2 == 0:
            start_surf = self.font_start.render("▶ PREMI START PER GIOCARE ◀", True, border_col)
            screen.blit(start_surf, start_surf.get_rect(center=start_rect.center))

        # Bottom Hints Bar
        hints = [
            ("F2",  "Debug Joypad"),
            ("F11", "Schermo Intero"),
            ("ESC", "Esci"),
        ]
        total_w = sum(self.font_hint.size(f"  {k} — {v}  ")[0] for k, v in hints)
        hx = WIDTH // 2 - total_w // 2
        hy = HEIGHT - 28
        for key, label in hints:
            k_surf = self.font_hint.render(f" {key} ", True, C_BLACK)
            k_bg   = pygame.Rect(hx, hy, k_surf.get_width() + 2, k_surf.get_height())
            pygame.draw.rect(screen, C_GOLD, k_bg, border_radius=3)
            screen.blit(k_surf, (hx + 1, hy))
            hx += k_bg.width + 4
            l_surf = self.font_hint.render(f"{label}   ", True, (200, 200, 200))
            screen.blit(l_surf, (hx, hy))
            hx += l_surf.get_width()
