"""DynoCatcher: prototipo Pygame autonomo, senza audio obbligatorio."""

import logging
import math
from pathlib import Path

import pygame

from audio import Audio
from dino_art import make_sprites
from game import (Campaign, Input, WIDTH, HEIGHT, GROUND, CALM_MAX, LEVELS,
                  CAPTURE_DURATION, ATTACK_TIME, MAX_ENERGY, POTION_X)

ROOT = Path(__file__).resolve().parent
DEADZONE = 0.3
PAD_ATTACK, PAD_JUMP, PAD_CAPTURE, PAD_MUTE, PAD_EXIT, PAD_PAUSE = 0, 1, 2, 3, 6, 7
LAB_COLUMNS = 7
LAB_CELL_WIDTH, LAB_CELL_HEIGHT = 132, 108


def lab_cell(index):
    return pygame.Rect(18 + (index % LAB_COLUMNS) * LAB_CELL_WIDTH,
                       88 + (index // LAB_COLUMNS) * LAB_CELL_HEIGHT,
                       LAB_CELL_WIDTH, LAB_CELL_HEIGHT)


def wrap_lab_name(name, font, max_width):
    lines = []
    current = ""
    for word in name.split():
        candidate = f"{current} {word}" if current else word
        if current and font.size(candidate)[0] > max_width:
            lines.append(current)
            current = word
        else:
            current = candidate
    if current:
        lines.append(current)
    return lines


def viewport_size(screen_size):
    screen_width, screen_height = screen_size
    if screen_width <= 0 or screen_height <= 0:
        raise ValueError("Dimensioni schermo non valide")
    if screen_width * HEIGHT <= screen_height * WIDTH:
        return screen_width, max(1, screen_width * HEIGHT // WIDTH)
    return max(1, screen_height * WIDTH // HEIGHT), screen_height


class Display:
    def __init__(self):
        self.screen = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
        self.canvas = pygame.Surface((WIDTH, HEIGHT)).convert()
        self.size = viewport_size(self.screen.get_size())
        self.rect = pygame.Rect((0, 0), self.size)
        self.rect.center = self.screen.get_rect().center
        self.scaled = pygame.Surface(self.size, 0, self.screen)
        self.screen.fill((0, 0, 0))

    def present(self):
        pygame.transform.scale(self.canvas, self.size, self.scaled)
        self.screen.blit(self.scaled, self.rect)
        pygame.display.flip()


class Gamepad:
    """Un solo controller attivo, con riconnessione come negli altri giochi Dyno."""

    def __init__(self):
        pygame.joystick.init()
        self.joystick = None
        self.instance_id = None
        self.hat_up = False
        self.find()

    def find(self, exclude=None):
        self.joystick = None
        self.instance_id = None
        self.hat_up = False
        for index in range(pygame.joystick.get_count()):
            try:
                joystick = pygame.joystick.Joystick(index)
                joystick.init()
                instance_id = joystick.get_instance_id()
                if instance_id == exclude:
                    continue
                if (joystick.get_numbuttons() < 3 or
                        not (joystick.get_numaxes() or joystick.get_numhats())):
                    logging.info("Dispositivo non adatto ignorato: %s", joystick.get_name())
                    continue
                self.joystick = joystick
                self.instance_id = instance_id
                logging.info("Joypad connesso: %s", joystick.get_name())
                break
            except pygame.error as error:
                logging.warning("Impossibile inizializzare il joypad %s: %s", index, error)

    def handle_device_event(self, event):
        if event.type == pygame.JOYDEVICEADDED and self.joystick is None:
            self.find()
        elif event.type == pygame.JOYDEVICEREMOVED and event.instance_id == self.instance_id:
            self.find(exclude=event.instance_id)

    def button(self, event):
        if (event.type == pygame.JOYBUTTONDOWN and self.joystick is not None
                and event.instance_id == self.instance_id):
            return event.button
        return None

    def movement(self):
        if self.joystick is None:
            return 0, False
        try:
            axis = self.joystick.get_axis(0) if self.joystick.get_numaxes() else 0
            hat_x, hat_y = self.joystick.get_hat(0) if self.joystick.get_numhats() else (0, 0)
        except pygame.error as error:
            logging.warning("Lettura joypad fallita: %s", error)
            self.find(exclude=self.instance_id)
            return 0, False
        direction = hat_x if hat_x else (1 if axis > DEADZONE else -1 if axis < -DEADZONE else 0)
        jump = hat_y > 0 and not self.hat_up
        self.hat_up = hat_y > 0
        return direction, jump


def load_luk_frames():
    images, bounds = {}, None
    for action, count in (("idle", 4), ("walk", 6), ("attack", 4), ("throw", 6)):
        images[action] = []
        for index in range(count):
            path = ROOT / "assets" / "luk_blender" / f"{action}_{index:02}.png"
            image = pygame.image.load(str(path)).convert_alpha()
            rect = image.get_bounding_rect()
            if image.get_size() != (256, 256) or not rect.width or not rect.height:
                raise ValueError(f"Fotogramma Doc Luk non valido: {path}")
            bounds = rect if bounds is None else bounds.union(rect)
            images[action].append(image)
    scale = min(120 / bounds.width, 155 / bounds.height)
    size = (round(bounds.width * scale), round(bounds.height * scale))
    result = {}
    for action, frames in images.items():
        left, right = [], []
        for image in frames:
            sprite = pygame.Surface((120, 155), pygame.SRCALPHA).convert_alpha()
            resized = pygame.transform.smoothscale(image.subsurface(bounds), size)
            sprite.blit(resized, resized.get_rect(midbottom=(60, 155)))
            left.append(sprite)
            right.append(pygame.transform.flip(sprite, True, False))
        result[action] = {"left": left, "right": right}
    return result


def dinosaur_frame(game, animations):
    direction = "right" if game.enemy_facing == 1 else "left"
    if game.capture_timer > 0:
        action = "capture"
        progress = 1 - game.capture_timer / CAPTURE_DURATION
        index = min(5, max(0, int(progress * 6)))
    else:
        action = "walk" if game.enemy_motion else "idle"
        index = int(game.time * (8 if action == "walk" else 4)) % len(animations[action][direction])
    return animations[action][direction][index]


def luk_frame(game, animations, moving=False):
    direction = "right" if game.facing == 1 else "left"
    if game.capture_timer > 0:
        action = "throw"
        progress = 1 - game.capture_timer / CAPTURE_DURATION
        index = min(5, max(0, int(progress * 6)))
    elif game.attack_elapsed is not None:
        action = "attack"
        index = min(3, int(game.attack_elapsed / ATTACK_TIME * 4))
    else:
        action = "walk" if moving and game.state == "playing" else "idle"
        index = int(game.time * (8 if action == "walk" else 4)) % len(animations[action][direction])
    return animations[action][direction][index]


class Renderer:
    def __init__(self, screen):
        self.screen = screen
        self.font = pygame.font.Font(None, 27)
        self.small = pygame.font.Font(None, 22)
        self.lab_font = pygame.font.Font(None, 20)
        self.large = pygame.font.Font(None, 48)
        self.luk = load_luk_frames()
        self.dinosaurs = make_sprites(LEVELS)
        self.background = self.make_background()

    def make_background(self):
        surface = pygame.Surface((WIDTH, HEIGHT))
        surface.fill((169, 220, 218))
        pygame.draw.circle(surface, (255, 237, 177), (780, 95), 45)
        pygame.draw.polygon(surface, (119, 177, 152), [(0, 330), (180, 160), (350, 330)])
        pygame.draw.polygon(surface, (94, 157, 131), [(260, 330), (520, 195), (760, 330)])
        pygame.draw.polygon(surface, (113, 171, 141), [(620, 330), (820, 180), (960, 310), (960, 340)])
        pygame.draw.rect(surface, (102, 158, 96), (0, 315, WIDTH, 125))
        pygame.draw.rect(surface, (111, 95, 68), (0, GROUND, WIDTH, HEIGHT - GROUND))
        pygame.draw.line(surface, (214, 193, 139), (0, GROUND), (WIDTH, GROUND), 5)
        return surface

    def text(self, text, x, y, font=None, color=(30, 48, 48), center=False):
        image = (font or self.font).render(text, True, color)
        rect = image.get_rect(center=(x, y)) if center else image.get_rect(topleft=(x, y))
        self.screen.blit(image, rect)

    def draw(self, game, moving=False, paused=False, level_number=1):
        s = self.screen
        s.blit(self.background, (0, 0))
        px, py = round(game.player_x), round(game.player_y)
        ex = round(game.enemy_x)
        if game.potion_available:
            self.draw_potion()
        pygame.draw.ellipse(s, (74, 105, 68), (px - 34, GROUND - 7, 68, 16))
        pygame.draw.ellipse(s, (74, 105, 68), (ex - 48, GROUND - 7, 96, 16))
        image = luk_frame(game, self.luk, moving)
        if game.invulnerable <= 0 or int(game.invulnerable * 10) % 2:
            s.blit(image, image.get_rect(midbottom=(px, py)))
        self.draw_dino(game)
        if game.attack_elapsed is not None:
            start = px + game.facing * 28
            pygame.draw.circle(s, (255, 234, 138), (start + game.facing * 30, py - 70), 19, 4)
        if game.enemy_state == "warning":
            self.text("!", ex, GROUND - 175, self.large, (191, 71, 41), True)
        if game.capture_timer > 0:
            self.draw_net(game)
        pygame.draw.rect(s, (245, 249, 229), (18, 15, 330, 105), border_radius=8)
        self.text("Doc Luk  -  DEBUG: protetto" if game.unlimited_lives else "Doc Luk", 30, 22)
        self.text(f"Vita {game.energy}/{MAX_ENERGY}", 30, 53, self.small)
        pygame.draw.rect(s, (173, 193, 170), (190, 54, 140, 16), border_radius=4)
        pygame.draw.rect(s, (215, 83, 75), (190, 54, round(140 * game.energy / MAX_ENERGY), 16), border_radius=4)
        self.text("Calma dinosauro", 30, 82, self.small)
        pygame.draw.rect(s, (173, 193, 170), (190, 83, 140, 16), border_radius=4)
        pygame.draw.rect(s, (72, 174, 139), (190, 83, round(140 * game.calm / CALM_MAX), 16), border_radius=4)
        self.text("Tastiera: A/D o frecce muovi  |  W/SU salta  |  SPAZIO distrai  |  C cattura", WIDTH // 2, 472, self.small, (255, 255, 235), True)
        self.text("Joypad: levetta/croce muovi  |  0 distrai  |  1/su salta  |  2 cattura", WIDTH // 2, 495, self.small, (255, 255, 235), True)
        self.text("P/7: pausa   |   M/3: audio   |   ESC/6: esci", WIDTH // 2, 518, self.small, (255, 255, 235), True)
        self.text(f"Livello {level_number}/{len(LEVELS)} - {game.level.name}", WIDTH - 180, 30, self.small, (30, 48, 48), True)
        self.text("Carnivoro: aggressivo" if game.level.diet == "carnivore" else "Erbivoro: sfuggente",
                  WIDTH - 180, 54, self.small, (30, 48, 48), True)
        if game.message_timer > 0 and game.state == "playing":
            self.text(game.message, WIDTH // 2, 115, self.font, (38, 67, 55), True)
        if game.state != "playing" or paused:
            overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            overlay.fill((12, 36, 34, 165))
            s.blit(overlay, (0, 0))
            title = "PAUSA" if paused else ("CATTURA SICURA!" if game.state == "won" else "DOC LUK SI RITIRA")
            self.text(title, WIDTH // 2, 215, self.large, (255, 255, 236), True)
            subtitle = "P/7: riprendi" if paused else "R/0: ricomincia    ESC/6: esci"
            self.text(subtitle, WIDTH // 2, 257, self.font, (255, 255, 236), True)
            if game.state == "won" and not paused:
                self.text("Il dinosauro e' al sicuro, pronto per essere studiato.", WIDTH // 2, 292, self.small, (255, 255, 236), True)

    def draw_dino(self, game):
        x, y = round(game.enemy_x), GROUND
        animations = self.dinosaurs.arena(game.level.species)
        image = dinosaur_frame(game, animations)
        self.screen.blit(image, image.get_rect(midbottom=(x, y)))
        if game.enemy_state == "stunned":
            self.text("*  *", x, y - 175, self.font, (255, 243, 163), True)

    def draw_potion(self):
        x, y = POTION_X, GROUND
        self.text("+1 VITA", x, y - 51, self.small, (245, 255, 235), True)
        pygame.draw.rect(self.screen, (48, 86, 75), (x - 6, y - 38, 12, 8), border_radius=2)
        pygame.draw.rect(self.screen, (245, 245, 225), (x - 13, y - 31, 26, 29), border_radius=6)
        pygame.draw.rect(self.screen, (207, 72, 76), (x - 10, y - 24, 20, 19), border_radius=4)
        pygame.draw.line(self.screen, (255, 255, 245), (x - 5, y - 15), (x + 5, y - 15), 3)
        pygame.draw.line(self.screen, (255, 255, 245), (x, y - 20), (x, y - 10), 3)

    def draw_net(self, game):
        progress = 1 - game.capture_timer / CAPTURE_DURATION
        travel = min(1.0, max(0.0, progress / .6))
        start_x = game.player_x + game.facing * 28
        start_y = game.player_y - 85
        x = round(start_x + (game.enemy_x - start_x) * travel)
        y = round(start_y + (GROUND - 80 - start_y) * travel)
        width, height = round(20 + 108 * travel), round(20 + 130 * travel)
        rect = pygame.Rect(0, 0, width, height)
        rect.center = (x, y)
        color = (118, 207, 220)
        pygame.draw.ellipse(self.screen, color, rect, 3)
        for fraction in (-.6, -.3, 0, .3, .6):
            offset_x = round(width * fraction / 2)
            offset_y = round(height * fraction / 2)
            span_y = round(height * math.sqrt(1 - fraction * fraction) / 2)
            span_x = round(width * math.sqrt(1 - fraction * fraction) / 2)
            pygame.draw.line(self.screen, color, (x + offset_x, y - span_y), (x + offset_x, y + span_y), 2)
            pygame.draw.line(self.screen, color, (x - span_x, y + offset_y), (x + span_x, y + offset_y), 2)

    def draw_campaign(self, campaign):
        self.screen.blit(self.background, (0, 0))
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((12, 36, 34, 185))
        self.screen.blit(overlay, (0, 0))
        white = (255, 255, 236)
        if campaign.state == "splash":
            self.text("DYNO CATCHER", WIDTH // 2, 110, self.large, white, True)
            pose = self.luk["idle"]["right"][0]
            self.screen.blit(pose, pose.get_rect(midbottom=(180, 400)))
            self.text("Doc Luk parte per una spedizione paleontologica!", WIDTH // 2, 205, self.font, white, True)
            self.text("Calma i dinosauri e portali al campo in sicurezza.", WIDTH // 2, 240, self.font, white, True)
            self.text("INVIO / SPAZIO / joypad 0: inizia", WIDTH // 2, 330, self.font, white, True)
        else:
            title = {"collection": "LABORATORIO",
                     "complete": "SPEDIZIONE COMPLETATA!",
                     "lost": "SPEDIZIONE INTERROTTA"}[campaign.state]
            self.text(title, WIDTH // 2, 36, self.large, white, True)
            self.text(f"Catture: {len(campaign.captured)}/{len(LEVELS)}",
                      WIDTH // 2, 70, self.font, white, True)
            for index, level in enumerate(campaign.captured):
                cell = lab_cell(index)
                cage = pygame.Rect(cell.x + 3, cell.y, cell.width - 6, 72)
                pygame.draw.rect(self.screen, (214, 200, 154), cage, border_radius=5)
                sprite = self.dinosaurs.cage(level.species)
                self.screen.blit(sprite, sprite.get_rect(midbottom=(cage.centerx, cage.bottom - 2)))
                for bar in range(3):
                    x = cage.x + 10 + bar * 51
                    pygame.draw.line(self.screen, (73, 92, 83),
                                     (x, cage.y + 5), (x, cage.bottom - 5), 2)
                pygame.draw.rect(self.screen, (73, 92, 83), cage, 3, border_radius=5)
                for line_number, line in enumerate(wrap_lab_name(level.name, self.lab_font, cell.width - 6)):
                    self.text(line, cell.centerx, cell.y + 79 + line_number * 15,
                              self.lab_font, white, True)
            if not campaign.captured:
                self.text("Nessuna cattura in questa spedizione.", WIDTH // 2, 250, self.font, white, True)
            if campaign.state == "collection":
                next_level = LEVELS[campaign.index + 1]
                message = f"Prossimo incontro: {next_level.name} - {next_level.habitat}"
                self.text(message, WIDTH // 2, 445, self.font, white, True)
                prompt = "INVIO / SPAZIO / joypad 0: continua"
            else:
                prompt = "R / INVIO / SPAZIO / joypad 0: nuova spedizione"
            self.text(prompt, WIDTH // 2, 478, self.font, white, True)
        self.text("M / joypad 3: audio on/off     ESC / joypad 6: esci", WIDTH // 2, 510, self.small, white, True)


def main():
    pygame.mixer.pre_init(22050, -16, 1, 512, allowedchanges=0)
    pygame.init()
    try:
        display = Display()
        pygame.display.set_caption("DynoCatcher")
        renderer = Renderer(display.canvas)
        clock = pygame.time.Clock()
        campaign = Campaign()
        audio = Audio()
        gamepad = Gamepad()
        paused = False
        running = True
        while running:
            dt = clock.tick(60) / 1000.0
            jump = attack = capture = False
            transitioned = False
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                elif event.type in (pygame.JOYDEVICEADDED, pygame.JOYDEVICEREMOVED):
                    gamepad.handle_device_event(event)
                elif event.type == pygame.JOYBUTTONDOWN:
                    button = gamepad.button(event)
                    if button == PAD_EXIT:
                        running = False
                    elif button == PAD_MUTE:
                        audio.toggle()
                    elif button == PAD_ATTACK and campaign.state != "playing" and not transitioned:
                        campaign.confirm()
                        audio.play("confirm")
                        paused = False
                        transitioned = True
                    elif button == PAD_PAUSE and campaign.state == "playing" and not transitioned:
                        paused = not paused
                    elif not paused and campaign.state == "playing" and not transitioned:
                        jump = jump or button == PAD_JUMP
                        attack = attack or button == PAD_ATTACK
                        capture = capture or button == PAD_CAPTURE
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        running = False
                    elif event.key == pygame.K_m:
                        audio.toggle()
                    elif (event.key in (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE, pygame.K_r)
                          and campaign.state != "playing" and not transitioned):
                        campaign.confirm()
                        audio.play("confirm")
                        paused = False
                        transitioned = True
                    elif event.key == pygame.K_p and campaign.state == "playing" and not transitioned:
                        paused = not paused
                    elif not paused and campaign.state == "playing" and not transitioned:
                        jump = jump or event.key in (pygame.K_w, pygame.K_UP)
                        attack = attack or event.key == pygame.K_SPACE
                        capture = capture or event.key == pygame.K_c
            keys = pygame.key.get_pressed()
            keyboard_move = int(keys[pygame.K_d] or keys[pygame.K_RIGHT]) - int(keys[pygame.K_a] or keys[pygame.K_LEFT])
            pad_move, pad_jump = gamepad.movement()
            move = max(-1, min(1, keyboard_move + pad_move))
            jump = jump or pad_jump
            if campaign.state == "playing":
                if not paused and not transitioned:
                    campaign.update(dt, Input(move, jump, attack, capture))
                    for sound in campaign.game.sounds:
                        audio.play(sound)
                    campaign.game.sounds.clear()
                if campaign.state == "playing":
                    renderer.draw(campaign.game, moving=bool(move), paused=paused, level_number=campaign.index + 1)
                else:
                    renderer.draw_campaign(campaign)
            else:
                renderer.draw_campaign(campaign)
            display.present()
    finally:
        pygame.quit()


if __name__ == "__main__":
    main()
