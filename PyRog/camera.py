# camera.py
from settings import SCREEN_WIDTH, SCREEN_HEIGHT, TILE_SIZE

class Camera:
    def __init__(self, target, screen_w, screen_h):
        self.target = target
        self.screen_w = screen_w
        self.screen_h = screen_h
        # камера хранит смещение в пикселях — верхний левый угол мира, отображаемый в (0,0) экрана
        self.offset_x = 0
        self.offset_y = 0
        self.update()  # инициализируем

    def update(self):
        # удерживаем цель в центре экрана
        self.offset_x = self.target.x - self.screen_w // 2
        self.offset_y = self.target.y - self.screen_h // 2

    def world_to_screen_pixel(self, world_x, world_y):
        return int(world_x - self.offset_x), int(world_y - self.offset_y)

    def screen_to_world_pixel(self, screen_x, screen_y):
        return screen_x + self.offset_x, screen_y + self.offset_y
