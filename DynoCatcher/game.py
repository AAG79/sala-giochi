"""Regole indipendenti dal rendering per il prototipo DynoCatcher."""

from dataclasses import dataclass

WIDTH, HEIGHT = 960, 540
GROUND = 440
LEFT, RIGHT = 45, WIDTH - 45
PLAYER_SPEED = 245.0
GRAVITY = 1250.0
JUMP_SPEED = 490.0
ATTACK_TIME = 0.42
ATTACK_ACTIVE = (0.12, 0.25)
ATTACK_RANGE = 112
CAPTURE_RANGE = 125
CALM_MAX = 100
UNLIMITED_LIVES = True
CAPTURE_DURATION = 0.8
MAX_ENERGY = 3
POTION_X = WIDTH // 2
POTION_RADIUS = 30
HERBIVORE_FLEE_RANGE = 160
HERBIVORE_FLEE_TIME = 0.6
HERBIVORE_REST_TIME = 1.2


@dataclass(frozen=True)
class Level:
    name: str
    habitat: str
    color: tuple
    speed: float
    warning: float
    species: str
    diet: str


LEVELS = (
    Level("Raptor delle felci", "Foresta verde", (114, 166, 100), 95.0, 0.65, "raptor", "carnivore"),
    Level("Triceratopo delle dune", "Valle dorata", (205, 157, 83), 125.0, 0.58, "triceratops", "herbivore"),
    Level("Stegosauro delle rocce", "Altopiano azzurro", (111, 153, 182), 155.0, 0.50, "stegosaurus", "herbivore"),
    Level("Tirannosauro", "Bosco antico", (181, 124, 99), 110.0, 0.62, "tyrannosaurus", "carnivore"),
    Level("Spinosauro", "Fiume", (94, 151, 165), 125.0, 0.58, "spinosaurus", "carnivore"),
    Level("Parasaurolofo", "Laguna", (185, 143, 175), 115.0, 0.62, "parasaurolophus", "herbivore"),
    Level("Anchilosauro", "Pianura", (153, 152, 100), 100.0, 0.65, "ankylosaurus", "herbivore"),
    Level("Brachiosauro", "Foresta alta", (133, 174, 136), 105.0, 0.60, "brachiosaurus", "herbivore"),
    Level("Diplodoco", "Valle dei fiumi", (149, 166, 180), 110.0, 0.60, "diplodocus", "herbivore"),
    Level("Pachicefalosauro", "Collina", (184, 146, 117), 125.0, 0.55, "pachycephalosaurus", "herbivore"),
    Level("Dilofosauro", "Bosco umido", (151, 174, 102), 130.0, 0.56, "dilophosaurus", "carnivore"),
    Level("Allosauro", "Gola rossa", (181, 116, 108), 135.0, 0.55, "allosaurus", "carnivore"),
    Level("Carnotauro", "Savana", (187, 133, 98), 145.0, 0.54, "carnotaurus", "carnivore"),
    Level("Iguanodonte", "Prateria", (135, 174, 111), 120.0, 0.58, "iguanodon", "herbivore"),
    Level("Deinonico", "Sottobosco", (153, 141, 175), 150.0, 0.53, "deinonychus", "carnivore"),
    Level("Stiracosauro", "Pianura fiorita", (200, 151, 130), 120.0, 0.58, "styracosaurus", "herbivore"),
    Level("Kentrosauro", "Bosco di pietra", (123, 151, 168), 125.0, 0.57, "kentrosaurus", "herbivore"),
    Level("Amargasauro", "Valle nascosta", (149, 175, 143), 115.0, 0.60, "amargasaurus", "herbivore"),
    Level("Gallimimo", "Pianura aperta", (205, 172, 115), 150.0, 0.52, "gallimimus", "herbivore"),
    Level("Uranosauro", "Oasi", (112, 166, 153), 140.0, 0.55, "ouranosaurus", "herbivore"),
    Level("Eterodontosauro", "Bosco di felci", (184, 142, 93), 130.0, 0.57, "heterodontosaurus", "herbivore"),
)
@dataclass
class Input:
    move: int = 0
    jump: bool = False
    attack: bool = False
    capture: bool = False


