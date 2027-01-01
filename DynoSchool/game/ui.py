import pygame
from utils.config import (
    WIDTH, UI_HEIGHT, LEVEL_TIME,
    C_WHITE, C_BLACK, C_UI_BG, C_GOLD, C_TIMER_OK, C_TIMER_LOW, C_P1, C_P2,
)

_LEVEL_NAMES = {
    'LetterHunt':    'Caccia Lettere',
    'ColorMatch':    'Caccia Colori',
    'MathPuzzle':    'Calcolo',
    'TargetShooter': 'Tiro al Bersaglio',
    'ShapeMatch':    'Forma e Nome',
    'GemCatch':      'Caccia alle Gemme',
    'NumberSequence':'Sequenza Numerica',
    'PhonicsMatch':  'Suoni iniziali',
}


class UI:
    def __init__(self):
        self.font    = pygame.font.SysFont("dejavusans,arial", 28, bold=True)
        self.font_sm = pygame.font.SysFont("dejavusans,arial", 22)

    def draw(self, screen: pygame.Surface, level, players: list) -> None:
        # Background bar
        pygame.draw.rect(screen, C_UI_BG, (0, 0, WIDTH, UI_HEIGHT))
        pygame.draw.line(screen, C_GOLD, (0, UI_HEIGHT - 2), (WIDTH, UI_HEIGHT - 2), 2)

        # Player score and lives
        for index, player in enumerate(players):
            color = C_P1 if index == 0 else C_P2
            status = self.font_sm.render(
                f"P{index + 1}  {player.score}  Vite: {player.lives}", True, color
            )
            status_y = 5 + index * 36
            screen.blit(status, (20, status_y))
            bar_x, bar_y, bar_w, bar_h = 185, status_y + 6, 100, 12
            pygame.draw.rect(screen, (70, 45, 45), (bar_x, bar_y, bar_w, bar_h), border_radius=4)
            health_width = int(bar_w * player.health / player.MAX_HEALTH)
            if health_width:
                health_color = C_TIMER_OK if player.health > 30 else C_TIMER_LOW
                pygame.draw.rect(screen, health_color, (bar_x, bar_y, health_width, bar_h), border_radius=4)
            pygame.draw.rect(screen, C_WHITE, (bar_x, bar_y, bar_w, bar_h), 1, border_radius=4)

        # Level name (centre)
        lname     = _LEVEL_NAMES.get(type(level).__name__, type(level).__name__)
        ln_surf   = self.font.render(lname, True, C_WHITE)
        screen.blit(ln_surf, ln_surf.get_rect(center=(WIDTH // 2, UI_HEIGHT // 2)))

        # Timer bar (right)
        ratio   = max(0.0, level.timer / LEVEL_TIME)
        bar_w   = 280
        bar_x   = WIDTH - bar_w - 20
        bar_y   = UI_HEIGHT // 2 - 10
        bar_h   = 20
        pygame.draw.rect(screen, (70, 70, 70), (bar_x, bar_y, bar_w, bar_h), border_radius=4)
        fill_c = C_TIMER_OK if ratio > 0.3 else C_TIMER_LOW
        if ratio > 0:
            pygame.draw.rect(screen, fill_c, (bar_x, bar_y, int(bar_w * ratio), bar_h), border_radius=4)
        pygame.draw.rect(screen, C_WHITE, (bar_x, bar_y, bar_w, bar_h), 2, border_radius=4)

        secs_surf = self.font.render(f"{int(level.timer):02d}s", True, C_WHITE)
        screen.blit(secs_surf, secs_surf.get_rect(midright=(bar_x - 8, bar_y + bar_h // 2)))

