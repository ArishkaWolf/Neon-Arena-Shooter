import pygame

from .config import COLORS, HEIGHT, WIDTH


class UI:
    def __init__(self):
        pygame.font.init()
        self.font = pygame.font.Font(None, 28)
        self.big = pygame.font.Font(None, 76)
        self.mid = pygame.font.Font(None, 42)
        self.small = pygame.font.Font(None, 22)

    def text(self, surface, value, pos, color=COLORS["white"], font=None, center=False):
        image = (font or self.font).render(str(value), True, color)
        rect = image.get_rect()
        rect.center = pos if center else rect.center
        if not center:
            rect.topleft = pos
        surface.blit(image, rect)
        return rect

    def bar(self, surface, label, pos, size, value, maximum, color):
        x, y = pos
        w, h = size
        pygame.draw.rect(surface, (20, 24, 44), (x, y, w, h), border_radius=4)
        fill = int(w * max(0, min(1, value / maximum)))
        pygame.draw.rect(surface, color, (x, y, fill, h), border_radius=4)
        pygame.draw.rect(surface, COLORS["white"], (x, y, w, h), 1, border_radius=4)
        self.text(surface, f"{label}: {int(value)}/{int(maximum)}", (x + 8, y + 4), COLORS["white"], self.small)

    def draw_hud(self, surface, player, wave, score):
        self.bar(surface, "HP", (24, 20), (230, 24), player.hp, player.max_hp, COLORS["red"])
        self.bar(surface, "Armor", (24, 52), (230, 22), player.armor, player.max_armor, COLORS["cyan"])
        weapon = player.weapon
        ammo = "RELOAD" if weapon.reloading else f"{weapon.ammo}/{weapon.reserve}"
        self.text(surface, f"{weapon.name}  {ammo}", (24, 84), weapon.color)
        self.text(surface, f"Wave {wave}", (WIDTH - 170, 24), COLORS["yellow"], self.mid)
        self.text(surface, f"Score {score}", (WIDTH - 170, 64), COLORS["white"])

    def draw_menu(self, surface, save_manager):
        surface.fill((6, 8, 20))
        self.text(surface, "NEON ARENA", (WIDTH // 2, 165), COLORS["cyan"], self.big, True)
        self.text(surface, "SHOOTER", (WIDTH // 2, 225), COLORS["pink"], self.mid, True)
        self.text(surface, "Enter - start    Esc - quit", (WIDTH // 2, 325), COLORS["white"], self.font, True)
        self.text(surface, "F - fullscreen    +/- volume", (WIDTH // 2, 362), COLORS["white"], self.font, True)
        self.text(surface, f"Best score: {save_manager.data.get('best_score', 0)}", (WIDTH // 2, 430), COLORS["yellow"], self.font, True)
        self.draw_highscores(surface, save_manager, 500)

    def draw_highscores(self, surface, save_manager, y):
        self.text(surface, "Highscores", (WIDTH // 2, y), COLORS["green"], self.font, True)
        for index, row in enumerate(save_manager.data.get("highscores", [])[:5], start=1):
            self.text(surface, f"{index}. {row['score']}  wave {row['wave']}", (WIDTH // 2, y + 26 + index * 24), COLORS["white"], self.small, True)

    def draw_pause(self, surface):
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 150))
        surface.blit(overlay, (0, 0))
        self.text(surface, "PAUSE", (WIDTH // 2, HEIGHT // 2 - 35), COLORS["cyan"], self.big, True)
        self.text(surface, "Esc - continue    M - menu", (WIDTH // 2, HEIGHT // 2 + 35), COLORS["white"], self.font, True)

    def draw_game_over(self, surface, score, wave, save_manager):
        surface.fill((8, 5, 16))
        self.text(surface, "GAME OVER", (WIDTH // 2, 170), COLORS["red"], self.big, True)
        self.text(surface, f"Score: {score}    Wave: {wave}", (WIDTH // 2, 270), COLORS["white"], self.mid, True)
        self.text(surface, "Enter - restart    M - menu", (WIDTH // 2, 340), COLORS["cyan"], self.font, True)
        self.draw_highscores(surface, save_manager, 430)

    def draw_upgrades(self, surface, upgrades):
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 180))
        surface.blit(overlay, (0, 0))
        self.text(surface, "Choose upgrade", (WIDTH // 2, 130), COLORS["cyan"], self.mid, True)
        for i, upgrade in enumerate(upgrades, start=1):
            rect = pygame.Rect(WIDTH // 2 - 260, 190 + i * 92, 520, 70)
            pygame.draw.rect(surface, (18, 22, 42), rect, border_radius=6)
            pygame.draw.rect(surface, upgrade["color"], rect, 2, border_radius=6)
            self.text(surface, f"{i}. {upgrade['title']}", (rect.x + 22, rect.y + 13), upgrade["color"], self.font)
            self.text(surface, upgrade["desc"], (rect.x + 22, rect.y + 42), COLORS["white"], self.small)