class Game:
    def __init__(self, unlimited_lives=UNLIMITED_LIVES, level=LEVELS[0]):
        self.unlimited_lives = unlimited_lives
        self.level = level
        self.sounds = []
        self.player_x = 200.0
        self.player_y = float(GROUND)
        self.player_vy = 0.0
        self.facing = 1
        self.enemy_x = 720.0
        self.enemy_facing = -1
        self.energy = MAX_ENERGY
        self.potion_available = True
        self.calm = 0
        self.attack_elapsed = None
        self.attack_hit = False
        self.invulnerable = 0.0
        self.enemy_state = "approach"
        self.enemy_timer = 0.0
        self.enemy_motion = 0
        self.capture_timer = 0.0
        self.message = ""
        self.message_timer = 0.0
        self.state = "playing"
        self.time = 0.0

    def notify(self, message):
        self.message = message
        self.message_timer = 1.4

    def update(self, dt, controls):
        if self.state != "playing":
            return
        dt = max(0.0, min(dt, 0.05))
        self.time += dt
        if self.capture_timer > 0:
            self.capture_timer = max(0.0, self.capture_timer - dt)
            if self.capture_timer < 1e-8:
                self.capture_timer = 0.0
                self.state = "won"
            return
        self.message_timer = max(0.0, self.message_timer - dt)
        self.invulnerable = max(0.0, self.invulnerable - dt)

        direction = max(-1, min(1, controls.move))
        if direction:
            self.facing = direction
        self.player_x = max(LEFT, min(RIGHT, self.player_x + direction * PLAYER_SPEED * dt))
        if controls.jump and self.player_y >= GROUND:
            self.player_vy = -JUMP_SPEED
            self.sounds.append("jump")
        self.player_vy += GRAVITY * dt
        self.player_y = min(float(GROUND), self.player_y + self.player_vy * dt)
        if self.player_y == GROUND:
            self.player_vy = 0.0

        if (self.potion_available and self.energy < MAX_ENERGY
                and abs(self.player_x - POTION_X) <= POTION_RADIUS
                and self.player_y >= GROUND - 50):
            self.energy += 1
            self.potion_available = False
            self.notify("Pozione raccolta: +1 vita!")
            self.sounds.append("heal")

        if controls.attack and self.attack_elapsed is None:
            self.attack_elapsed = 0.0
            self.attack_hit = False
            self.sounds.append("attack")
        if self.attack_elapsed is not None:
            previous = self.attack_elapsed
            self.attack_elapsed += dt
            # Anche un passo che attraversa la finestra attiva deve poter colpire.
            if (not self.attack_hit and previous <= ATTACK_ACTIVE[1]
                    and self.attack_elapsed >= ATTACK_ACTIVE[0]
                    and 0 <= (self.enemy_x - self.player_x) * self.facing <= ATTACK_RANGE
                    and self.player_y >= GROUND - 95):
                self.attack_hit = True
                self.calm = min(CALM_MAX, self.calm + 25)
                self.enemy_state = "stunned"
                self.enemy_timer = 0.65
                self.enemy_motion = 0
                self.enemy_x = max(LEFT, min(RIGHT, self.enemy_x + self.facing * 28))
                self.notify("Distrazione riuscita!")
                self.sounds.append("calm")
            if self.attack_elapsed >= ATTACK_TIME:
                self.attack_elapsed = None

        if controls.capture:
            if self.calm < CALM_MAX:
                self.notify("Calma prima il dinosauro!")
            elif abs(self.enemy_x - self.player_x) > CAPTURE_RANGE or self.player_y < GROUND - 70:
                self.notify("Avvicinati per la cattura!")
            else:
                self.capture_timer = CAPTURE_DURATION
                self.enemy_state = "captured"
                self.enemy_motion = 0
                self.attack_elapsed = None
                if self.enemy_x != self.player_x:
                    self.facing = 1 if self.enemy_x > self.player_x else -1
                self.notify("Cattura sicura riuscita!")
                self.sounds.append("capture")
                return

        self._update_enemy(dt)

    def _update_enemy(self, dt):
        distance = self.player_x - self.enemy_x
        self.enemy_motion = 0
        if self.enemy_state == "approach":
            if self.level.diet == "herbivore":
                if abs(distance) <= HERBIVORE_FLEE_RANGE:
                    self.enemy_facing = -1 if distance > 0 else 1
                    self.enemy_state = "flee"
                    self.enemy_timer = HERBIVORE_FLEE_TIME
            elif abs(distance) > 85:
                direction = 1 if distance > 0 else -1
                self.enemy_facing = direction
                old_x = self.enemy_x
                self.enemy_x = max(LEFT, min(RIGHT, self.enemy_x + direction * self.level.speed * 1.2 * dt))
                self.enemy_motion = direction if self.enemy_x != old_x else 0
            else:
                self.enemy_facing = 1 if distance >= 0 else -1
                self.enemy_state = "warning"
                self.enemy_timer = self.level.warning * 0.75
        elif self.enemy_state == "flee":
            old_x = self.enemy_x
            self.enemy_x = max(LEFT, min(RIGHT, self.enemy_x + self.enemy_facing * self.level.speed * 0.65 * dt))
            self.enemy_motion = self.enemy_facing if self.enemy_x != old_x else 0
            self.enemy_timer -= dt
            if self.enemy_timer <= 0 or self.enemy_x in (LEFT, RIGHT):
                self.enemy_state = "rest"
                self.enemy_timer = HERBIVORE_REST_TIME
        else:
            self.enemy_timer -= dt
            if self.enemy_timer > 0:
                return
            if self.enemy_state == "rest":
                if abs(distance) <= 85:
                    self.enemy_facing = 1 if distance >= 0 else -1
                    self.enemy_state = "warning"
                    self.enemy_timer = self.level.warning + 0.3
                else:
                    self.enemy_state = "approach"
                    self.enemy_timer = 0.0
                return
            if self.enemy_state == "warning":
                # L'urto e' evitabile saltando o allontanandosi.
                in_front = 0 <= (self.player_x - self.enemy_x) * self.enemy_facing <= 105
                if in_front and self.player_y > GROUND - 80 and self.invulnerable <= 0:
                    if not self.unlimited_lives:
                        self.energy -= 1
                    self.invulnerable = 1.2
                    self.player_x = max(LEFT, min(RIGHT, self.player_x + self.enemy_facing * 55))
                    self.notify("Urto! Fai spazio o salta.")
                    self.sounds.append("hit")
                    if not self.unlimited_lives and self.energy == 0:
                        self.state = "lost"
                self.enemy_state = "recover"
                self.enemy_timer = 0.5 if self.level.diet == "carnivore" else 1.0
            else:
                self.enemy_state = "rest" if self.level.diet == "herbivore" else "approach"
                self.enemy_timer = HERBIVORE_REST_TIME if self.level.diet == "herbivore" else 0.0


class Campaign:
    def __init__(self, unlimited_lives=UNLIMITED_LIVES):
        self.unlimited_lives = unlimited_lives
        self.state = "splash"
        self.index = 0
        self.captured = []
        self.game = None

    def start_level(self):
        self.game = Game(unlimited_lives=self.unlimited_lives, level=LEVELS[self.index])
        self.state = "playing"

    def confirm(self):
        if self.state == "splash":
            self.start_level()
        elif self.state == "collection":
            self.index += 1
            self.start_level()
        elif self.state in ("complete", "lost"):
            self.index = 0
            self.captured.clear()
            self.start_level()

    def update(self, dt, controls):
        if self.state != "playing":
            return
        self.game.update(dt, controls)
        if self.game.state == "won":
            self.captured.append(self.game.level)
            self.state = "complete" if self.index == len(LEVELS) - 1 else "collection"
        elif self.game.state == "lost":
            self.state = "lost"
