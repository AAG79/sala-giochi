"""Sagome cartoon originali, preparate una volta per arena e raccolta."""

import pygame
from pathlib import Path

OUTLINE = (47, 68, 61)
CAGE_SPRITE_SIZE = (84, 69)

# Sagome stilizzate: famiglia, ornamento dorsale, profilo della testa.
VARIANTS = {
    "tyrannosaurus": ("biped", "none", "large"),
    "spinosaurus": ("biped", "sail", "long"),
    "parasaurolophus": ("biped", "none", "crest"),
    "pachycephalosaurus": ("biped", "none", "dome"),
    "dilophosaurus": ("biped", "none", "double_crest"),
    "allosaurus": ("biped", "spikes", "brow"),
    "carnotaurus": ("biped", "none", "horns"),
    "iguanodon": ("biped", "ridge", "beak"),
    "deinonychus": ("biped", "feathers", "slender"),
    "gallimimus": ("biped", "feathers", "ostrich"),
    "ouranosaurus": ("biped", "sail", "beak"),
    "ankylosaurus": ("armored", "armor", "club"),
    "styracosaurus": ("armored", "frill", "horns"),
    "kentrosaurus": ("armored", "spikes", "long_tail"),
    "brachiosaurus": ("sauropod", "none", "high"),
    "diplodocus": ("sauropod", "none", "long_tail"),
    "amargasaurus": ("sauropod", "neck_spines", "high"),
}


def build_variant(species, color):
    family, ornament, head = VARIANTS[species]
    surface = pygame.Surface((220, 180), pygame.SRCALPHA)
    dark = tuple(int(c * .65) for c in color)
    light = tuple(min(255, int(c * .55 + 110)) for c in color)

    def poly(points, fill, width=3):
        pygame.draw.polygon(surface, fill, points)
        pygame.draw.polygon(surface, OUTLINE, points, width)

    def oval(rect, fill, width=3):
        pygame.draw.ellipse(surface, fill, rect)
        pygame.draw.ellipse(surface, OUTLINE, rect, width)

    if family == "biped":
        poly([(78, 111), (12 if head in ("slender", "ostrich") else 22, 75),
              (38, 126), (81, 140)], dark)
        for x in (74, 112):
            oval((x, 130, 23, 43), dark)
            oval((x - 3, 160, 30, 15), color, 2)
        if ornament == "sail":
            if head == "beak":
                poly([(60, 101), (78, 64), (102, 47), (127, 72), (139, 101)], dark)
                poly([(72, 97), (86, 71), (102, 58), (120, 78), (129, 97)], light, 2)
            else:
                poly([(63, 100), (75, 38), (98, 25), (121, 50), (133, 100)], dark)
                poly([(75, 96), (84, 48), (99, 38), (113, 56), (123, 96)], light, 2)
        elif ornament in ("ridge", "spikes"):
            for x in (65, 78, 91, 104, 117):
                peak = 71 if ornament == "spikes" else 79
                poly([(x, 98), (x + 5, peak), (x + 14, 99)], dark, 2)
        elif ornament == "feathers":
            poly([(76, 97), (45, 59), (51, 82), (27, 68), (48, 101)], light)
        oval((55, 85, 95, 65), color)
        oval((88, 110, 50, 29), light, 2)
        neck_y = 48 if head == "ostrich" else 62
        poly([(120, 110), (132, neck_y), (154, neck_y + 4), (153, 120)], color)
        if head == "crest":
            poly([(145, 57), (122, 29), (119, 41), (139, 73)], dark)
        elif head == "double_crest":
            poly([(139, 53), (145, 28), (153, 53)], dark, 2)
            poly([(153, 53), (163, 28), (170, 56)], dark, 2)
        elif head == "dome":
            oval((134, 24, 50, 47), light)
        elif head == "horns":
            poly([(140, 55), (126, 28), (151, 54)], light, 2)
            poly([(156, 55), (174, 28), (168, 60)], light, 2)
        elif head == "brow":
            poly([(151, 52), (158, 40), (165, 56)], dark, 2)
        head_y = 41 if head != "ostrich" else 30
        head_width = 61 if head == "large" else 40 if head == "ostrich" else 51
        oval((132, head_y, head_width, 55 if head == "large" else 46), color)
        snout_length = 48 if head == "long" else 31 if head in ("beak", "ostrich") else 37
        oval((161, head_y + 25, snout_length, 23), light, 2)
        if head in ("beak", "ostrich"):
            poly([(184, head_y + 25), (207, head_y + 35), (184, head_y + 46)], light, 2)
        oval((157, head_y + 6, 16, 19), (255, 253, 231), 2)
        pygame.draw.circle(surface, OUTLINE, (168, head_y + 16), 4)
        pygame.draw.line(surface, OUTLINE, (123, 112), (141, 122), 5)
        if head == "slender":
            poly([(115, 163), (129, 153), (124, 169)], light, 2)
    else:
        long_tail = head == "long_tail"
        poly([(72, 117), (4 if long_tail else 19, 86), (31, 130), (72, 143)], dark)
        for x in (63, 90, 119, 145):
            oval((x, 131, 23, 43), dark)
            oval((x - 2, 161, 29, 14), color, 2)
        if ornament == "spikes":
            for x in (52, 70, 88, 106, 124):
                poly([(x, 99), (x + 5, 58), (x + 16, 99)], light, 2)
        elif ornament == "armor":
            for x in (54, 72, 90, 108, 126):
                poly([(x, 102), (x + 8, 77), (x + 19, 102)], light, 2)
            oval((4, 92, 29, 27), dark)
        elif ornament == "frill":
            poly([(130, 106), (116, 49), (132, 66), (138, 40),
                  (147, 63), (158, 43), (164, 103)], light)
        if family == "sauropod":
            neck_top = 18 if head == "high" else 47
            poly([(131, 112), (145, neck_top + 15), (168, neck_top + 19),
                  (159, 130)], color)
            if ornament == "neck_spines":
                for y in (22, 38, 54, 70, 86):
                    poly([(146, y + 13), (116, y - 5), (142, y + 25)], dark, 2)
            oval((144, neck_top, 51, 39), color)
            oval((175, neck_top + 19, 30, 20), light, 2)
            eye_y = neck_top + 5
            eye_x = 170
        else:
            oval((143, 91, 57, 42), color)
            if ornament == "frill":
                poly([(179, 105), (188, 76), (193, 108)], light, 2)
            eye_x, eye_y = 172, 94
        oval((47, 93, 119, 59), color)
        oval((79, 117, 67, 25), light, 2)
        oval((eye_x, eye_y, 15, 18), (255, 253, 231), 2)
        pygame.draw.circle(surface, OUTLINE, (eye_x + 10, eye_y + 10), 4)
        for x in (68, 86, 104):
            oval((x, 106, 9, 6), dark, 1)
    return surface


