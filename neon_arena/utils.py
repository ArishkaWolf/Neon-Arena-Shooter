import math
import random

import pygame


def clamp(value, low, high):
    return max(low, min(high, value))


def vec_from_angle(angle):
    return pygame.Vector2(math.cos(angle), math.sin(angle))


def angle_to(src, dst):
    delta = pygame.Vector2(dst) - pygame.Vector2(src)
    return math.atan2(delta.y, delta.x)


def random_edge_position(width, height, margin=80):
    side = random.choice(("top", "bottom", "left", "right"))
    if side == "top":
        return pygame.Vector2(random.randint(margin, width - margin), margin)
    if side == "bottom":
        return pygame.Vector2(random.randint(margin, width - margin), height - margin)
    if side == "left":
        return pygame.Vector2(margin, random.randint(margin, height - margin))
    return pygame.Vector2(width - margin, random.randint(margin, height - margin))


def circle_rect_collision(center, radius, rect):
    closest_x = clamp(center.x, rect.left, rect.right)
    closest_y = clamp(center.y, rect.top, rect.bottom)
    return center.distance_squared_to((closest_x, closest_y)) <= radius * radius


def push_circle_out_of_rect(center, radius, rect):
    closest = pygame.Vector2(
        clamp(center.x, rect.left, rect.right),
        clamp(center.y, rect.top, rect.bottom),
    )
    delta = pygame.Vector2(center) - closest
    distance_sq = delta.length_squared()

    if distance_sq > 0:
        distance = math.sqrt(distance_sq)
        if distance >= radius:
            return pygame.Vector2(center)
        return pygame.Vector2(center) + delta / distance * (radius - distance + 0.25)

    # The circle center is inside the rectangle. Push toward the nearest edge;
    # this prevents corner-locking when the player grazes cover diagonally.
    distances = (
        (abs(center.x - rect.left), pygame.Vector2(-1, 0), rect.left - radius),
        (abs(rect.right - center.x), pygame.Vector2(1, 0), rect.right + radius),
        (abs(center.y - rect.top), pygame.Vector2(0, -1), rect.top - radius),
        (abs(rect.bottom - center.y), pygame.Vector2(0, 1), rect.bottom + radius),
    )
    _, normal, target = min(distances, key=lambda item: item[0])
    resolved = pygame.Vector2(center)
    if normal.x:
        resolved.x = target
    else:
        resolved.y = target
    return resolved


def resolve_circle_walls(pos, radius, walls):
    resolved = pygame.Vector2(pos)
    for _ in range(3):
        moved = False
        for wall in walls:
            if circle_rect_collision(resolved, radius, wall):
                new_pos = push_circle_out_of_rect(resolved, radius, wall)
                moved = moved or new_pos.distance_squared_to(resolved) > 0.0001
                resolved = new_pos
        if not moved:
            break
    return resolved


def move_circle_with_walls(pos, velocity, radius, walls, dt):
    next_pos = pygame.Vector2(pos)
    next_pos.x += velocity.x * dt
    next_pos = resolve_circle_walls(next_pos, radius, walls)
    next_pos.y += velocity.y * dt
    next_pos = resolve_circle_walls(next_pos, radius, walls)
    return next_pos


def draw_glow_circle(surface, camera, pos, radius, color, width=0):
    screen = pygame.Vector2(pos) - camera
    for scale, alpha in ((2.5, 25), (1.8, 45), (1.25, 75)):
        glow = pygame.Surface((radius * 6, radius * 6), pygame.SRCALPHA)
        pygame.draw.circle(glow, (*color, alpha), (radius * 3, radius * 3), int(radius * scale), width)
        surface.blit(glow, (screen.x - radius * 3, screen.y - radius * 3), special_flags=pygame.BLEND_ADD)
    pygame.draw.circle(surface, color, screen, radius, width)


def draw_glow_line(surface, camera, start, end, color, width=2):
    a = pygame.Vector2(start) - camera
    b = pygame.Vector2(end) - camera
    pygame.draw.line(surface, (*color,), a, b, width)
    pygame.draw.line(surface, color, a, b, max(1, width // 2))
