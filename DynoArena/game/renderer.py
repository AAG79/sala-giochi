"""Composes a full frame: cached arena background (per story phase), the
animated ambient layer, depth-sorted fighters/enemies (lower on the floor
draws on top) with soft shadows, pickups, particles, a vignette, HUD and
state overlays. Applies the screen-shake offset requested by the game.
Also owns presentation extras: spawn telegraph rings, floating combat text,
the low-health red vignette, the lightning flash, crowd reactions and
state-to-state transitions (fade / iris wipe)."""

import math
import random

import pygame

from utils.config import (
    WIDTH, HEIGHT, MAX_HEALTH,
    WAVE_WEATHER, WAVE_THEMES, DEFAULT_THEME, LOW_HEALTH_RATIO,
    TRANSITION_FADE_DURATION, TRANSITION_IRIS_DURATION,
)
from game.arena import draw_background
from game.ambient import AmbientLayer

_ambient = AmbientLayer()
_vignette_cache: pygame.Surface | None = None
_red_vignette_cache: pygame.Surface | None = None
_shake_rng = random.Random()
_prev_state: str | None = None
_transition: dict | None = None


def _get_vignette() -> pygame.Surface:
    """Radial darkening towards the screen edges, cached once."""
    global _vignette_cache
    if _vignette_cache is None:
        _vignette_cache = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        cx, cy = WIDTH / 2, HEIGHT / 2
        max_dist = (cx ** 2 + cy ** 2) ** 0.5
        step = 8
        for y in range(0, HEIGHT, step):
            for x in range(0, WIDTH, step):
                d = (((x - cx) ** 2 + (y - cy) ** 2) ** 0.5) / max_dist
                alpha = int(max(0.0, d - 0.55) * 200)
                if alpha > 0:
                    pygame.draw.rect(_vignette_cache, (10, 5, 10, alpha), (x, y, step, step))
    return _vignette_cache


