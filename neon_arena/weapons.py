import math
import random

import pygame

from .utils import vec_from_angle


class Weapon:
    def __init__(self, name, fire_rate, damage, spread, pellets, bullet_speed, magazine, reload_time, color):
        self.name = name
        self.fire_rate = fire_rate
        self.damage = damage
        self.spread = spread
        self.pellets = pellets
        self.bullet_speed = bullet_speed
        self.magazine = magazine
        self.reload_time = reload_time
        self.color = color
        self.ammo = magazine
        self.reserve = magazine * 5
        self.cooldown = 0.0
        self.reload_timer = 0.0

    @property
    def reloading(self):
        return self.reload_timer > 0

    def update(self, dt):
        self.cooldown = max(0, self.cooldown - dt)
        if self.reload_timer > 0:
            self.reload_timer -= dt
            if self.reload_timer <= 0:
                need = self.magazine - self.ammo
                taken = min(need, self.reserve)
                self.ammo += taken
                self.reserve -= taken

    def start_reload(self):
        if self.ammo < self.magazine and self.reserve > 0 and not self.reloading:
            self.reload_timer = self.reload_time

    def try_fire(self, origin, target, owner="player"):
        if self.cooldown > 0 or self.reloading or self.ammo <= 0:
            if self.ammo <= 0:
                self.start_reload()
            return []
        self.ammo -= 1
        self.cooldown = 1.0 / self.fire_rate
        base_angle = math.atan2(target[1] - origin.y, target[0] - origin.x)
        bullets = []
        from .entities import Bullet
        for _ in range(self.pellets):
            angle = base_angle + random.uniform(-self.spread, self.spread)
            velocity = vec_from_angle(angle) * self.bullet_speed
            bullets.append(Bullet(origin, velocity, self.damage, owner, self.color))
        return bullets


def create_weapons():
    return [
        Weapon("Pistol", 3.2, 26, 0.05, 1, 820, 12, 0.9, (56, 245, 255)),
        Weapon("Shotgun", 1.1, 15, 0.24, 7, 720, 6, 1.25, (255, 145, 65)),
        Weapon("Rifle", 9.0, 14, 0.08, 1, 940, 30, 1.6, (70, 255, 155)),
    ]
