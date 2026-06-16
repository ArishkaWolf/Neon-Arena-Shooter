import random

import pygame


class Particle:
    def __init__(self, pos, velocity, color, lifetime, radius):
        self.pos = pygame.Vector2(pos)
        self.velocity = pygame.Vector2(velocity)
        self.color = color
        self.lifetime = lifetime
        self.max_lifetime = lifetime
        self.radius = radius

    def update(self, dt):
        self.lifetime -= dt
        self.pos += self.velocity * dt
        self.velocity *= 0.94

    def draw(self, surface, camera):
        if self.lifetime <= 0:
            return
        alpha = max(0, min(255, int(255 * self.lifetime / self.max_lifetime)))
        size = max(1, int(self.radius * self.lifetime / self.max_lifetime))
        tmp = pygame.Surface((size * 8, size * 8), pygame.SRCALPHA)
        pygame.draw.circle(tmp, (*self.color, alpha), (size * 4, size * 4), size * 3)
        surface.blit(tmp, pygame.Vector2(self.pos) - camera - (size * 4, size * 4), special_flags=pygame.BLEND_ADD)


class FloatingText:
    def __init__(self, text, pos, color):
        self.text = str(text)
        self.pos = pygame.Vector2(pos)
        self.color = color
        self.lifetime = 0.75
        self.max_lifetime = 0.75

    def update(self, dt):
        self.lifetime -= dt
        self.pos.y -= 45 * dt

    def draw(self, surface, camera, font):
        alpha = max(0, min(255, int(255 * self.lifetime / self.max_lifetime)))
        image = font.render(self.text, True, self.color)
        image.set_alpha(alpha)
        surface.blit(image, pygame.Vector2(self.pos) - camera)


class ParticleSystem:
    def __init__(self):
        self.particles = []
        self.texts = []

    def burst(self, pos, color, count=16, power=180):
        for _ in range(count):
            velocity = pygame.Vector2(random.uniform(-1, 1), random.uniform(-1, 1))
            if velocity.length_squared() == 0:
                velocity = pygame.Vector2(1, 0)
            velocity.scale_to_length(random.uniform(power * 0.25, power))
            self.particles.append(Particle(pos, velocity, color, random.uniform(0.25, 0.75), random.randint(2, 5)))

    def explosion(self, pos, color):
        self.burst(pos, color, 42, 430)

    def trail(self, pos, color):
        self.particles.append(Particle(pos, pygame.Vector2(random.uniform(-35, 35), random.uniform(-35, 35)), color, 0.22, 2))

    def damage_text(self, text, pos, color):
        self.texts.append(FloatingText(text, pos, color))

    def update(self, dt):
        for particle in self.particles:
            particle.update(dt)
        self.particles = [p for p in self.particles if p.lifetime > 0]
        for text in self.texts:
            text.update(dt)
        self.texts = [t for t in self.texts if t.lifetime > 0]

    def draw(self, surface, camera, font):
        for particle in self.particles:
            particle.draw(surface, camera)
        for text in self.texts:
            text.draw(surface, camera, font)
