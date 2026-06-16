import math
import random

import pygame

from .config import COLORS, PLAYER_RADIUS, PLAYER_SPEED, WORLD_HEIGHT, WORLD_WIDTH
from .utils import angle_to, circle_rect_collision, draw_glow_circle, move_circle_with_walls
from .weapons import Weapon, create_weapons


class Bullet:
    def __init__(self, pos, velocity, damage, owner, color, radius=4, lifetime=1.45):
        self.pos = pygame.Vector2(pos)
        self.prev_pos = pygame.Vector2(pos)
        self.velocity = pygame.Vector2(velocity)
        self.damage = damage
        self.owner = owner
        self.color = color
        self.radius = radius
        self.lifetime = lifetime
        self.dead = False

    def update(self, dt, walls):
        self.prev_pos = pygame.Vector2(self.pos)
        self.pos += self.velocity * dt
        self.lifetime -= dt
        if self.lifetime <= 0 or not (-80 <= self.pos.x <= WORLD_WIDTH + 80 and -80 <= self.pos.y <= WORLD_HEIGHT + 80):
            self.dead = True
        for wall in walls:
            if circle_rect_collision(self.pos, self.radius, wall):
                self.dead = True
                break

    def draw(self, surface, camera):
        start = self.prev_pos - camera
        end = self.pos - camera
        pygame.draw.line(surface, self.color, start, end, 3)
        draw_glow_circle(surface, camera, self.pos, self.radius, self.color)


