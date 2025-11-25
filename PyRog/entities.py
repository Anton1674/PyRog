# entities.py
import pygame
import math
import random

import player
from settings import ENEMY_MAX_HP, TILE_SIZE, MAX_ENEMIES, PROJECTILE_SPEED, PROJECTILE_MAX_RANGE
from camera import Camera

def dist(a,b,c,d):
    return math.hypot(a-c, b-d)

class Entity:
    def update(self, dt):
        pass
    def draw(self, surface, camera):
        pass

class Projectile(Entity):
    def __init__(self, x, y, vx, vy, speed, damage, max_range):
        self.x = x
        self.y = y
        self.vx = vx
        self.vy = vy
        self.speed = speed
        self.damage = damage
        self.max_range = max_range
        self.travelled = 0.0
        self.alive = True
        self.w = 6
        self.h = 6

    def update(self, dt, world, entities):
        dx = self.vx * self.speed * dt
        dy = self.vy * self.speed * dt
        self.x += dx
        self.y += dy
        self.travelled += math.hypot(dx, dy)
        if self.travelled >= self.max_range:
            self.alive = False
            return
        # collision with enemies
        for e in entities.enemies:
            if e.alive:
                er = pygame.Rect(e.x - e.w/2, e.y - e.h/2, e.w, e.h)
                pr = pygame.Rect(self.x - self.w/2, self.y - self.h/2, self.w, self.h)
                if pr.colliderect(er):
                    e.take_damage(self.damage)
                    self.alive = False
                    return

    def draw(self, surface, camera):
        sx, sy = camera.world_to_screen_pixel(self.x, self.y)
        pygame.draw.rect(surface, (220,220,60), (sx - self.w//2, sy - self.h//2, self.w, self.h))

class Enemy(Entity):
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.w = 20
        self.h = 26
        self.hp = ENEMY_MAX_HP
        self.state = 'patrol'
        self.speed = 80.0
        self.patrol_points = self._generate_patrol_points()
        self.current_patrol_index = 0
        self.aggro_radius = 220
        self.attack_range = 26
        self.attack_cooldown = 1.0
        self.attack_timer = 0.0
        self.alive = True

    def _generate_patrol_points(self):
        dx1 = random.randint(-80, 80)
        dy1 = random.randint(-80, 80)
        dx2 = random.randint(-160, 160)
        dy2 = random.randint(-160, 160)
        return [(self.x + dx1, self.y + dy1), (self.x + dx2, self.y + dy2)]

    def update(self, dt, world, player, entities):
        if not self.alive:
            return
        self.attack_timer = max(0.0, self.attack_timer - dt)
        d = dist(self.x, self.y, player.x, player.y)
        if self.state in ('patrol', 'idle'):
            if d < self.aggro_radius:
                self.state = 'alert'
            else:
                self._patrol_update(dt)
        elif self.state == 'alert':
            self.state = 'chase'
        elif self.state == 'chase':
            if d <= self.attack_range:
                self.state = 'attack'
            elif d > self.aggro_radius * 1.2:
                self.state = 'patrol'
            else:
                self._move_towards(player.x, player.y, dt, world)
        elif self.state == 'attack':
            if d > self.attack_range + 8:
                self.state = 'chase'
            else:
                if self.attack_timer == 0.0:
                    self.attack_timer = self.attack_cooldown
                    player.take_damage(8)

    def _patrol_update(self, dt):
        tx, ty = self.patrol_points[self.current_patrol_index]
        if dist(self.x, self.y, tx, ty) < 6:
            self.current_patrol_index = (self.current_patrol_index + 1) % len(self.patrol_points)
            tx, ty = self.patrol_points[self.current_patrol_index]
        self._move_towards(tx, ty, dt, None)

    def _move_towards(self, tx, ty, dt, world):
        dx = tx - self.x
        dy = ty - self.y
        d = math.hypot(dx, dy)
        if d == 0:
            return
        nx = dx / d
        ny = dy / d
        self.x += nx * self.speed * dt
        self.y += ny * self.speed * dt

    def take_damage(self, amount):
        self.hp -= amount
        if self.hp <= 0:
            self.alive = False

    def draw(self, surface, camera):
        sx, sy = camera.world_to_screen_pixel(self.x, self.y)
        rect = pygame.Rect(sx - self.w//2, sy - self.h//2, self.w, self.h)
        pygame.draw.rect(surface, (180,60,60), rect)
        bar_w = 32
        bar_h = 5
        bx = sx - bar_w//2
        by = sy - self.h//2 - 10
        pygame.draw.rect(surface, (40,40,40), (bx, by, bar_w, bar_h))
        if self.hp > 0:
            pygame.draw.rect(surface, (50,200,50), (bx+1, by+1, int((bar_w-2) * max(0,self.hp)/ENEMY_MAX_HP), bar_h-2))

class EntitiesManager:
    def __init__(self, world, player, camera):
        self.world = world
        self.player = player
        self.enemies = []
        self.projectiles = []
        self.spawn_timer = 0.0
        self.spawn_interval = 2.0
        self.camera = camera

    def update(self, dt):
        self.spawn_timer -= dt
        visible_enemies = 0
        cam_rect = pygame.Rect(player.Player.player_posotion)

        for e in self.enemies:
            # Проверка: враг попадает в экран
            if cam_rect.colliderect(pygame.Rect(e.x - e.w / 2, e.y - e.h / 2, e.w, e.h)):
                visible_enemies += 1
                print(visible_enemies)
        if self.spawn_timer <= 0:
            self.spawn_timer = self.spawn_interval
            # только если количество врагов меньше лимита
            if visible_enemies < 6 and len(self.enemies) < MAX_ENEMIES:
                self._try_spawn_near_player()

        for e in self.enemies[:]:
            if e.alive:
                e.update(dt, self.world, self.player, self)
            else:
                try:
                    self.enemies.remove(e)
                except ValueError:
                    pass

        for p in self.projectiles[:]:
            p.update(dt, self.world, self)
            if not p.alive:
                try:
                    self.projectiles.remove(p)
                except ValueError:
                    pass

    def draw(self, surface, camera):
        for e in self.enemies:
            e.draw(surface, camera)
        for p in self.projectiles:
            p.draw(surface, camera)

    def player_shoot(self, target_world_pos):
        # target_world_pos — координаты в мировых пикселях
        tx, ty = target_world_pos
        sx = self.player.x
        sy = self.player.y
        dx = tx - sx
        dy = ty - sy
        d = math.hypot(dx, dy)
        if d == 0:
            return
        vx = dx / d
        vy = dy / d
        speed = PROJECTILE_SPEED
        max_range = min(PROJECTILE_MAX_RANGE, d)  # ограничим дальность максимальным значением
        p = Projectile(sx + vx* (self.player.w/2 + 6), sy + vy*(self.player.h/2 + 6), vx, vy, speed, damage=14, max_range=max_range)
        self.projectiles.append(p)

    def _try_spawn_near_player(self):
        attempts = 8
        for _ in range(attempts):
            ang = random.random() * 2*math.pi
            r = random.uniform(220, 420)
            sx = self.player.x + math.cos(ang) * r
            sy = self.player.y + math.sin(ang) * r
            tx = int(sx // TILE_SIZE)
            ty = int(sy // TILE_SIZE)
            if self.world.is_tile_passable(tx, ty):
                self.enemies.append(Enemy(sx, sy))
                break
