# player.py
import pygame
from settings import TILE_SIZE, PLAYER_SPEED_WALK, PLAYER_SPEED_RUN, COLOR_PLAYER, PLAYER_MAX_HP
import math
from world import TILE_WATER, TILE_DIRT  # импортируем типы тайлов для замедления

class Player:
    def __init__(self, x=0, y=0, w=20, h=28):
        self.x = x
        self.y = y
        self.w = w
        self.h = h
        self.hp = PLAYER_MAX_HP
        self.facing = (1, 0)
        self.melee_cooldown = 0.25
        self.melee_timer = 0.0

    def player_posotion(self):
        return self.x, self.y, self.w, self.h

    def update(self, dt, keys, world, entities):
        vx = 0
        vy = 0
        if keys[pygame.K_LSHIFT] or keys[pygame.K_RSHIFT]:
            base_speed = PLAYER_SPEED_RUN
        else:
            base_speed = PLAYER_SPEED_WALK

        if keys[pygame.K_w] or keys[pygame.K_UP]:
            vy -= 1
        if keys[pygame.K_s] or keys[pygame.K_DOWN]:
            vy += 1
        if keys[pygame.K_a] or keys[pygame.K_LEFT]:
            vx -= 1
        if keys[pygame.K_d] or keys[pygame.K_RIGHT]:
            vx += 1

        if vx != 0 or vy != 0:
            mag = math.hypot(vx, vy)
            vx /= mag
            vy /= mag
            self.facing = (vx, vy)

        # Desired movement vector (unit direction * speed * dt) — пока без учёта замедления
        desired_dx = vx * base_speed * dt
        desired_dy = vy * base_speed * dt

        # Предполагаемая новая позиция
        tentative_x = self.x + desired_dx
        tentative_y = self.y + desired_dy

        # Получаем коэффициент замедления в зависимости от тайлов под bbox новой позиции.
        # Если есть вода -> 0.3, если есть грунт (dirt) -> 0.85, иначе 1.0.
        slow_factor = self._calculate_slow_factor(tentative_x, tentative_y, world)
        # применяем замедление
        new_x = self.x + vx * base_speed * slow_factor * dt
        new_y = self.y + vy * base_speed * slow_factor * dt

        # Коллизии: пытаемся двигаться по осям отдельно для "скольжения" вдоль препятствий
        if not self._position_passable(new_x, new_y, world):
            if self._position_passable(new_x, self.y, world):
                self.x = new_x
            elif self._position_passable(self.x, new_y, world):
                self.y = new_y
            else:
                # полностью заблокировано — остаёмся на месте
                pass
        else:
            self.x = new_x
            self.y = new_y

        # melee
        self.melee_timer = max(0.0, self.melee_timer - dt)
        if keys[pygame.K_SPACE] and self.melee_timer == 0.0:
            self.melee_timer = self.melee_cooldown
            self.do_melee(entities)

    def _calculate_slow_factor(self, nx, ny, world):
        """
        Вернуть коэффициент замедления (float):
         - 0.3 если bbox пересекает хотя бы один тайл воды (наибольшее замедление)
         - иначе 0.85 если пересекает хотя бы один тайл грунта (dirt)
         - иначе 1.0
        """
        left = nx - self.w / 2
        right = nx + self.w / 2
        top = ny - self.h / 2
        bottom = ny + self.h / 2

        left_t = int(math.floor(left / TILE_SIZE))
        right_t = int(math.floor(right / TILE_SIZE))
        top_t = int(math.floor(top / TILE_SIZE))
        bottom_t = int(math.floor(bottom / TILE_SIZE))

        found_water = False
        found_dirt = False

        for ty in range(top_t, bottom_t + 1):
            for tx in range(left_t, right_t + 1):
                t = world.get_tile(tx, ty)
                if t == TILE_WATER:
                    found_water = True
                    return 0.3
                if t == TILE_DIRT:
                    found_dirt = True
        if found_water:
            return 0.3
        if found_dirt:
            return 0.85
        return 1.0

    def do_melee(self, entities):
        reach = 36
        w = 28
        h = 28
        dx, dy = self.facing
        cx = self.x + dx * (reach / 2 + self.w / 2)
        cy = self.y + dy * (reach / 2 + self.h / 2)
        rect = pygame.Rect(cx - w/2, cy - h/2, w, h)
        for e in entities.enemies[:]:
            er = pygame.Rect(e.x - e.w/2, e.y - e.h/2, e.w, e.h)
            if rect.colliderect(er):
                e.take_damage(12)

    def take_damage(self, amount):
        self.hp -= amount
        if self.hp <= 0:
            self.hp = 0
            print("Player died (prototype)")

    def _position_passable(self, nx, ny, world):
        # предотвращает попадание игрока в твёрдые непроходимые тайлы (если такие будут)
        left = nx - self.w/2
        right = nx + self.w/2
        top = ny - self.h/2
        bottom = ny + self.h/2
        left_t = int(math.floor(left / TILE_SIZE))
        right_t = int(math.floor(right / TILE_SIZE))
        top_t = int(math.floor(top / TILE_SIZE))
        bottom_t = int(math.floor(bottom / TILE_SIZE))
        for ty in range(top_t, bottom_t + 1):
            for tx in range(left_t, right_t + 1):
                tile = world.get_tile(tx, ty)
                # если появятся непроходимые для игрока тайлы (напр. стены) — проверяем здесь
                # текущая реализация: считаем, что вода не блокирует игрока (только замедляет),
                # поэтому пропускаем TILE_WATER как проходной
                if tile is None:
                    continue
                if tile == TILE_WATER:
                    continue
                # если появится иной непроходимый тип — вернуть False
                # (в данном прототипе таких нет, поэтому всегда True)
        return True

    def draw(self, surface, camera):
        sx, sy = camera.world_to_screen_pixel(self.x, self.y)
        rect = pygame.Rect(sx - self.w//2, sy - self.h//2, self.w, self.h)
        pygame.draw.rect(surface, COLOR_PLAYER, rect)
        from settings import PLAYER_MAX_HP, COLOR_HEALTH_BG, COLOR_HEALTH_FG
        bar_w = 40
        bar_h = 6
        hp_ratio = max(0, self.hp) / PLAYER_MAX_HP
        bx = sx - bar_w//2
        by = sy - self.h//2 - 12
        pygame.draw.rect(surface, COLOR_HEALTH_BG, (bx, by, bar_w, bar_h))
        pygame.draw.rect(surface, COLOR_HEALTH_FG, (bx+1, by+1, int((bar_w-2)*hp_ratio), bar_h-2))
