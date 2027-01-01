import pygame
from utils.config import WIDTH, HEIGHT, C_BLACK, C_WHITE, C_GOLD, C_P1, C_P2

GOTO_SPLASH = "splash"
STAY        = None

_BG       = (15, 15, 30)
_PANEL    = (30, 30, 55)
_AXIS_BG  = (60, 60, 60)
_AXIS_FG  = (80, 200, 120)
_BTN_OFF  = (60, 60, 60)
_BTN_ON   = (240, 200, 50)
_HAT_COL  = (100, 180, 255)
_REJECTED = (80, 80, 80)


class JoypadDebug:
    def __init__(self, all_joysticks: list, game_joysticks: list):
        # all_joysticks: every device pygame detected
        # game_joysticks: subset accepted for the game
        self.all_joysticks  = all_joysticks
        self.game_joysticks = game_joysticks
        self.font_big = pygame.font.SysFont("dejavusans,monospace,courier", 26, bold=True)
        self.font     = pygame.font.SysFont("dejavusans,monospace,courier", 19)
        self.font_sm  = pygame.font.SysFont("dejavusans,monospace,courier", 15)

    def update(self, dt: float, events: list) -> str | None:
        for event in events:
            if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                return GOTO_SPLASH
            if event.type == pygame.JOYBUTTONDOWN:
                return GOTO_SPLASH
        return STAY

    def draw(self, screen: pygame.Surface) -> None:
        pygame.event.pump()
        screen.fill(_BG)

        t = self.font_big.render("Debug Joypad  —  ESC / tasto per tornare", True, C_GOLD)
        screen.blit(t, (WIDTH // 2 - t.get_width() // 2, 12))
        pygame.draw.line(screen, C_GOLD, (40, 48), (WIDTH - 40, 48), 2)

        total   = pygame.joystick.get_count()
        accepted = len(self.game_joysticks)
        info = self.font.render(
            f"Dispositivi HID rilevati: {total} | Accettati: {accepted} (Auto-calibrati in configurazione Xbox)",
            True, (160, 160, 160))
        screen.blit(info, (50, 52))

        if not self.all_joysticks:
            msg = self.font_big.render("Nessun dispositivo rilevato", True, (220, 80, 80))
            screen.blit(msg, msg.get_rect(center=(WIDTH // 2, HEIGHT // 2)))
            return

        n       = len(self.all_joysticks)
        pw      = max(260, (WIDTH - 60) // n - 16)
        for idx, joy in enumerate(self.all_joysticks):
            px = 30 + idx * (pw + 14)
            py = 88
            role = None
            if joy in self.game_joysticks:
                role = f"P{self.game_joysticks.index(joy) + 1}"
            self._draw_pad_panel(screen, joy, px, py, pw, role)

    def _draw_pad_panel(self, screen, joy, px, py, pw, role):
        accepted  = role is not None
        panel_h   = HEIGHT - py - 14
        bg_color  = _PANEL if accepted else (25, 25, 25)
        border    = (C_P1 if role == "P1" else C_P2) if accepted else _REJECTED

        pygame.draw.rect(screen, bg_color, (px, py, pw, panel_h), border_radius=8)
        pygame.draw.rect(screen, border,   (px, py, pw, panel_h), 2, border_radius=8)

        cy = py + 10

        # Role badge
        badge_txt = role if accepted else "ignorato"
        badge_col = border
        badge     = self.font.render(f"[ {badge_txt} ]", True, badge_col)
        screen.blit(badge, (px + pw - badge.get_width() - 8, cy))

        # Device index + name
        name_short = joy.get_name()[:22]
        screen.blit(self.font.render(f"#{joy.get_instance_id()}  {name_short}", True, C_WHITE),
                    (px + 8, cy))
        cy += 26
        pygame.draw.line(screen, border, (px + 6, cy), (px + pw - 6, cy), 1)
        cy += 8

        # Raw capability counts — read once, display prominently
        n_axes = joy.get_numaxes()
        n_btn  = joy.get_numbuttons()
        n_hats = joy.get_numhats()
        caps   = self.font_sm.render(
            f"assi:{n_axes}  tasti:{n_btn}  hat:{n_hats}", True, (180, 220, 180))
        screen.blit(caps, (px + 8, cy)); cy += 20
        pygame.draw.line(screen, (50, 50, 80), (px + 6, cy), (px + pw - 6, cy), 1); cy += 6

        # Axes
        screen.blit(self.font_sm.render("ASSI", True, (140, 140, 140)), (px + 8, cy)); cy += 16
        bar_w = pw - 28
        for a in range(n_axes):
            val   = joy.get_axis(a)
            bx, bh = px + 14, 16
            pygame.draw.rect(screen, _AXIS_BG, (bx, cy, bar_w, bh), border_radius=3)
            fill  = int((val + 1) / 2 * bar_w)
            if fill > 0:
                pygame.draw.rect(screen, _AXIS_FG, (bx, cy, fill, bh), border_radius=3)
            pygame.draw.line(screen, C_WHITE, (bx + bar_w // 2, cy),
                             (bx + bar_w // 2, cy + bh), 1)
            lbl = self.font_sm.render(f"A{a} {val:+.2f}", True, C_WHITE)
            screen.blit(lbl, (bx + bar_w + 4, cy + 1))
            cy += 20

        cy += 4
        # Buttons
        screen.blit(self.font_sm.render("TASTI", True, (140, 140, 140)), (px + 8, cy)); cy += 16
        cols, bs, gap = 8, 20, 4
        for b in range(n_btn):
            bx2 = px + 10 + (b % cols) * (bs + gap)
            by2 = cy + (b // cols) * (bs + gap)
            on  = joy.get_button(b)
            pygame.draw.rect(screen, _BTN_ON if on else _BTN_OFF,
                             (bx2, by2, bs, bs), border_radius=3)
            lbl = self.font_sm.render(str(b), True, C_BLACK if on else (120, 120, 120))
            screen.blit(lbl, lbl.get_rect(center=(bx2 + bs // 2, by2 + bs // 2)))
        cy += ((n_btn - 1) // cols + 1) * (bs + gap) + 8 if n_btn else 4

        # Hats
        screen.blit(self.font_sm.render("HAT / D-PAD", True, (140, 140, 140)), (px + 8, cy))
        cy += 16
        for h in range(n_hats):
            hx_v, hy_v = joy.get_hat(h)
            for gy in range(-1, 2):
                for gx in range(-1, 2):
                    active = (gx == hx_v and -gy == hy_v)
                    cx2 = px + 18 + (gx + 1) * 18
                    cy2 = cy + (gy + 1) * 18
                    pygame.draw.circle(screen, _HAT_COL if active else _AXIS_BG, (cx2, cy2), 7)
            txt = self.font_sm.render(f"({hx_v:+d},{hy_v:+d})", True, C_WHITE)
            screen.blit(txt, (px + 76, cy + 16))
            cy += 62
        if not n_hats:
            screen.blit(self.font_sm.render("nessuno", True, _REJECTED), (px + 8, cy))