def build_dinosaur(species, color):
    """Crea un figurino rivolto a destra, con piedi allineati al bordo inferiore."""
    if species in VARIANTS:
        return build_variant(species, color)
    surface = pygame.Surface((220, 180), pygame.SRCALPHA)
    dark = tuple(int(c * 0.65) for c in color)
    light = tuple(min(255, int(c * 0.55 + 110)) for c in color)

    def polygon(points, fill, border=3):
        pygame.draw.polygon(surface, fill, points)
        pygame.draw.polygon(surface, OUTLINE, points, border)

    def ellipse(rect, fill, border=3):
        pygame.draw.ellipse(surface, fill, rect)
        pygame.draw.ellipse(surface, OUTLINE, rect, border)

    def line(points, fill, width=3):
        pygame.draw.lines(surface, fill, False, points, width)

    def eye(x, y):
        pygame.draw.ellipse(surface, (255, 253, 231), (x, y, 16, 20))
        pygame.draw.ellipse(surface, OUTLINE, (x, y, 16, 20), 2)
        pygame.draw.circle(surface, OUTLINE, (x + 10, y + 11), 4)
        pygame.draw.circle(surface, (255, 255, 245), (x + 11, y + 9), 1)

    if species == "raptor":
        polygon([(76, 110), (18, 83), (39, 121), (76, 135)], dark)
        for x in (74, 112):
            ellipse((x, 135, 23, 40), dark)
            ellipse((x - 3, 161, 30, 15), color, 2)
        ellipse((56, 83, 91, 67), color)
        ellipse((89, 107, 47, 32), light, 2)
        polygon([(118, 102), (132, 65), (158, 68), (150, 119)], color)
        for x in (89, 101, 113):
            polygon([(x, 88), (x + 5, 76), (x + 11, 89)], dark, 2)
        ellipse((128, 40, 61, 58), color)
        ellipse((157, 67, 45, 28), light, 2)
        eye(161, 49)
        pygame.draw.circle(surface, OUTLINE, (190, 75), 2)
        line([(175, 87), (189, 88)], OUTLINE, 2)
        line([(124, 112), (141, 121), (148, 117)], OUTLINE, 5)
        for x in (73, 88, 103):
            ellipse((x, 100, 9, 6), dark, 1)
    elif species == "triceratops":
        polygon([(70, 120), (24, 106), (41, 136), (72, 140)], dark)
        for x in (66, 94, 122, 147):
            ellipse((x, 132, 24, 42), dark)
            ellipse((x - 2, 163, 28, 12), color, 2)
        ellipse((48, 83, 117, 69), color)
        ellipse((81, 113, 62, 28), light, 2)
        ellipse((122, 54, 51, 76), dark)
        ellipse((129, 60, 39, 62), light, 2)
        for dx, dy in ((134, 66), (141, 56), (151, 53), (160, 58), (167, 68)):
            pygame.draw.circle(surface, light, (dx, dy), 5)
            pygame.draw.circle(surface, OUTLINE, (dx, dy), 5, 2)
        ellipse((143, 84, 55, 48), color)
        polygon([(165, 91), (170, 61), (180, 90)], (247, 232, 188), 2)
        polygon([(145, 90), (145, 65), (155, 91)], (247, 232, 188), 2)
        polygon([(183, 109), (201, 111), (190, 127)], light, 2)
        eye(163, 94)
        pygame.draw.circle(surface, OUTLINE, (185, 110), 2)
        for x in (69, 87, 105):
            ellipse((x, 99, 11, 7), dark, 1)
    elif species == "stegosaurus":
        polygon([(67, 119), (16, 94), (30, 132), (65, 140)], dark)
        for x in (63, 91, 122, 146):
            ellipse((x, 135, 22, 38), dark)
            ellipse((x - 2, 162, 28, 13), color, 2)
        for x, top in ((56, 73), (75, 45), (97, 30), (120, 43), (141, 65)):
            polygon([(x, 100), (x + 7, top), (x + 24, 100)], (191, 131, 105))
            line([(x + 7, top + 8), (x + 12, 94)], (235, 189, 139), 2)
        ellipse((49, 90, 117, 62), color)
        ellipse((82, 116, 62, 26), light, 2)
        polygon([(144, 104), (158, 87), (178, 96), (174, 124)], color)
        ellipse((159, 83, 42, 37), color)
        ellipse((180, 100, 28, 21), light, 2)
        eye(177, 86)
        pygame.draw.circle(surface, OUTLINE, (198, 106), 2)
        for x in (69, 85, 101):
            ellipse((x, 108, 10, 7), dark, 1)
        for x, y in ((22, 95), (31, 98)):
            polygon([(x, y + 6), (x - 3, y - 10), (x + 7, y + 4)], light, 2)
    else:
        raise ValueError(f"Specie grafica sconosciuta: {species}")
    return surface


