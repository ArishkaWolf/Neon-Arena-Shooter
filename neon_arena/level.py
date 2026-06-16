import random

import pygame

from .config import THEMES, WORLD_HEIGHT, WORLD_WIDTH
from .entities import Enemy
from .utils import circle_rect_collision, random_edge_position


class LevelManager:
    def __init__(self):
        self.wave = 0
        self.theme_index = 0
        self.walls = []
        self.generate_arena()

    @property
    def theme(self):
        return THEMES[self.theme_index % len(THEMES)]

    def generate_arena(self):
        rng = random.Random(self.wave * 97 + 31)
        self.theme_index = (self.wave // 3) % len(THEMES)
        self.walls = [
            pygame.Rect(-40, -40, WORLD_WIDTH + 80, 40),
            pygame.Rect(-40, WORLD_HEIGHT, WORLD_WIDTH + 80, 40),
            pygame.Rect(-40, 0, 40, WORLD_HEIGHT),
            pygame.Rect(WORLD_WIDTH, 0, 40, WORLD_HEIGHT),
        ]
        for _ in range(12 + min(8, self.wave)):
            w = rng.randint(90, 230)
            h = rng.randint(36, 90)
            x = rng.randint(180, WORLD_WIDTH - 360)
            y = rng.randint(150, WORLD_HEIGHT - 260)
            if abs(x - WORLD_WIDTH // 2) < 180 and abs(y - WORLD_HEIGHT // 2) < 160:
                continue
            self.walls.append(pygame.Rect(x, y, w, h))

    def start_next_wave(self):
        self.wave += 1
        if self.wave == 1 or self.wave % 3 == 1:
            self.generate_arena()
        enemies = []
        count = 5 + self.wave * 2
        weights = ["chaser"] * 7 + ["fast"] * max(1, self.wave // 2) + ["heavy"] * max(1, self.wave // 3) + ["ranged"] * max(1, self.wave // 2)
        for _ in range(count):
            kind = random.choice(weights)
            enemies.append(Enemy(kind, self.find_spawn_position(28), self.wave))
        if self.wave % 5 == 0:
            enemies.append(Enemy("boss", self.find_spawn_position(48), self.wave))
        return enemies

    def find_spawn_position(self, radius):
        for _ in range(40):
            pos = random_edge_position(WORLD_WIDTH, WORLD_HEIGHT, 95)
            if not any(circle_rect_collision(pos, radius, wall) for wall in self.walls):
                return pos
        return random_edge_position(WORLD_WIDTH, WORLD_HEIGHT, 130)

    def draw_floor(self, surface, camera, screen_size):
        surface.fill((5, 7, 18))
        grid = self.theme["grid"]
        spacing = 72
        start_x = int(camera.x // spacing * spacing)
        start_y = int(camera.y // spacing * spacing)
        for x in range(start_x, int(camera.x + screen_size[0]) + spacing, spacing):
            pygame.draw.line(surface, grid, (x - camera.x, 0), (x - camera.x, screen_size[1]), 1)
        for y in range(start_y, int(camera.y + screen_size[1]) + spacing, spacing):
            pygame.draw.line(surface, grid, (0, y - camera.y), (screen_size[0], y - camera.y), 1)

    def draw_walls(self, surface, camera):
        for wall in self.walls[4:]:
            rect = wall.move(-camera.x, -camera.y)
            pygame.draw.rect(surface, self.theme["wall"], rect, border_radius=6)
            pygame.draw.rect(surface, self.theme["accent"], rect, 2, border_radius=6)
