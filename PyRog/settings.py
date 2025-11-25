# settings.py

# Fullscreen
FULLSCREEN = True

# экран (по умолчанию — если FULLSCREEN=True, будут переписаны динамически в Game)
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
FPS = 60

# tiles & chunks
TILE_SIZE = 32            # px
CHUNK_SIZE = 16           # tiles per chunk (16x16)
RENDER_CHUNK_RADIUS = 2   # рендер чанков вокруг области видимости

# player
PLAYER_SPEED_WALK = 150   # px/sec
PLAYER_SPEED_RUN = 260    # px/sec
PLAYER_W = 20
PLAYER_H = 28

# world generation
WORLD_SEED = None         # None -> случайный seed

# combat
PLAYER_MAX_HP = 100
ENEMY_MAX_HP = 30

# mobs limit
MAX_ENEMIES = 8

# projectile
PROJECTILE_SPEED = 520.0
PROJECTILE_MAX_RANGE = 720.0  # px

# Colors
COLOR_BG = (60, 60, 80)
COLOR_PLAYER = (240, 230, 140)
COLOR_HEALTH_BG = (40, 40, 40)
COLOR_HEALTH_FG = (200, 30, 30)