def load_dinosaur_frames(species):
    root = Path(__file__).resolve().parent / "assets" / f"{species}_blender"
    frames = {}
    bounds = None
    for action, count in (("idle", 4), ("walk", 6), ("capture", 6)):
        frames[action] = []
        for index in range(count):
            image = pygame.image.load(str(root / f"{action}_{index:02}.png")).convert_alpha()
            if image.get_size() != (256, 256):
                raise ValueError(f"Dimensioni inattese per {action}_{index:02}.png")
            rect = image.get_bounding_rect()
            if not rect.width or not rect.height:
                raise ValueError(f"Fotogramma vuoto: {action}_{index:02}.png")
            bounds = rect if bounds is None else bounds.union(rect)
            frames[action].append(image)
    target_width = 200
    target_height = 164
    scale = min(target_width / bounds.width, target_height / bounds.height)
    size = (round(bounds.width * scale), round(bounds.height * scale))
    result = {}
    for action, images in frames.items():
        right, left = [], []
        for image in images:
            cropped = image.subsurface(bounds)
            sprite = pygame.Surface((target_width, target_height), pygame.SRCALPHA).convert_alpha()
            resized = pygame.transform.smoothscale(cropped, size)
            sprite.blit(resized, resized.get_rect(midbottom=(target_width // 2, target_height)))
            right.append(sprite)
            left.append(pygame.transform.flip(sprite, True, False))
        result[action] = {"right": right, "left": left}
    return result


class DinosaurSprites:
    """Una sola animazione completa in memoria e una miniatura per cattura."""

    def __init__(self, levels):
        self.species = frozenset(level.species for level in levels)
        self.active_species = None
        self.active_frames = None
        self.cages = {}

    def arena(self, species):
        if species not in self.species:
            raise ValueError(f"Specie grafica sconosciuta: {species}")
        if species != self.active_species:
            frames = load_dinosaur_frames(species)
            self.cages[species] = pygame.transform.smoothscale(
                frames["capture"]["right"][-1], CAGE_SPRITE_SIZE)
            self.active_species = species
            self.active_frames = frames
        return self.active_frames

    def cage(self, species):
        if species not in self.cages:
            self.arena(species)
        return self.cages[species]


def make_sprites(levels):
    return DinosaurSprites(levels)
