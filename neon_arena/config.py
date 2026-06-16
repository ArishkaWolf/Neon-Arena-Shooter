WIDTH = 1280
HEIGHT = 720
FPS = 60

WORLD_WIDTH = 2200
WORLD_HEIGHT = 1600

PLAYER_SPEED = 330
PLAYER_RADIUS = 18

SAVE_FILE = "save_data.json"
SETTINGS_FILE = "settings.json"

COLORS = {
    "bg": (8, 10, 22),
    "panel": (18, 22, 42),
    "white": (235, 245, 255),
    "cyan": (56, 245, 255),
    "pink": (255, 55, 180),
    "yellow": (255, 220, 85),
    "green": (70, 255, 155),
    "red": (255, 70, 95),
    "purple": (160, 105, 255),
    "orange": (255, 145, 65),
}

THEMES = [
    {"name": "Cyber Cyan", "grid": (28, 95, 120), "accent": COLORS["cyan"], "wall": (18, 70, 95)},
    {"name": "Violet Core", "grid": (75, 42, 120), "accent": COLORS["purple"], "wall": (55, 35, 88)},
    {"name": "Toxic Green", "grid": (32, 105, 72), "accent": COLORS["green"], "wall": (25, 80, 55)},
    {"name": "Solar Pink", "grid": (120, 45, 85), "accent": COLORS["pink"], "wall": (92, 35, 68)},
]
