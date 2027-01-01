"""Shared procedural dinosaur drawing — no external art assets.

`draw_dino()` composes a readable dino silhouette from a handful of
primitives (oval body, separate head with snout, tail opposite to the
facing direction, little legs) and applies the combat poses used by both
players and enemies: walk cycle, squash & stretch on attack, roll rotation
on dodge, white hit flash. Everything is drawn into a local surface and
blitted, so poses are just surface transforms."""

import math

import pygame

C_WHITE = (255, 255, 255)
C_BLACK = (0, 0, 0)


def _rot(points: list, angle: float) -> list:
    """Rotate (x, y) points around the origin by `angle` radians."""
    c, s = math.cos(angle), math.sin(angle)
    return [(x * c - y * s, x * s + y * c) for x, y in points]


def draw_dino(screen: pygame.Surface, x: float, y: float, w: int, h: int,
              color: tuple, belly: tuple, accent: tuple, *,
              facing: tuple = (0.0, -1.0), anim_frame: int = 0,
              moving: bool = False, pose: str = 'idle',
              pose_t: float = 0.0, flash: bool = False, alpha: int = 255,
              tail_len: float = 1.0, head_scale: float = 1.0,
              spikes: bool = False, tiny_arms: bool = False,
              sail: bool = False, dead: bool = False) -> None:
    """Draw a dinosaur anchored at its feet point (x, y).

    pose: 'idle' | 'windup' | 'attack' | 'stagger' | 'dodge'
    pose_t: progress within the pose (dodge uses it as roll rotation).
    """
    fx, fy = facing
    side = 1 if fx >= 0 else -1  # horizontal look direction

    # --- pose transforms -------------------------------------------------
    scale_x = scale_y = 1.0
    rotation = 0.0
    if pose == 'windup':
        scale_x, scale_y = 1.12, 0.86          # squash before the strike
    elif pose == 'attack':
        scale_x, scale_y = 0.88, 1.14          # stretch into the hit
    elif pose == 'stagger':
        rotation = -0.12 * side                # reeling backwards
    elif pose == 'dodge':
        rotation = pose_t * 2 * math.pi * side  # full combat roll

    sw = max(4, int(w * scale_x))
    sh = max(4, int(h * scale_y))
    pad = int(max(sw, sh) * 0.6) + 8
    surf = pygame.Surface((sw + pad * 2, sh + pad * 2), pygame.SRCALPHA)
    local = pygame.Rect(pad, pad, sw, sh)

    body_color = C_WHITE if flash else color

    if dead:
        # Knocked out: grey body lying flat with X eyes.
        lying = pygame.Rect(pad, pad + sh - int(sh * 0.45), sw, int(sh * 0.45))
        pygame.draw.ellipse(surf, (90, 90, 90, alpha), lying)
        pygame.draw.ellipse(surf, (*C_BLACK, alpha), lying, 2)
        ex = lying.centerx + side * sw // 4
        ey = lying.top + 8
        for ox in (-7, 7):
            cx, cy = ex + ox, ey
            pygame.draw.line(surf, (*C_BLACK, alpha), (cx - 4, cy - 4), (cx + 4, cy + 4), 2)
            pygame.draw.line(surf, (*C_BLACK, alpha), (cx - 4, cy + 4), (cx + 4, cy - 4), 2)
        out = surf
    else:
        # --- tail (behind the body, opposite to facing) ---
        tail_w = int(sw * 0.34 * tail_len)
        tail_h = int(sh * 0.20 * tail_len)
        if tail_w > 4 and tail_h > 3:
            tail_pts = [
                (local.centerx - side * sw // 3, local.centery + sh // 6),
                (local.centerx - side * (sw // 2 + tail_w), local.centery - tail_h // 2),
                (local.centerx - side * sw // 3, local.centery + sh // 3),
            ]
            pygame.draw.polygon(surf, (*body_color, alpha), tail_pts)

        # --- legs: alternate while walking ---
        leg_h = max(4, sh // 6)
        leg_w = max(4, sw // 6)
        leg_y = local.bottom - leg_h
        swing = 0
        if moving:
            swing = (leg_h // 2 + 2) if anim_frame else -(leg_h // 2 + 2)
        for i, lx in enumerate((local.left + sw // 5, local.right - sw // 5 - leg_w)):
            offset = swing if i == 0 else -swing
            pygame.draw.rect(surf, (*body_color, alpha),
                             (lx, leg_y + (abs(offset) if not moving else max(0, offset)), leg_w, leg_h),
                             border_radius=3)

        # --- body ---
        pygame.draw.ellipse(surf, (*body_color, alpha), local)
        belly_rect = local.inflate(-sw // 3, -sh // 3).move(side * sw // 10, sh // 12)
        pygame.draw.ellipse(surf, (*belly, alpha), belly_rect)
        pygame.draw.ellipse(surf, (*accent, alpha), local, 2)

        # --- dorsal spikes (brutes/boss) ---
        if spikes:
            for i in range(3):
                sx = local.left + int(sw * (0.25 + 0.22 * i))
                sy = local.top + int(sh * 0.12)
                pygame.draw.polygon(surf, (*accent, alpha), [
                    (sx - 6, sy + 6), (sx, sy - 8), (sx + 6, sy + 6),
                ])

        # --- dorsal sail (supreme boss): a half-disc fan on the back ---
        if sail:
            cx = local.centerx - side * sw // 8
            cy = local.top + int(sh * 0.25)
            radius = int(sh * 0.42)
            fan = [(cx, cy)]
            for step in range(9):
                a = math.pi + step * math.pi / 8  # upper half-circle
                fan.append((cx + math.cos(a) * radius, cy + math.sin(a) * radius))
            pygame.draw.polygon(surf, (*accent, alpha), fan)
            inner = [(cx, cy)]
            for step in range(9):
                a = math.pi + step * math.pi / 8
                inner.append((cx + math.cos(a) * radius * 0.7, cy + math.sin(a) * radius * 0.7))
            pygame.draw.polygon(surf, (*body_color, alpha), inner)

        # --- head: separate, on the facing side, slightly above the body ---
        hw = int(sw * 0.52 * head_scale)
        hh = int(sh * 0.42 * head_scale)
        hw = min(hw, int(sw * 0.72))  # keep the head attached to the body
        hh = min(hh, int(sh * 0.60))
        hx = local.centerx + side * (sw // 2 - hw // 6) - hw // 2
        hy = local.top - int(hh * 0.15)  # head overlaps the body more: compact silhouette
        head = pygame.Rect(hx, hy, hw, hh)
        pygame.draw.ellipse(surf, (*body_color, alpha), head)
        pygame.draw.ellipse(surf, (*accent, alpha), head, 2)
        # snout
        snout = pygame.Rect(0, 0, int(hw * 0.55), int(hh * 0.5))
        snout.midleft = (head.centerx + side * hw // 3, head.centery + hh // 8)
        pygame.draw.ellipse(surf, (*body_color, alpha), snout)
        pygame.draw.ellipse(surf, (*accent, alpha), snout, 1)
        # nostril
        pygame.draw.circle(surf, (*C_BLACK, alpha),
                           (snout.centerx + side * snout.width // 3, snout.centery), 2)
        # eye (looks toward facing; clamped inside the head)
        eye_r = max(3, hh // 6)
        eye_x = head.centerx + side * hw // 6
        eye_y = head.top + int(hh * 0.32) + int(fy * 2)
        eye_x = max(head.left + eye_r, min(head.right - eye_r, eye_x))
        eye_y = max(head.top + eye_r, min(head.bottom - eye_r, eye_y))
        pygame.draw.circle(surf, (*C_WHITE, alpha), (eye_x, eye_y), eye_r)
        pygame.draw.circle(surf, (*C_BLACK, alpha), (eye_x + side * 2, eye_y), max(2, hh // 11))

        # --- tiny arms (boss T-Rex gag) ---
        if tiny_arms:
            arm_x = local.centerx + side * sw // 4
            arm_y = local.centery
            pygame.draw.line(surf, (*body_color, alpha), (arm_x, arm_y),
                             (arm_x + side * 8, arm_y + 6), 3)

        out = surf

    if rotation:
        out = pygame.transform.rotate(out, -math.degrees(rotation))

    rect = out.get_rect(center=(int(x), int(y - sh // 2)))
    screen.blit(out, rect.topleft)
    # Return the blit rect plus the head's screen-space top edge, so callers
    # can anchor overlays (health bars, horns) to the drawn silhouette.
    head_top = rect.top + (hy - pad) if not dead else rect.top
    return rect, head_top
