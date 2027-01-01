import math
import pygame

from utils.config import WIDTH, HEIGHT, FIREBALL_COOLDOWN


class UI:
    def __init__(self):
        self.font_score = pygame.font.SysFont("courier new,monospace", 26, bold=True)
        self.font_title = pygame.font.SysFont("dejavusans,arial", 56, bold=True)
        self.font_sub   = pygame.font.SysFont("dejavusans,arial", 22, bold=True)
        self.font_sm    = pygame.font.SysFont("dejavusans,arial", 18)

    def draw_hud(self, screen: pygame.Surface, score: int, high_score: int, theme: dict,
                 pace_label: str = 'normal', dash_ready: float = 1.0,
                 fireball_ready: float = 1.0) -> None:
        text = f"HI {high_score:05d}   {score:05d}"
        shadow = self.font_score.render(text, True, (0, 0, 0))
        surf = self.font_score.render(text, True, theme['text'])
        pos = surf.get_rect(topright=(WIDTH - 24, 18))
        screen.blit(shadow, pos.move(2, 2))
        screen.blit(surf, pos)

        # Pace indicator and ability cooldown bars (top-left)
        labels = {'easy': ("FACILE", (90, 170, 255)),
                  'fast': ("VELOCE >>>", (255, 120, 60)),
                  'normal': ("NORMALE >>", theme['text'])}
        txt, col = labels.get(pace_label, labels['normal'])
        pace = self.font_sm.render(txt, True, col)
        screen.blit(pace, (24, 16))
        bar = pygame.Rect(24, 44, 110, 10)
        pygame.draw.rect(screen, (0, 0, 0), bar.inflate(4, 4), border_radius=5)
        fill = bar.copy()
        fill.width = int(bar.width * max(0.0, min(1.0, dash_ready)))
        pygame.draw.rect(screen, (90, 220, 120) if dash_ready >= 1.0 else (230, 170, 60),
                         fill, border_radius=4)
        lbl = self.font_sm.render("SCATTO", True, theme['text'])
        screen.blit(lbl, (bar.right + 10, 38))
        firebar = pygame.Rect(24, 70, 110, 10)
        pygame.draw.rect(screen, (0, 0, 0), firebar.inflate(4, 4), border_radius=5)
        firefill = firebar.copy()
        firefill.width = int(firebar.width * max(0.0, min(1.0, fireball_ready)))
        pygame.draw.rect(
            screen,
            (255, 130, 40) if fireball_ready >= 1.0 else (190, 100, 55),
            firefill,
            border_radius=4,
        )
        remaining = FIREBALL_COOLDOWN * (1.0 - max(0.0, min(1.0, fireball_ready)))
        fire_label = "FUOCO PRONTO" if remaining == 0 else f"FUOCO {remaining:.1f}s"
        lbl = self.font_sm.render(fire_label, True, theme['text'])
        screen.blit(lbl, (firebar.right + 10, 64))

    def draw_ready_overlay(self, screen: pygame.Surface, theme: dict, high_score: int) -> None:
        title = self.font_title.render("DynoRush", True, theme['accent'])
        screen.blit(title, title.get_rect(center=(WIDTH // 2, HEIGHT // 2 - 70)))

        sub = self.font_sub.render("Premi SPAZIO / SU per iniziare", True, theme['text'])
        screen.blit(sub, sub.get_rect(center=(WIDTH // 2, HEIGHT // 2 - 20)))

        hint = self.font_sm.render(
            "SU/SPAZIO = salta  •  GIU = accucciati  •  D/DESTRA/SHIFT = scatto  •  F / tasto 2 = palla di fuoco  •  P = pausa",
            True, theme['text'],
        )
        screen.blit(hint, hint.get_rect(center=(WIDTH // 2, HEIGHT // 2 + 20)))

        if high_score > 0:
            hs = self.font_sm.render(f"Record: {high_score}", True, theme['accent'])
            screen.blit(hs, hs.get_rect(center=(WIDTH // 2, HEIGHT // 2 + 50)))

    def draw_game_over_overlay(self, screen: pygame.Surface, theme: dict, score: int,
                                high_score: int, new_record: bool) -> None:
        pulse = 0.5 + 0.5 * abs(math.sin(pygame.time.get_ticks() / 260.0))
        title_color = tuple(min(255, int(c * (0.7 + 0.3 * pulse))) for c in theme['accent'])

        title = self.font_title.render("GAME OVER", True, title_color)
        screen.blit(title, title.get_rect(center=(WIDTH // 2, HEIGHT // 2 - 60)))

        score_line = f"Punteggio: {score}" + ("  —  Nuovo record!" if new_record else "")
        score_surf = self.font_sub.render(score_line, True, theme['text'])
        screen.blit(score_surf, score_surf.get_rect(center=(WIDTH // 2, HEIGHT // 2 - 10)))

        restart = self.font_sm.render("Premi SPAZIO / SU per ricominciare", True, theme['text'])
        screen.blit(restart, restart.get_rect(center=(WIDTH // 2, HEIGHT // 2 + 25)))

    def draw_pause_overlay(self, screen: pygame.Surface, theme: dict) -> None:
        title = self.font_title.render("PAUSA", True, theme['accent'])
        screen.blit(title, title.get_rect(center=(WIDTH // 2, HEIGHT // 2 - 20)))
        hint = self.font_sm.render("Premi P per continuare", True, theme['text'])
        screen.blit(hint, hint.get_rect(center=(WIDTH // 2, HEIGHT // 2 + 25)))
