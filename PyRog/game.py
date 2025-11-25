# game.py
import pygame
import random
from settings import SCREEN_WIDTH, SCREEN_HEIGHT, FPS, WORLD_SEED, COLOR_BG, FULLSCREEN
from world import World
from player import Player
from camera import Camera
from renderer import Renderer
from entities import EntitiesManager

class Game:
    def __init__(self):
        if FULLSCREEN:
            info = pygame.display.Info()
            self.screen = pygame.display.set_mode((info.current_w, info.current_h), pygame.FULLSCREEN)
            import settings
            settings.SCREEN_WIDTH = info.current_w
            settings.SCREEN_HEIGHT = info.current_h
        else:
            self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))

        pygame.display.set_caption("2D Open World — Prototype (Stage 2)")
        self.clock = pygame.time.Clock()

        seed = WORLD_SEED if WORLD_SEED is not None else random.randint(0, 2**31-1)
        print("World seed:", seed)
        self.world = World(seed)

        from settings import PLAYER_W, PLAYER_H
        self.player = Player(x=0, y=0, w=PLAYER_W, h=PLAYER_H)

        from settings import SCREEN_WIDTH as SW, SCREEN_HEIGHT as SH
        self.camera = Camera(self.player, SW, SH)

        self.entities = EntitiesManager(self.world, self.player, self.camera)

        self.renderer = Renderer(self.world, self.camera, self.entities)

        self.running = True

    def handle_events(self):
        for ev in pygame.event.get():
            if ev.type == pygame.QUIT:
                self.running = False
            elif ev.type == pygame.KEYDOWN:
                if ev.key == pygame.K_ESCAPE:
                    self.running = False
            elif ev.type == pygame.MOUSEBUTTONDOWN:
                if ev.button == 1:  # левая кнопка
                    mx, my = ev.pos
                    # конвертируем экранные координаты мыши в мировые
                    world_x, world_y = self.camera.screen_to_world_pixel(mx, my)
                    self.entities.player_shoot(target_world_pos=(world_x, world_y))

    def run(self):
        while self.running:
            dt = self.clock.tick(FPS) / 1000.0
            self.handle_events()
            keys = pygame.key.get_pressed()
            self.player.update(dt, keys, self.world, self.entities)
            self.entities.update(dt)
            self.camera.update()
            self.screen.fill(COLOR_BG)
            self.renderer.render(self.screen)
            self.player.draw(self.screen, self.camera)
            self.entities.draw(self.screen, self.camera)
            pygame.display.flip()
