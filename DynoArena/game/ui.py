import math
import pygame

from utils.config import WIDTH, HEIGHT, HUD_HEIGHT, MAX_HEALTH, C_DANGER


class UI:
    def __init__(self):
        self.font_score = pygame.font.SysFont("courier new,monospace", 24, bold=True)
        self.font_title = pygame.font.SysFont("dejavusans,arial", 54, bold=True)
        self.font_sub   = pygame.font.SysFont("dejavusans,arial", 22, bold=True)
        self.font_sm    = pygame.font.SysFont("dejavusans,arial", 18)

    def _draw_player_panel(self, screen: pygame.Surface, player, x: int, align: str) -> None:
        width = 340
        panel = pygame.Rect(x if align == 'left' else x - width, 10, width, HUD_HEIGHT - 20)
        pygame.draw.rect(screen, (20, 14, 10), panel, border_radius=8)
        pygame.draw.rect(screen, player.species['accent'], panel, 2, border_radius=8)

        label = self.font_sub.render(f"P{player.id + 1} {player.species['name']}", True, player.species['color'])
        screen.blit(label, (panel.left + 12, panel.top + 6))

        bar = pygame.Rect(panel.left + 12, panel.top + 36, width - 100, 14)
        pygame.draw.rect(screen, (0, 0, 0), bar.inflate(4, 4), border_radius=6)
        ratio = max(0.0, player.health / MAX_HEALTH)
        fill = bar.copy()
        fill.width = int(bar.width * ratio)
        color = (90, 220, 110) if ratio > 0.3 else C_DANGER
        pygame.draw.rect(screen, color, fill, border_radius=5)

        lives_txt = self.font_sm.render(f"x{player.lives}", True, (255, 255, 255))
        screen.blit(lives_txt, (bar.right + 14, panel.top + 33))

        if player.is_attacking and player.combo_count > 0:
            combo_txt = self.font_sm.render(f"Combo x{player.combo_count + 1}", True, (255, 210, 90))
            screen.blit(combo_txt, (panel.left + 12, panel.top + 58))

        if player.damage_boost > 1.0:
            boost_txt = self.font_sm.render(f"ATT +{round((player.damage_boost - 1) * 100)}%", True, (255, 160, 90))
            screen.blit(boost_txt, (bar.right + 14, panel.top + 52))

    def draw_hud(self, screen: pygame.Surface, game) -> None:
        self._draw_player_panel(screen, game.players[0], 20, 'left')
        if len(game.players) > 1:
            self._draw_player_panel(screen, game.players[1], WIDTH - 20, 'right')

        if game.state == 'bonus':
            wave_text = "LIVELLO BONUS"
        elif game.spawner:
            wave_text = f"Ondata {game.spawner.wave_number}/{game.spawner.total_waves}"
        else:
            wave_text = "—"
        wave_surf = self.font_sub.render(wave_text, True, (255, 230, 160))
        screen.blit(wave_surf, wave_surf.get_rect(center=(WIDTH // 2, 28)))

        score_surf = self.font_score.render(f"PUNTI {game.score:05d}", True, (250, 240, 220))
        screen.blit(score_surf, score_surf.get_rect(center=(WIDTH // 2, 62)))

        self._draw_boss_bar(screen, game)

    def _draw_boss_bar(self, screen: pygame.Surface, game) -> None:
        boss = next((e for e in game.enemies if e.is_boss and e.state != 'dead'), None)
        if boss is None:
            return
        bar = pygame.Rect(0, 0, 500, 14)
        bar.center = (WIDTH // 2, HUD_HEIGHT + 6)
        label = self.font_sm.render(boss.species['name'], True, (255, 200, 180))
        screen.blit(label, label.get_rect(center=(WIDTH // 2, bar.bottom + 12)))
        pygame.draw.rect(screen, (0, 0, 0), bar.inflate(4, 4), border_radius=6)
        ratio = max(0.0, boss.health / boss.max_health)
        fill = bar.copy()
        fill.width = int(bar.width * ratio)
        pygame.draw.rect(screen, (200, 50, 50), fill, border_radius=5)
        pygame.draw.rect(screen, (255, 160, 120), bar, 1, border_radius=5)

    def draw_tutorial_overlay(self, screen: pygame.Surface, game, joysticks: list) -> None:
        """Tutorial screen: a controls reference on the left, a live joystick
        tester on the right, and the arena left visible in the middle so
        players can move/attack/dodge their dinos freely."""
        title = self.font_sub.render("TUTORIAL — prova i comandi e testa il joypad", True, (255, 200, 60))
        screen.blit(title, title.get_rect(center=(WIDTH // 2, HUD_HEIGHT + 26)))

        # --- Controls reference (left panel) ---
        panel = pygame.Rect(20, HUD_HEIGHT + 56, 410, 320)
        overlay = pygame.Surface(panel.size, pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 170))
        screen.blit(overlay, panel.topleft)
        pygame.draw.rect(screen, (255, 200, 60), panel, 1, border_radius=8)

        controls = [
            ("COMANDI", (255, 200, 60)),
            ("P1   WASD ........... muovi", (230, 230, 230)),
            ("     SPAZIO / CTRL sx  attacca (combo x3)", (230, 230, 230)),
            ("     SHIFT sx ........ schivata", (230, 230, 230)),
            ("P2   Frecce .......... muovi", (230, 230, 230)),
            ("     INVIO / CTRL dx . attacca (combo x3)", (230, 230, 230)),
            ("     SHIFT dx ........ schivata", (230, 230, 230)),
            ("JOYPAD", (255, 200, 60)),
            ("     Levetta / D-Pad . muovi", (230, 230, 230)),
            ("     A ................ attacca", (230, 230, 230)),
            ("     B ................ schivata", (230, 230, 230)),
        ]
        y = panel.top + 12
        for text, color in controls:
            surf = self.font_sm.render(text, True, color)
            screen.blit(surf, (panel.left + 14, y))
            y += 26

        # --- Live joystick tester (right panel) ---
        panel2 = pygame.Rect(WIDTH - 430, HUD_HEIGHT + 56, 410, 470)
        overlay2 = pygame.Surface(panel2.size, pygame.SRCALPHA)
        overlay2.fill((0, 0, 0, 170))
        screen.blit(overlay2, panel2.topleft)
        pygame.draw.rect(screen, (255, 200, 60), panel2, 1, border_radius=8)

        y = panel2.top + 12
        header = self.font_sm.render("TEST JOYPAD", True, (255, 200, 60))
        screen.blit(header, (panel2.left + 14, y))
        y += 32
        if not joysticks:
            for line in ("Nessun joypad rilevato.",
                         "Il fallback tastiera e' attivo:",
                         "muovi i dinosauri con WASD / Frecce."):
                surf = self.font_sm.render(line, True, (230, 230, 230))
                screen.blit(surf, (panel2.left + 14, y))
                y += 26
        for idx, js in enumerate(joysticks[:2]):
            y = self._draw_joystick_tester(screen, panel2, idx, js, y) + 18

        hint = self.font_sm.render("Muoviti, attacca e schiva liberamente  •  T o ESC per tornare al menu", True, (255, 255, 255))
        screen.blit(hint, hint.get_rect(center=(WIDTH // 2, HEIGHT - 24)))

    def _draw_joystick_tester(self, screen: pygame.Surface, panel: pygame.Rect, idx: int, js, y: int) -> int:
        """One joystick block: name, a stick-position box tracking axes 0/1,
        buttons that light up when pressed, and hat/raw-axis readout."""
        try:
            name = js.get_name()
            n_axes = js.get_numaxes()
            ax0 = js.get_axis(0) if n_axes >= 1 else 0.0
            ax1 = js.get_axis(1) if n_axes >= 2 else 0.0
            n_buttons = js.get_numbuttons()
            pressed = [bool(js.get_button(b)) for b in range(n_buttons)]
            hat = js.get_hat(0) if js.get_numhats() >= 1 else (0, 0)
        except pygame.error:
            surf = self.font_sm.render(f"P{idx + 1}: errore lettura joypad", True, (255, 120, 120))
            screen.blit(surf, (panel.left + 14, y))
            return y + 26

        label = self.font_sm.render(f"P{idx + 1}  {name[:36]}", True, (250, 240, 220))
        screen.blit(label, (panel.left + 14, y))
        y += 30

        # Stick position: a box with a dot tracking axes 0/1.
        box = pygame.Rect(panel.left + 14, y, 110, 110)
        pygame.draw.rect(screen, (0, 0, 0), box, border_radius=6)
        pygame.draw.rect(screen, (120, 120, 120), box, 1, border_radius=6)
        pygame.draw.line(screen, (70, 70, 70), box.midtop, box.midbottom)
        pygame.draw.line(screen, (70, 70, 70), box.midleft, box.midright)
        dot = (int(box.centerx + ax0 * 44), int(box.centery + ax1 * 44))
        pygame.draw.circle(screen, (110, 230, 120), dot, 8)

        # Buttons light up when pressed.
        bx, by = panel.left + 160, y + 14
        for b in range(min(n_buttons, 12)):
            cx = bx + (b % 6) * 40
            cy = by + (b // 6) * 46
            color = (255, 210, 90) if pressed[b] else (60, 60, 60)
            pygame.draw.circle(screen, color, (cx, cy), 13)
            pygame.draw.circle(screen, (200, 200, 200), (cx, cy), 13, 1)
            num_color = (0, 0, 0) if pressed[b] else (180, 180, 180)
            num = self.font_sm.render(str(b), True, num_color)
            screen.blit(num, num.get_rect(center=(cx, cy)))
        y += 128

        info = self.font_sm.render(f"D-Pad/hat: {hat}   assi: ({ax0:+.2f}, {ax1:+.2f})", True, (230, 230, 230))
        screen.blit(info, (panel.left + 14, y))
        return y + 28

    def draw_joypad_debug(self, screen: pygame.Surface, joysticks: list) -> None:
        """Live controller diagnostics overlay (toggled with F2): device
        names, raw axis values, pressed buttons and hat state."""
        lines = ["Joypad debug (F2 per chiudere)"]
        if not joysticks:
            lines.append("Nessun joypad rilevato — fallback tastiera attivo")
        for idx, js in enumerate(joysticks):
            try:
                axes = [round(js.get_axis(a), 2) for a in range(js.get_numaxes())]
                buttons = [b for b in range(js.get_numbuttons()) if js.get_button(b)]
                hats = [js.get_hat(h) for h in range(js.get_numhats())]
                lines.append(f"#{idx} P{idx + 1} '{js.get_name()}'")
                lines.append(f"   assi={axes}  pulsanti={buttons}  hat={hats}")
            except pygame.error as e:
                lines.append(f"#{idx} errore lettura: {e}")
        width = 720
        height = 24 * len(lines) + 16
        panel = pygame.Rect(10, HEIGHT - height - 10, width, height)
        overlay = pygame.Surface(panel.size, pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 180))
        screen.blit(overlay, panel.topleft)
        pygame.draw.rect(screen, (255, 200, 60), panel, 1)
        for i, line in enumerate(lines):
            surf = self.font_sm.render(line, True, (230, 230, 230))
            screen.blit(surf, (panel.left + 10, panel.top + 8 + i * 24))

    def draw_ready_overlay(self, screen: pygame.Surface, high_score: int, num_players: int = 2) -> None:
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 140))
        screen.blit(overlay, (0, 0))

        title = self.font_title.render("DynoArena", True, (255, 200, 60))
        screen.blit(title, title.get_rect(center=(WIDTH // 2, HEIGHT // 2 - 120)))

        # Player-count selection: 1 = solo (rebalanced), 2 = co-op.
        for i, label in enumerate(("1 GIOCATORE", "2 GIOCATORI")):
            selected = num_players == i + 1
            color = (255, 200, 60) if selected else (150, 150, 150)
            box = pygame.Rect(0, 0, 220, 44)
            box.center = (WIDTH // 2 + (i - 0.5) * 260, HEIGHT // 2 - 62)
            pygame.draw.rect(screen, (20, 14, 10), box, border_radius=8)
            pygame.draw.rect(screen, color, box, 3 if selected else 1, border_radius=8)
            txt = self.font_sub.render(f"{i + 1}: {label}", True, color)
            screen.blit(txt, txt.get_rect(center=box.center))

        sub = self.font_sub.render("Premi SPAZIO / INVIO per iniziare", True, (255, 255, 255))
        screen.blit(sub, sub.get_rect(center=(WIDTH // 2, HEIGHT // 2 - 8)))

        if num_players == 2:
            hint1_text = "P1: WASD muovi, SPAZIO attacca  •  P2: Frecce muovi, INVIO attacca"
        else:
            hint1_text = "WASD o Frecce muovi, SPAZIO o INVIO attacca  •  difficolta' ribilanciata"
        hint1 = self.font_sm.render(hint1_text, True, (235, 235, 235))
        screen.blit(hint1, hint1.get_rect(center=(WIDTH // 2, HEIGHT // 2 + 26)))
        hint2 = self.font_sm.render("Joypad: levetta/D-Pad muovi, pulsante A attacca  •  P = pausa  •  B = salta livello bonus", True, (235, 235, 235))
        screen.blit(hint2, hint2.get_rect(center=(WIDTH // 2, HEIGHT // 2 + 52)))
        hint3 = self.font_sm.render("T = Tutorial e test joypad", True, (255, 210, 90))
        screen.blit(hint3, hint3.get_rect(center=(WIDTH // 2, HEIGHT // 2 + 84)))

        if high_score > 0:
            hs = self.font_sm.render(f"Record: {high_score}", True, (255, 210, 80))
            screen.blit(hs, hs.get_rect(center=(WIDTH // 2, HEIGHT // 2 + 116)))

    def draw_demo_overlay(self, screen: pygame.Surface, game, high_score: int = 0) -> None:
        """Attract-mode dressing: a blinking 'press any key' prompt and the
        local record — the AI-driven fight itself stays fully visible."""
        ticks = pygame.time.get_ticks()
        if (ticks // 600) % 2 == 0:
            prompt = self.font_sub.render("DEMO — PREMI UN TASTO PER GIOCARE", True, (255, 200, 60))
            screen.blit(prompt, prompt.get_rect(center=(WIDTH // 2, HEIGHT - 30)))
        if high_score > 0:
            hs = self.font_sm.render(f"Record: {high_score}", True, (255, 210, 80))
            screen.blit(hs, hs.get_rect(center=(WIDTH // 2, HEIGHT - 64)))

    def draw_announcements(self, screen: pygame.Surface, game) -> None:
        """Centered stacked announcements (wave banners, kill streaks),
        fading out over the last stretch of their timer."""
        y = int(HEIGHT * 0.30)
        for a in game.announcements:
            font = self.font_sub if a['size'] == 'big' else self.font_sm
            surf = font.render(a['text'], True, a['color'])
            if a['timer'] < 0.4:
                surf.set_alpha(int(255 * a['timer'] / 0.4))
            screen.blit(surf, surf.get_rect(center=(WIDTH // 2, y)))
            y += 36 if a['size'] == 'big' else 28

    def draw_boss_intro(self, screen: pygame.Surface, game) -> None:
        """Boss name card with letterbox bars and a zoom-in, driven by
        game.boss_intro_timer (BOSS_INTRO_DURATION -> 0). The boss name and
        caption come from the game (set by the wave announcement)."""
        from utils.config import BOSS_INTRO_DURATION
        progress = 1.0 - game.boss_intro_timer / BOSS_INTRO_DURATION
        # Letterbox bars slide in quickly, out at the end.
        bar_h = int(70 * min(1.0, progress * 4) * min(1.0, (1.0 - progress) * 4 + 0.001))
        if bar_h > 0:
            pygame.draw.rect(screen, (0, 0, 0), (0, 0, WIDTH, bar_h))
            pygame.draw.rect(screen, (0, 0, 0), (0, HEIGHT - bar_h, WIDTH, bar_h))
        # Name card zooms from 2.2x to 1x, then fades in the last 0.5s.
        zoom = 2.2 - 1.2 * min(1.0, progress * 3)
        base = self.font_title.render(getattr(game, 'boss_intro_name', "TIRANNOSAURO ALFA"),
                                      True, (255, 80, 60))
        w, h = base.get_size()
        card = pygame.transform.scale(base, (int(w * zoom), int(h * zoom)))
        if game.boss_intro_timer < 0.5:
            card.set_alpha(int(255 * game.boss_intro_timer / 0.5))
        screen.blit(card, card.get_rect(center=(WIDTH // 2, HEIGHT // 2 - 40)))
        sub = self.font_sub.render(getattr(game, 'boss_intro_sub', "L'alfa del branco ti aspetta"),
                                   True, (255, 200, 180))
        if progress > 0.25 and game.boss_intro_timer >= 0.5:
            screen.blit(sub, sub.get_rect(center=(WIDTH // 2, HEIGHT // 2 + 30)))

    def draw_celebration_overlay(self, screen: pygame.Surface, game) -> None:
        """Festivity scene after the supreme boss falls: a pulsing champions
        banner over the fireworks and the cheering crowd (the world stays
        fully visible — the party is the spectacle)."""
        ticks = pygame.time.get_ticks()
        pulse = 0.5 + 0.5 * abs(math.sin(ticks / 240.0))
        color = (255, int(190 + 50 * pulse), 60)
        title = self.font_title.render("CAMPIONI DELL'ARENA!", True, color)
        screen.blit(title, title.get_rect(center=(WIDTH // 2, int(HEIGHT * 0.22))))

        sub = self.font_sub.render("Lo Spinosauro Supremo e' stato sconfitto!", True, (255, 240, 220))
        screen.blit(sub, sub.get_rect(center=(WIDTH // 2, int(HEIGHT * 0.22) + 56)))

        if (ticks // 600) % 2 == 0:
            hint = self.font_sm.render("Premi un tasto per continuare", True, (235, 235, 235))
            screen.blit(hint, hint.get_rect(center=(WIDTH // 2, HEIGHT - 30)))

    def draw_bonus_overlay(self, screen: pygame.Surface, game) -> None:
        """Banner shown during a bonus level: minigame name, objective, a
        countdown bar, the per-player tally and the skip hint."""
        bonus = game.bonus
        if bonus is None:
            return
        pulse = 0.5 + 0.5 * abs(math.sin(pygame.time.get_ticks() / 300.0))
        color = (255, int(180 + 40 * pulse), 60)
        title = self.font_sub.render(f"LIVELLO BONUS — {bonus.NAME}", True, color)
        screen.blit(title, title.get_rect(center=(WIDTH // 2, HUD_HEIGHT + 26)))

        obj = self.font_sm.render(bonus.OBJECTIVE, True, (250, 240, 220))
        screen.blit(obj, obj.get_rect(center=(WIDTH // 2, HUD_HEIGHT + 52)))

        bar = pygame.Rect(0, 0, 360, 12)
        bar.center = (WIDTH // 2, HUD_HEIGHT + 76)
        pygame.draw.rect(screen, (0, 0, 0), bar.inflate(4, 4), border_radius=6)
        ratio = bonus.time_left / bonus.TIME_LIMIT if bonus.TIME_LIMIT else 0.0
        fill = bar.copy()
        fill.width = int(bar.width * max(0.0, ratio))
        pygame.draw.rect(screen, (255, 200, 60), fill, border_radius=5)

        tally_parts = [f"P{pid + 1}: {pts}" for pid, pts in sorted(bonus.tally.items())]
        tally = self.font_sm.render("   ".join(tally_parts), True, (255, 230, 160))
        screen.blit(tally, tally.get_rect(center=(WIDTH // 2, HUD_HEIGHT + 98)))

        hint = self.font_sm.render("B = salta il bonus (niente potenziamento)", True, (200, 200, 200))
        screen.blit(hint, hint.get_rect(center=(WIDTH // 2, HEIGHT - 24)))

    def draw_pause_overlay(self, screen: pygame.Surface) -> None:
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 140))
        screen.blit(overlay, (0, 0))
        title = self.font_title.render("PAUSA", True, (255, 200, 60))
        screen.blit(title, title.get_rect(center=(WIDTH // 2, HEIGHT // 2 - 20)))
        hint = self.font_sm.render("Premi P per continuare", True, (255, 255, 255))
        screen.blit(hint, hint.get_rect(center=(WIDTH // 2, HEIGHT // 2 + 25)))

    def draw_victory_overlay(self, screen: pygame.Surface, score: int, high_score: int) -> None:
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 140))
        screen.blit(overlay, (0, 0))
        pulse = 0.5 + 0.5 * abs(math.sin(pygame.time.get_ticks() / 260.0))
        color = (int(255 * (0.7 + 0.3 * pulse)), int(200 * (0.7 + 0.3 * pulse)), 60)

        title = self.font_title.render("ARENA COMPLETATA!", True, color)
        screen.blit(title, title.get_rect(center=(WIDTH // 2, HEIGHT // 2 - 60)))

        new_record = score >= high_score and score > 0
        line = f"Punteggio: {score}" + ("  —  Nuovo record!" if new_record else "")
        score_surf = self.font_sub.render(line, True, (255, 255, 255))
        screen.blit(score_surf, score_surf.get_rect(center=(WIDTH // 2, HEIGHT // 2 - 10)))

        restart = self.font_sm.render("Premi SPAZIO / INVIO per rigiocare", True, (235, 235, 235))
        screen.blit(restart, restart.get_rect(center=(WIDTH // 2, HEIGHT // 2 + 25)))

    def draw_game_over_overlay(self, screen: pygame.Surface, score: int, high_score: int) -> None:
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 160))
        screen.blit(overlay, (0, 0))

        title = self.font_title.render("GAME OVER", True, (220, 70, 70))
        screen.blit(title, title.get_rect(center=(WIDTH // 2, HEIGHT // 2 - 60)))

        new_record = score >= high_score and score > 0
        line = f"Punteggio: {score}" + ("  —  Nuovo record!" if new_record else "")
        score_surf = self.font_sub.render(line, True, (255, 255, 255))
        screen.blit(score_surf, score_surf.get_rect(center=(WIDTH // 2, HEIGHT // 2 - 10)))

        restart = self.font_sm.render("Premi SPAZIO / INVIO per ricominciare", True, (235, 235, 235))
        screen.blit(restart, restart.get_rect(center=(WIDTH // 2, HEIGHT // 2 + 25)))