class Player:
    def __init__(self, pos):
        self.pos = pygame.Vector2(pos)
        self.velocity = pygame.Vector2()
        self.radius = PLAYER_RADIUS
        self.max_hp = 100
        self.hp = self.max_hp
        self.max_armor = 60
        self.armor = 35
        self.weapons = create_weapons()
        self.weapon_index = 0
        self.invulnerable = 0
        self.score_multiplier = 1.0

    @property
    def weapon(self):
        return self.weapons[self.weapon_index]

    def update(self, dt, walls):
        keys = pygame.key.get_pressed()
        direction = pygame.Vector2(
            int(keys[pygame.K_d]) - int(keys[pygame.K_a]),
            int(keys[pygame.K_s]) - int(keys[pygame.K_w]),
        )
        if direction.length_squared():
            direction = direction.normalize()
        self.velocity = direction * PLAYER_SPEED
        self.pos = move_circle_with_walls(self.pos, self.velocity, self.radius, walls, dt)
        self.pos.x = max(self.radius, min(WORLD_WIDTH - self.radius, self.pos.x))
        self.pos.y = max(self.radius, min(WORLD_HEIGHT - self.radius, self.pos.y))
        self.invulnerable = max(0, self.invulnerable - dt)
        for weapon in self.weapons:
            weapon.update(dt)

    def take_damage(self, amount):
        if self.invulnerable > 0:
            return False
        armor_hit = min(self.armor, amount * 0.65)
        self.armor -= armor_hit
        self.hp -= amount - armor_hit
        self.invulnerable = 0.18
        return True

    def add_ammo_pack(self):
        for weapon in self.weapons:
            weapon.reserve += max(weapon.magazine // 2, 4)

    def draw(self, surface, camera, mouse_world):
        angle = angle_to(self.pos, mouse_world)
        color = COLORS["cyan"] if self.invulnerable <= 0 else COLORS["white"]
        draw_glow_circle(surface, camera, self.pos, self.radius, color, 2)
        nose = self.pos + pygame.Vector2(math.cos(angle), math.sin(angle)) * 29
        left = self.pos + pygame.Vector2(math.cos(angle + 2.45), math.sin(angle + 2.45)) * 17
        right = self.pos + pygame.Vector2(math.cos(angle - 2.45), math.sin(angle - 2.45)) * 17
        pygame.draw.polygon(surface, COLORS["cyan"], [nose - camera, left - camera, right - camera], 2)
        pygame.draw.line(surface, COLORS["white"], self.pos - camera, nose - camera, 3)


ENEMY_STATS = {
    "chaser": {"hp": 55, "speed": 155, "radius": 17, "damage": 12, "score": 80, "color": COLORS["pink"]},
    "fast": {"hp": 30, "speed": 245, "radius": 13, "damage": 8, "score": 110, "color": COLORS["yellow"]},
    "heavy": {"hp": 150, "speed": 90, "radius": 25, "damage": 22, "score": 180, "color": COLORS["purple"]},
    "ranged": {"hp": 70, "speed": 115, "radius": 18, "damage": 9, "score": 150, "color": COLORS["green"]},
    "boss": {"hp": 520, "speed": 82, "radius": 36, "damage": 28, "score": 700, "color": COLORS["red"]},
}


class Enemy:
    def __init__(self, kind, pos, wave):
        self.kind = kind
        stats = ENEMY_STATS[kind]
        self.pos = pygame.Vector2(pos)
        self.radius = stats["radius"]
        self.max_hp = int(stats["hp"] * (1 + wave * 0.09))
        self.hp = self.max_hp
        self.speed = stats["speed"] * (1 + wave * 0.012)
        self.damage = stats["damage"]
        self.score = stats["score"]
        self.color = stats["color"]
        self.attack_cooldown = random.uniform(0.1, 0.8)
        self.hit_flash = 0

    def update(self, dt, player, enemies, walls):
        to_player = player.pos - self.pos
        distance = max(1, to_player.length())
        desired = to_player.normalize()

        separation = pygame.Vector2()
        for other in enemies:
            if other is self:
                continue
            gap = self.pos.distance_to(other.pos)
            if 0 < gap < self.radius + other.radius + 18:
                separation += (self.pos - other.pos).normalize() * (1 - gap / (self.radius + other.radius + 18))

        if self.kind in ("ranged", "boss") and distance < 330:
            desired *= -0.55
        elif self.kind in ("ranged", "boss") and distance < 520:
            desired *= 0.15

        direction = desired + separation * 1.65
        if direction.length_squared():
            direction = direction.normalize()

        # If direct movement hits cover, try sliding around it on a perpendicular vector.
        velocity = direction * self.speed
        test_pos = self.pos + velocity * dt
        if any(circle_rect_collision(test_pos, self.radius, wall) for wall in walls):
            side = pygame.Vector2(-direction.y, direction.x)
            if random.random() < 0.5:
                side *= -1
            velocity = side * self.speed * 0.75

        self.pos = move_circle_with_walls(self.pos, velocity, self.radius, walls, dt)
        self.attack_cooldown = max(0, self.attack_cooldown - dt)
        self.hit_flash = max(0, self.hit_flash - dt)

        spawned = []
        if distance < self.radius + player.radius + 4 and self.attack_cooldown <= 0:
            if player.take_damage(self.damage):
                self.attack_cooldown = 0.75

        if self.kind in ("ranged", "boss") and distance < 680 and self.attack_cooldown <= 0:
            weapon = Weapon("Enemy Blaster", 1, self.damage, 0.04, 1 if self.kind == "ranged" else 3, 560, 99, 0, self.color)
            weapon.ammo = 99
            spawned = weapon.try_fire(self.pos, player.pos, owner="enemy")
            self.attack_cooldown = 1.25 if self.kind == "ranged" else 0.75
        return spawned

    def take_damage(self, amount):
        self.hp -= amount
        self.hit_flash = 0.08
        return self.hp <= 0

    def draw(self, surface, camera):
        pulse = math.sin(pygame.time.get_ticks() * 0.006) * 3
        color = COLORS["white"] if self.hit_flash > 0 else self.color
        draw_glow_circle(surface, camera, self.pos, int(self.radius + pulse), color, 2)
        if self.kind == "heavy":
            pygame.draw.rect(surface, color, pygame.Rect(self.pos.x - self.radius, self.pos.y - self.radius, self.radius * 2, self.radius * 2).move(-camera.x, -camera.y), 2)
        elif self.kind == "ranged":
            pygame.draw.circle(surface, color, self.pos - camera, self.radius, 2)
            pygame.draw.line(surface, color, self.pos - camera + (-self.radius, 0), self.pos - camera + (self.radius, 0), 2)
        elif self.kind == "boss":
            points = []
            for i in range(8):
                angle = i / 8 * math.tau + pygame.time.get_ticks() * 0.001
                points.append(self.pos - camera + pygame.Vector2(math.cos(angle), math.sin(angle)) * self.radius)
            pygame.draw.polygon(surface, color, points, 3)
        hp_width = int(self.radius * 2 * max(0, self.hp / self.max_hp))
        bar = pygame.Rect(self.pos.x - self.radius, self.pos.y - self.radius - 13, hp_width, 4)
        pygame.draw.rect(surface, color, bar.move(-camera.x, -camera.y))
