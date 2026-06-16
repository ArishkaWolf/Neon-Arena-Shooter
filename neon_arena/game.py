import random

import pygame

from .config import COLORS, FPS, HEIGHT, WIDTH, WORLD_HEIGHT, WORLD_WIDTH
from .entities import Bullet, Player
from .level import LevelManager
from .particles import ParticleSystem
from .save_manager import SaveManager
from .ui import UI
from .utils import circle_rect_collision


class Game:
    def __init__(self):
        pygame.init()
        pygame.display.set_caption("Neon Arena Shooter")
        self.save_manager = SaveManager()
        flags = pygame.FULLSCREEN if self.save_manager.settings.get("fullscreen") else 0
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT), flags)
        self.clock = pygame.time.Clock()
        self.ui = UI()
        self.running = True
        self.state = "menu"
        self.level = LevelManager()
        self.particles = ParticleSystem()
        self.player = Player((WORLD_WIDTH // 2, WORLD_HEIGHT // 2))
        self.enemies = []
        self.bullets = []
        self.score = 0
        self.camera = pygame.Vector2()
        self.shake = 0
        self.wave_clear_timer = 0
        self.upgrades = []

    def run(self):
        while self.running:
            dt = self.clock.tick(self.save_manager.settings.get("fps_limit", FPS)) / 1000
            self.handle_events()
            self.update(dt)
            self.draw()
        pygame.quit()

    def new_game(self):
        self.level = LevelManager()
        self.particles = ParticleSystem()
        self.player = Player((WORLD_WIDTH // 2, WORLD_HEIGHT // 2))
        self.enemies = self.level.start_next_wave()
        self.bullets = []
        self.score = 0
        self.camera = pygame.Vector2()
        self.shake = 0
        self.state = "playing"

    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            elif event.type == pygame.KEYDOWN:
                self.handle_key(event.key)
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1 and self.state == "playing":
                self.fire_player_weapon()

    def handle_key(self, key):
        if key == pygame.K_ESCAPE:
            if self.state == "playing":
                self.state = "pause"
            elif self.state == "pause":
                self.state = "playing"
            elif self.state == "menu":
                self.running = False
        if key == pygame.K_RETURN:
            if self.state in ("menu", "game_over"):
                self.new_game()
        if key == pygame.K_m and self.state in ("pause", "game_over"):
            self.state = "menu"
        if key == pygame.K_r and self.state == "playing":
            self.player.weapon.start_reload()
        if key in (pygame.K_1, pygame.K_2, pygame.K_3) and self.state == "playing":
            self.player.weapon_index = key - pygame.K_1
        if key == pygame.K_f:
            self.toggle_fullscreen()
        if key in (pygame.K_PLUS, pygame.K_EQUALS, pygame.K_KP_PLUS):
            self.adjust_volume(0.05)
        if key in (pygame.K_MINUS, pygame.K_KP_MINUS):
            self.adjust_volume(-0.05)
        if self.state == "upgrade" and key in (pygame.K_1, pygame.K_2, pygame.K_3):
            index = key - pygame.K_1
            if 0 <= index < len(self.upgrades):
                self.apply_upgrade(self.upgrades[index])

    def toggle_fullscreen(self):
        value = not self.save_manager.settings.get("fullscreen", False)
        self.save_manager.settings["fullscreen"] = value
        self.save_manager.save()
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT), pygame.FULLSCREEN if value else 0)

    def adjust_volume(self, delta):
        value = max(0, min(1, self.save_manager.settings.get("volume", 0.35) + delta))
        self.save_manager.settings["volume"] = round(value, 2)
        self.save_manager.save()

    def mouse_world(self):
        return pygame.Vector2(pygame.mouse.get_pos()) + self.camera

    def fire_player_weapon(self):
        bullets = self.player.weapon.try_fire(self.player.pos, self.mouse_world(), "player")
        if bullets:
            self.bullets.extend(bullets)
            self.shake = max(self.shake, 5 if self.player.weapon.name != "Shotgun" else 10)

    def update(self, dt):
        if self.state != "playing":
            return
        if pygame.mouse.get_pressed()[0]:
            self.fire_player_weapon()
        self.player.update(dt, self.level.walls)
        for bullet in self.bullets:
            bullet.update(dt, self.level.walls)
            self.particles.trail(bullet.pos, bullet.color)
        self.update_enemies(dt)
        self.resolve_bullets()
        self.bullets = [bullet for bullet in self.bullets if not bullet.dead]
        self.particles.update(dt)
        self.update_camera(dt)
        self.update_achievements()
        if self.player.hp <= 0:
            self.save_manager.submit_score(self.score, self.level.wave)
            self.state = "game_over"
        if not self.enemies:
            self.wave_clear_timer += dt
            if self.wave_clear_timer > 0.8:
                self.prepare_upgrades()
                self.state = "upgrade"
                self.wave_clear_timer = 0

    def update_enemies(self, dt):
        for enemy in list(self.enemies):
            new_bullets = enemy.update(dt, self.player, self.enemies, self.level.walls)
            self.bullets.extend(new_bullets)

    def resolve_bullets(self):
        for bullet in self.bullets:
            if bullet.dead:
                continue
            if bullet.owner == "player":
                for enemy in list(self.enemies):
                    if enemy.pos.distance_squared_to(bullet.pos) <= (enemy.radius + bullet.radius) ** 2:
                        bullet.dead = True
                        died = enemy.take_damage(bullet.damage)
                        self.particles.burst(bullet.pos, enemy.color, 12, 230)
                        self.particles.damage_text(int(bullet.damage), enemy.pos + (0, -30), COLORS["yellow"])
                        if died:
                            self.kill_enemy(enemy)
                        break
            elif self.player.pos.distance_squared_to(bullet.pos) <= (self.player.radius + bullet.radius) ** 2:
                bullet.dead = True
                if self.player.take_damage(bullet.damage):
                    self.particles.burst(self.player.pos, COLORS["red"], 12, 240)

    def kill_enemy(self, enemy):
        if enemy in self.enemies:
            self.enemies.remove(enemy)
        self.score += int(enemy.score * self.player.score_multiplier)
        self.particles.explosion(enemy.pos, enemy.color)
        self.shake = max(self.shake, 12 if enemy.kind == "boss" else 7)
        if random.random() < 0.12:
            self.player.add_ammo_pack()

    def update_camera(self, dt):
        target = self.player.pos - pygame.Vector2(WIDTH / 2, HEIGHT / 2)
        target.x = max(0, min(WORLD_WIDTH - WIDTH, target.x))
        target.y = max(0, min(WORLD_HEIGHT - HEIGHT, target.y))
        self.camera += (target - self.camera) * min(1, dt * 7)
        self.shake = max(0, self.shake - dt * 28)

    def prepare_upgrades(self):
        pool = [
            {"title": "+25 Max HP", "desc": "Heal and increase maximum health.", "color": COLORS["red"], "kind": "hp"},
            {"title": "+20 Armor", "desc": "Repair armor and increase armor capacity.", "color": COLORS["cyan"], "kind": "armor"},
            {"title": "+15% Damage", "desc": "All weapons hit harder.", "color": COLORS["yellow"], "kind": "damage"},
            {"title": "+Ammo Reserves", "desc": "Refill ammunition for every weapon.", "color": COLORS["green"], "kind": "ammo"},
            {"title": "+Score Combo", "desc": "Permanent score multiplier.", "color": COLORS["pink"], "kind": "score"},
        ]
        self.upgrades = random.sample(pool, 3)

    def apply_upgrade(self, upgrade):
        kind = upgrade["kind"]
        if kind == "hp":
            self.player.max_hp += 25
            self.player.hp = min(self.player.max_hp, self.player.hp + 55)
        elif kind == "armor":
            self.player.max_armor += 20
            self.player.armor = self.player.max_armor
        elif kind == "damage":
            for weapon in self.player.weapons:
                weapon.damage *= 1.15
        elif kind == "ammo":
            for weapon in self.player.weapons:
                weapon.reserve += weapon.magazine * 3
                weapon.ammo = weapon.magazine
        elif kind == "score":
            self.player.score_multiplier += 0.15
        self.enemies = self.level.start_next_wave()
        self.state = "playing"

    def update_achievements(self):
        checks = {
            "first_blood": self.score >= 80,
            "survivor": self.level.wave >= 5,
            "boss_hunter": self.score >= 1200,
            "untouchable": self.level.wave >= 3 and self.player.hp >= self.player.max_hp,
        }
        for key, done in checks.items():
            if done and self.save_manager.unlock(key):
                self.particles.damage_text(f"Achievement: {key}", self.player.pos + (-80, -70), COLORS["green"])

    def draw(self):
        if self.state == "menu":
            self.ui.draw_menu(self.screen, self.save_manager)
        elif self.state == "game_over":
            self.ui.draw_game_over(self.screen, self.score, self.level.wave, self.save_manager)
        else:
            offset = pygame.Vector2(random.uniform(-self.shake, self.shake), random.uniform(-self.shake, self.shake)) if self.shake > 0 else pygame.Vector2()
            camera = self.camera + offset
            self.level.draw_floor(self.screen, camera, (WIDTH, HEIGHT))
            self.level.draw_walls(self.screen, camera)
            for bullet in self.bullets:
                bullet.draw(self.screen, camera)
            for enemy in self.enemies:
                enemy.draw(self.screen, camera)
            self.player.draw(self.screen, camera, self.mouse_world())
            self.particles.draw(self.screen, camera, self.ui.small)
            self.ui.draw_hud(self.screen, self.player, self.level.wave, self.score)
            if self.state == "pause":
                self.ui.draw_pause(self.screen)
            elif self.state == "upgrade":
                self.ui.draw_upgrades(self.screen, self.upgrades)
        pygame.display.flip()
