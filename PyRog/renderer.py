# renderer.py
import pygame
from settings import TILE_SIZE, CHUNK_SIZE, RENDER_CHUNK_RADIUS
from world import TILE_GRASS, TILE_DIRT, TILE_WATER
from camera import Camera

COLORS = {
    TILE_GRASS: (80, 180, 80),
    TILE_DIRT: (150, 110, 60),
    TILE_WATER: (50, 90, 200),
}

class Renderer:
    def __init__(self, world, camera: Camera, entities_manager):
        self.world = world
        self.camera = camera
        self.entities = entities_manager

    def render(self, surface):
        # берем текущие размеры экрана из камеры
        screen_w = self.camera.screen_w
        screen_h = self.camera.screen_h

        left_top_world_x, left_top_world_y = self.camera.screen_to_world_pixel(0, 0)
        right_bottom_world_x, right_bottom_world_y = self.camera.screen_to_world_pixel(screen_w, screen_h)
        left_tile = int(left_top_world_x // TILE_SIZE) - 1
        top_tile = int(left_top_world_y // TILE_SIZE) - 1
        right_tile = int(right_bottom_world_x // TILE_SIZE) + 2
        bottom_tile = int(right_bottom_world_y // TILE_SIZE) + 2

        cx0 = left_tile // CHUNK_SIZE
        cy0 = top_tile // CHUNK_SIZE
        cx1 = right_tile // CHUNK_SIZE
        cy1 = bottom_tile // CHUNK_SIZE

        for cy in range(cy0 - RENDER_CHUNK_RADIUS, cy1 + RENDER_CHUNK_RADIUS + 1):
            for cx in range(cx0 - RENDER_CHUNK_RADIUS, cx1 + RENDER_CHUNK_RADIUS + 1):
                chunk = self.world.get_chunk(cx, cy)
                base_world_x = cx * CHUNK_SIZE
                base_world_y = cy * CHUNK_SIZE
                for ty in range(CHUNK_SIZE):
                    wy = base_world_y + ty
                    for tx in range(CHUNK_SIZE):
                        wx = base_world_x + tx
                        if wx < left_tile or wx > right_tile or wy < top_tile or wy > bottom_tile:
                            continue
                        tile_id = chunk.tiles[ty][tx]
                        color = COLORS.get(tile_id, (255, 0, 255))
                        px = wx * TILE_SIZE
                        py = wy * TILE_SIZE
                        sx, sy = self.camera.world_to_screen_pixel(px, py)
                        rect = pygame.Rect(int(sx), int(sy), TILE_SIZE, TILE_SIZE)
                        pygame.draw.rect(surface, color, rect)
