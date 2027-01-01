"""Game rules for the three construction-site challenges."""

import math

LEFT, RIGHT, TOP, BOTTOM = 45, 915, 145, 500
VEHICLE_RADIUS = 19
ROCK_RADIUS = 17
SPEED = 175.0
STAGES = ("scavo", "trasporto", "spianamento")
STAGE_NAMES = ("Scavo di precisione", "Carico e trasporto", "Spiana il terreno")
PILE_POSITIONS = ((280, 205), (385, 365), (545, 210), (305, 455), (580, 420))
ROCK_POSITIONS = ((330, 215), (420, 325), (510, 420), (270, 410), (550, 185))
HAZARDS = ((475, 285, 23), (640, 380, 25), (670, 195, 21))
DEPOT = (145, 310)
DESTINATION = (810, 310)


def distance(a, b):
    return math.hypot(a[0] - b[0], a[1] - b[1])


class SiteGame:
    def __init__(self):
        self.score = 0
        self.round = 1
        self.stage_index = 0
        self.state = "intro"
        self.paused = False
        self.events = []
        self._setup_stage()

    @property
    def stage(self):
        return STAGES[self.stage_index]

    @property
    def title(self):
        return STAGE_NAMES[self.stage_index]

    def _setup_stage(self):
        self.x, self.y = 145.0, 430.0
        self.facing = (1.0, 0.0)
        self.time_left = 120.0 - (self.round - 1) * 10
        self.goal = self.round + 2
        self.completed = 0
        self.carrying = False
        self.blade_down = True
        self.hit_cooldown = 0.0
        self.message = ""
        self.message_time = 0.0
        self.piles = [list(p) for p in PILE_POSITIONS[:self.goal]]
        self.rocks = [{"x": float(x), "y": float(y), "start": (x, y), "done": False}
                      for x, y in ROCK_POSITIONS[:self.goal]]

    def start_stage(self):
        if self.state == "intro":
            self.state = "playing"

    def _notify(self, message, event="select"):
        self.message, self.message_time = message, 2.0
        self.events.append((event, self.x, self.y))

    def consume_events(self):
        events, self.events = self.events, []
        return events

    def action_a(self):
        if self.state != "playing" or self.paused:
            return
        if self.stage == "spianamento":
            self.blade_down = not self.blade_down
            self._notify("Lama abbassata" if self.blade_down else "Lama alzata")
        elif self.carrying:
            self._notify("Premi B nella zona di consegna")
        elif self.stage == "scavo":
            pile = next((p for p in self.piles if distance((self.x, self.y), p) <= 48), None)
            if pile is None:
                self._notify("Avvicinati a un cumulo")
            else:
                self.piles.remove(pile)
                self.carrying = True
                self._notify("Carico raccolto!", "land")
        elif distance((self.x, self.y), DEPOT) <= 65:
            self.carrying = True
            self._notify("Dumper caricato!", "land")
        else:
            self._notify("Vai alla zona di carico")

    def action_b(self):
        if self.state != "playing" or self.paused:
            return
        if self.stage == "spianamento":
            remaining = [r for r in self.rocks if not r["done"]]
            if remaining:
                rock = min(remaining, key=lambda r: distance((self.x, self.y), (r["x"], r["y"])))
                start = rock["start"]
                occupied = (distance((self.x, self.y), start) < VEHICLE_RADIUS + ROCK_RADIUS
                            or any(other is not rock and not other["done"]
                                   and distance((other["x"], other["y"]), start) < ROCK_RADIUS * 2
                                   for other in self.rocks))
                if occupied:
                    self._notify("Zona iniziale occupata")
                else:
                    rock["x"], rock["y"] = map(float, start)
                    self._notify("Masso riposizionato")
        elif not self.carrying:
            self._notify("Prima raccogli un carico")
        elif distance((self.x, self.y), DESTINATION) > 65:
            self._notify("Vai alla zona di consegna")
        else:
            self.carrying = False
            self._complete_item()

    def _complete_item(self):
        self.completed += 1
        self.score += 100 * self.round
        self._notify("Consegna riuscita! +%d" % (100 * self.round), "checkpoint")
        if self.completed >= self.goal:
            self.score += int(self.time_left) * 2
            if self.stage_index == len(STAGES) - 1:
                if self.round == 3:
                    self.state = "victory"
                    self.events.append(("word_complete", self.x, self.y))
                    return
                self.round += 1
                self.stage_index = 0
            else:
                self.stage_index += 1
            self._setup_stage()
            self.state = "intro"
            self.events.append(("level_up", self.x, self.y))

    def _move_axis(self, dx, dy):
        nx, ny = self.x + dx, self.y + dy
        if not (LEFT + VEHICLE_RADIUS <= nx <= RIGHT - VEHICLE_RADIUS
                and TOP + VEHICLE_RADIUS <= ny <= BOTTOM - VEHICLE_RADIUS):
            return
        if self.stage != "spianamento":
            for hx, hy, radius in HAZARDS[:self.round + 1]:
                if distance((nx, ny), (hx, hy)) < VEHICLE_RADIUS + radius:
                    if self.hit_cooldown <= 0:
                        self.time_left = max(0.0, self.time_left - 3)
                        self.hit_cooldown = 1.0
                        self._notify("Ostacolo! -3 secondi", "hurt")
                    return
        else:
            for rock in self.rocks:
                if rock["done"] or distance((nx, ny), (rock["x"], rock["y"])) >= VEHICLE_RADIUS + ROCK_RADIUS:
                    continue
                rx, ry = rock["x"] + dx, rock["y"] + dy
                blocked = (not self.blade_down
                           or not (LEFT + ROCK_RADIUS <= rx <= RIGHT - ROCK_RADIUS
                                   and TOP + ROCK_RADIUS <= ry <= BOTTOM - ROCK_RADIUS)
                           or any(other is not rock and not other["done"]
                                  and distance((rx, ry), (other["x"], other["y"])) < ROCK_RADIUS * 2
                                  for other in self.rocks))
                if blocked:
                    return
                rock["x"], rock["y"] = rx, ry
                if distance((rx, ry), DESTINATION) < 47:
                    rock["done"] = True
                    self._complete_item()
                    if self.state != "playing":
                        return
        self.x, self.y = nx, ny

    def update(self, dt, dx=0.0, dy=0.0):
        if self.state != "playing" or self.paused:
            return
        dt = max(0.0, min(dt, 0.05))
        self.time_left = max(0.0, self.time_left - dt)
        if self.time_left <= 0:
            self.state = "game_over"
            self.events.append(("game_over", self.x, self.y))
            return
        self.hit_cooldown = max(0.0, self.hit_cooldown - dt)
        self.message_time = max(0.0, self.message_time - dt)
        length = math.hypot(dx, dy)
        if length:
            if length > 1:
                dx, dy = dx / length, dy / length
            self.facing = (dx / math.hypot(dx, dy), dy / math.hypot(dx, dy))
            self._move_axis(dx * SPEED * dt, 0)
            if self.state == "playing":
                self._move_axis(0, dy * SPEED * dt)
