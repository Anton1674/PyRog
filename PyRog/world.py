# world.py
from settings import CHUNK_SIZE, TILE_SIZE
import random

# tile ids
TILE_GRASS = 0
TILE_DIRT = 1
TILE_WATER = 2

class Chunk:
    def __init__(self, cx, cy, tiles):
        self.cx = cx
        self.cy = cy
        self.tiles = tiles  # tiles[y][x]

class World:
    def __init__(self, seed=None):
        self.seed = seed if seed is not None else random.randint(0, 2**31-1)
        self.chunks = {}  # (cx,cy) -> Chunk

    def _chunk_seed(self, cx, cy):
        return (self.seed + cx * 73856093) ^ (cy * 19349663)

    def _tile_seed(self, gx, gy):
        # глобальные координаты тайла (в тайлах)
        # комбинаторный seed для детерминированного результата на каждом тайле
        return (self.seed + gx * 912783 + gy * 47239) & 0xffffffff

    def get_chunk(self, cx, cy):
        key = (cx, cy)
        if key not in self.chunks:
            self.chunks[key] = self.generate_chunk(cx, cy)
        return self.chunks[key]

    def generate_chunk(self, cx, cy):
        # Для кластерности: используем детерминированный базовый стейт для каждого глобального тайла,
        # затем применяем пару проходов "сглаживания" (cellular-like), используя соседей.
        tiles = [[TILE_GRASS] * CHUNK_SIZE for _ in range(CHUNK_SIZE)]

        # compute base state per tile deterministically
        base = [[TILE_GRASS] * CHUNK_SIZE for _ in range(CHUNK_SIZE)]
        for ty in range(CHUNK_SIZE):
            for tx in range(CHUNK_SIZE):
                gx = cx * CHUNK_SIZE + tx
                gy = cy * CHUNK_SIZE + ty
                rnd = random.Random(self._tile_seed(gx, gy))
                r = rnd.random()
                # базовая вероятность (низкая), но мы будем сглаживать для кластеров
                if r < 0.1:
                    base[ty][tx] = TILE_WATER
                elif r < 0.25:
                    base[ty][tx] = TILE_DIRT
                else:
                    base[ty][tx] = TILE_GRASS

        # smoothing passes: смотрим на 8 соседей (используем детерминированную функцию _get_base_at)
        def get_neighbor_state(gx, gy):
            # gx,gy — глобальные тайл-координаты
            rnd = random.Random(self._tile_seed(gx, gy))
            r = rnd.random()
            if r < 0.06:
                return TILE_WATER
            elif r < 0.18:
                return TILE_DIRT
            else:
                return TILE_GRASS

        # делаем 2 прохода сглаживания, формируя реальные tiles
        cur = [[base[y][x] for x in range(CHUNK_SIZE)] for y in range(CHUNK_SIZE)]
        for _ in range(2):
            nxt = [[TILE_GRASS]*CHUNK_SIZE for _ in range(CHUNK_SIZE)]
            for ty in range(CHUNK_SIZE):
                for tx in range(CHUNK_SIZE):
                    gx = cx * CHUNK_SIZE + tx
                    gy = cy * CHUNK_SIZE + ty
                    # count water neighbors and dirt neighbors (включая сам)
                    water_count = 1 if cur[ty][tx] == TILE_WATER else 0
                    dirt_count = 1 if cur[ty][tx] == TILE_DIRT else 0
                    total_neighbors = 1
                    for oy in (-1,0,1):
                        for ox in (-1,0,1):
                            if ox == 0 and oy == 0:
                                continue
                            nxg = gx + ox
                            nyg = gy + oy
                            # если сосед внутри текущ чанка — используем cur, иначе — get_neighbor_state (детерминированно)
                            lx = tx + ox
                            ly = ty + oy
                            if 0 <= lx < CHUNK_SIZE and 0 <= ly < CHUNK_SIZE:
                                s = cur[ly][lx]
                            else:
                                s = get_neighbor_state(nxg, nyg)
                            if s == TILE_WATER:
                                water_count += 1
                            if s == TILE_DIRT:
                                dirt_count += 1
                            total_neighbors += 1
                    # утверждаем новый тип в зависимости от соседей
                    if water_count >= 4:
                        nxt[ty][tx] = TILE_WATER
                    elif dirt_count >= 4:
                        nxt[ty][tx] = TILE_DIRT
                    else:
                        # небольшая вероятность оставаться водой/грязью из базового распределения
                        b = base[ty][tx]
                        nxt[ty][tx] = b
            cur = nxt

        tiles = cur
        return Chunk(cx, cy, tiles)

    def get_tile(self, world_x, world_y):
        """
        world_x, world_y — координаты в тайлах (integer)
        """
        cx = world_x // CHUNK_SIZE
        cy = world_y // CHUNK_SIZE
        if world_x < 0 and world_x % CHUNK_SIZE != 0:
            cx -= 1
        if world_y < 0 and world_y % CHUNK_SIZE != 0:
            cy -= 1
        chunk = self.get_chunk(cx, cy)
        local_x = world_x - cx * CHUNK_SIZE
        local_y = world_y - cy * CHUNK_SIZE
        if 0 <= local_x < CHUNK_SIZE and 0 <= local_y < CHUNK_SIZE:
            return chunk.tiles[local_y][local_x]
        return None

    def is_tile_passable(self, world_x, world_y):
        t = self.get_tile(world_x, world_y)
        if t is None:
            return True
        # вода непроходима для некоторых сущностей, но для игрока мы разрешаем вход, но замедляем
        return t != TILE_WATER
