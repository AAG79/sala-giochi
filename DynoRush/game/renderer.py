"""Composes a full frame: scrolling world, obstacles, runner and the HUD /
state overlays (ready / game over / pause)."""

import pygame

from utils.config import GROUND_Y, DINO_X, DINO_WIDTH, DASH_COOLDOWN

from game.world import World
from game.ui import UI
from game.dino_runner import DynoRushGame


def draw_scene(screen: pygame.Surface, game: DynoRushGame, world: World, ui: UI,
                high_score: int, paused: bool) -> None:
    theme = game.theme
    world.draw(screen, theme, game.is_night)
    game.spawner.draw(screen)
    _draw_shadow(screen, game)
    game.player.draw(screen)
    for fireball in game.fireballs:
        fireball.draw(screen)
    ui.draw_hud(screen, game.score_int, high_score, theme, game.pace_label,
                1.0 - game.player.dash_cd / DASH_COOLDOWN, game.fireball_ready)

    if paused and game.state == 'running':
        ui.draw_pause_overlay(screen, theme)
    elif game.state == 'ready':
        ui.draw_ready_overlay(screen, theme, high_score)
    elif game.state == 'game_over':
        new_record = game.score_int >= high_score and game.score_int > 0
        ui.draw_game_over_overlay(screen, theme, game.score_int, high_score, new_record)


def _draw_shadow(screen: pygame.Surface, game: DynoRushGame) -> None:
    player = game.player
    height = max(0.0, GROUND_Y - player.feet_y)
    k = max(0.35, 1.0 - height / 220.0)
    w = int(DINO_WIDTH * 1.1 * k)
    shadow = pygame.Surface((w, 10), pygame.SRCALPHA)
    pygame.draw.ellipse(shadow, (0, 0, 0, 80), shadow.get_rect())
    screen.blit(shadow, (int(DINO_X + player.x_offset + DINO_WIDTH / 2 - w / 2), GROUND_Y - 4))