def _draw_shadow(screen: pygame.Surface, entity) -> None:
    """Soft shadow: two overlapping ellipses with different alpha."""
    rect = entity.rect
    w = int(rect.width * 0.9)
    shadow = pygame.Surface((w, 12), pygame.SRCALPHA)
    pygame.draw.ellipse(shadow, (0, 0, 0, 60), shadow.get_rect())
    pygame.draw.ellipse(shadow, (0, 0, 0, 70), shadow.get_rect().inflate(-w // 3, -4))
    screen.blit(shadow, (int(entity.x - w / 2), int(entity.y - 6)))


def _get_red_vignette() -> pygame.Surface:
    """Red-edged vignette for the low-health warning, cached once."""
    global _red_vignette_cache
    if _red_vignette_cache is None:
        _red_vignette_cache = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        cx, cy = WIDTH / 2, HEIGHT / 2
        max_dist = (cx ** 2 + cy ** 2) ** 0.5
        step = 8
        for y in range(0, HEIGHT, step):
            for x in range(0, WIDTH, step):
                d = (((x - cx) ** 2 + (y - cy) ** 2) ** 0.5) / max_dist
                alpha = int(max(0.0, d - 0.42) * 320)
                if alpha > 0:
                    pygame.draw.rect(_red_vignette_cache, (190, 25, 25, alpha), (x, y, step, step))
    return _red_vignette_cache


def low_health_alpha(players, ticks: int) -> int:
    """Alpha for the pulsing red vignette: 0 when everyone is healthy,
    stronger and faster-pulsing as the weakest player approaches 0 HP."""
    alive = [p for p in players if p.is_alive]
    if not alive:
        return 0
    ratio = min(p.health / MAX_HEALTH for p in alive)
    if ratio >= LOW_HEALTH_RATIO:
        return 0
    severity = 1.0 - ratio / LOW_HEALTH_RATIO
    pulse = 0.5 + 0.5 * math.sin(ticks / (260.0 - 140.0 * severity))
    return int((60 + 120 * pulse) * (0.4 + 0.6 * severity))


def _update_transition(game) -> None:
    """Start a fade (or an iris wipe, entering a bonus level) whenever the
    game state changes."""
    global _prev_state, _transition
    if game.state != _prev_state:
        if _prev_state is not None:
            kind = 'iris' if game.state == 'bonus' else 'fade'
            _transition = {'kind': kind, 'start': pygame.time.get_ticks()}
        _prev_state = game.state


def _draw_transition(screen: pygame.Surface) -> None:
    global _transition
    if _transition is None:
        return
    duration = TRANSITION_IRIS_DURATION if _transition['kind'] == 'iris' else TRANSITION_FADE_DURATION
    t = (pygame.time.get_ticks() - _transition['start']) / 1000.0
    if t >= duration:
        _transition = None
        return
    progress = t / duration
    if _transition['kind'] == 'fade':
        overlay = pygame.Surface(screen.get_size(), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, int(220 * (1.0 - progress))))
        screen.blit(overlay, (0, 0))
        return
    # Iris wipe: black mask with a circular hole growing from the center.
    mask = pygame.Surface(screen.get_size(), pygame.SRCALPHA)
    mask.fill((0, 0, 0, 255))
    radius = int(progress * (WIDTH ** 2 + HEIGHT ** 2) ** 0.5 * 0.6)
    hole = pygame.Surface(screen.get_size(), pygame.SRCALPHA)
    hole.fill((0, 0, 0, 255))
    pygame.draw.circle(hole, (0, 0, 0, 0), (WIDTH // 2, HEIGHT // 2), radius)
    mask.blit(hole, (0, 0), special_flags=pygame.BLEND_RGBA_MIN)
    screen.blit(mask, (0, 0))


def _draw_telegraphs(screen: pygame.Surface, game) -> None:
    """Dust rings warning where enemies are about to spawn."""
    spawner = game.spawner
    if spawner is None:
        return
    ticks = pygame.time.get_ticks()
    for t in spawner.telegraphs:
        progress = 1.0 - max(0.0, t['timer']) / t['total']
        radius = int(34 - 18 * progress)
        pulse = 0.5 + 0.5 * math.sin(ticks / 90.0)
        alpha = int(90 + 110 * pulse)
        ring = pygame.Surface((radius * 2 + 8, radius * 2 + 8), pygame.SRCALPHA)
        center = (radius + 4, radius + 4)
        pygame.draw.circle(ring, (220, 120, 70, alpha), center, radius, 3)
        pygame.draw.circle(ring, (60, 35, 25, int(alpha * 0.5)), center, max(1, radius - 6))
        screen.blit(ring, (int(t['x'] - center[0]), int(t['y'] - center[1])))


def _wave_theme(game) -> str:
    """Each wave has its own arena palette (config.WAVE_THEMES): a day-cycle
    journey from dawn to the supreme boss's inferno."""
    spawner = game.spawner
    if spawner is None or game.state in ('ready', 'tutorial'):
        return DEFAULT_THEME
    return WAVE_THEMES.get(spawner.wave_index, 'inferno')


def draw_scene(screen: pygame.Surface, game, ui, high_score: int, paused: bool,
               joysticks: list = None, num_players: int = 2) -> None:
    theme = _wave_theme(game)
    _ambient.weather = (WAVE_WEATHER.get(game.spawner.wave_index)
                        if game.state in ('running', 'bonus', 'demo') and game.spawner else None)
    _ambient.ash_enabled = (game.state in ('running', 'demo') and game.spawner is not None
                            and game.spawner.wave_index >= game.spawner.total_waves - 1)
    _ambient.ash_boost = game.boss_intro_timer > 0
    if game.crowd_event:
        _ambient.crowd_react(game.crowd_event)
        game.crowd_event = None

    shake_x = shake_y = 0
    if game.shake_timer > 0 and game.shake_amplitude > 0:
        amp = game.shake_amplitude * min(1.0, game.shake_timer / 0.15)
        shake_x = _shake_rng.uniform(-amp, amp)
        shake_y = _shake_rng.uniform(-amp, amp)

    world = pygame.Surface(screen.get_size()) if (shake_x or shake_y) else screen

    draw_background(world, theme)
    _ambient.draw(world)

    if game.state == 'bonus' and game.bonus is not None:
        game.bonus.draw_under(world)
    elif game.hazards:
        game.hazards.draw_under(world)

    _draw_telegraphs(world, game)

    entities = list(game.players) + list(game.enemies)
    entities.sort(key=lambda e: e.depth)

    for entity in entities:
        _draw_shadow(world, entity)
    for entity in entities:
        entity.draw(world)

    for pickup in game.pickups:
        pickup.draw(world)

    if game.state == 'bonus' and game.bonus is not None:
        game.bonus.draw_over(world)

    game.effects.draw(world)

    game.float_texts.draw(world)

    world.blit(_get_vignette(), (0, 0))

    # Low-health warning: pulsing red edges over the world.
    red_alpha = low_health_alpha(game.players, pygame.time.get_ticks())
    if red_alpha:
        red = _get_red_vignette().copy()
        red.set_alpha(red_alpha)
        world.blit(red, (0, 0))

    # Lightning flash from the weather layer.
    if _ambient.flash_alpha > 0:
        flash = pygame.Surface(screen.get_size(), pygame.SRCALPHA)
        flash.fill((255, 255, 255, int(_ambient.flash_alpha)))
        world.blit(flash, (0, 0))

    if world is not screen:
        screen.blit(world, (int(shake_x), int(shake_y)))

    ui.draw_hud(screen, game)
    ui.draw_announcements(screen, game)
    if game.boss_intro_timer > 0:
        ui.draw_boss_intro(screen, game)

    if paused and game.state == 'running':
        ui.draw_pause_overlay(screen)
    elif game.state == 'tutorial':
        ui.draw_tutorial_overlay(screen, game, joysticks or [])
    elif game.state == 'bonus':
        ui.draw_bonus_overlay(screen, game)
    elif game.state == 'demo':
        ui.draw_demo_overlay(screen, game, high_score)
    elif game.state == 'celebration':
        ui.draw_celebration_overlay(screen, game)
    elif game.state == 'ready':
        ui.draw_ready_overlay(screen, high_score, num_players)
    elif game.state == 'victory':
        ui.draw_victory_overlay(screen, game.score, high_score)
    elif game.state == 'game_over':
        ui.draw_game_over_overlay(screen, game.score, high_score)

    _update_transition(game)
    _draw_transition(screen)


def update_ambient(dt: float) -> list:
    """Advance the ambient layer; returns one-shot events (e.g. 'thunder')
    for the main loop to route to the sound manager."""
    return _ambient.update(dt)
