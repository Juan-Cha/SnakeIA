# core.py
import random
import heapq
import pygame
from pygame.math import Vector2
from config import (
    TILE_SIZE, GRID_WIDTH, GRID_HEIGHT,
    GRID_COLOR, RED, GRAY, ICE_COLOR, OIL_COLOR, YELLOW,
    GREEN, GREEN_HEAD
)

class Grid:
    def __init__(self):
        self.width  = GRID_WIDTH
        self.height = GRID_HEIGHT
        self.tile   = TILE_SIZE

    def draw(self, surf):
        w, h, t = self.width, self.height, self.tile
        for x in range(0, w*t, t):
            pygame.draw.line(surf, GRID_COLOR, (x, 0), (x, h*t))
        for y in range(0, h*t, t):
            pygame.draw.line(surf, GRID_COLOR, (0, y), (w*t, y))
        pygame.draw.rect(surf, RED, (0, 0, w*t, h*t), 2)

class WallsManager:
    def __init__(self):
        self.grid           = Grid()
        self.positions      = set()
        self.spawn_interval = 200
        self.duration       = 150
        self.timer_spawn    = 0
        self.timer_clear    = 0
        self.count          = 10
        self.min_spawn      = 50
        self.min_duration   = 50

    def update(self, snake, food, powerup):
        self.timer_spawn += 1
        if self.timer_spawn >= self.spawn_interval:
            self._generate(snake.body, food.pos, powerup.pos if powerup else None)
            self.timer_spawn = 0
            self.timer_clear = 0
            self.count       += 2
            self.spawn_interval = max(self.min_spawn, self.spawn_interval - 10)
            self.duration       = max(self.min_duration, self.duration - 5)
        if self.positions:
            self.timer_clear += 1
            if self.timer_clear >= self.duration:
                self.positions.clear()

    def _generate(self, snake_body, food_pos, powerup_pos):
        occ = {(int(p.x), int(p.y)) for p in snake_body}
        occ.add((int(food_pos.x), int(food_pos.y)))
        if powerup_pos:
            occ.add((int(powerup_pos.x), int(powerup_pos.y)))
        self.positions.clear()
        attempts = 0
        while len(self.positions) < self.count and attempts < self.count*5:
            x = random.randint(0, self.grid.width-1)
            y = random.randint(0, self.grid.height-1)
            coord = (x, y)
            if coord not in occ:
                self.positions.add(coord)
                occ.add(coord)
            attempts += 1

    def draw(self, surf):
        t = self.grid.tile
        for x, y in self.positions:
            pygame.draw.rect(surf, GRAY, (x*t, y*t, t, t))

class TerrainManager:
    def __init__(self):
        self.grid           = Grid()
        self.ice            = set()
        self.oil            = set()
        self.spawn_interval = 300
        self.duration       = 200
        self.timer_spawn    = 0
        self.timer_clear    = 0
        self.count          = 5
        self.min_spawn      = 100
        self.min_duration   = 50

    def update(self, snake, food, walls, powerup):
        self.timer_spawn += 1
        if self.timer_spawn >= self.spawn_interval:
            self._generate(snake.body, food.pos, walls, powerup.pos if powerup else None)
            self.timer_spawn = 0
            self.timer_clear = 0
            self.count         += 1
            self.spawn_interval = max(self.min_spawn, self.spawn_interval - 10)
            self.duration       = max(self.min_duration, self.duration - 10)
        if self.timer_clear < self.duration:
            self.timer_clear += 1
        else:
            self.ice.clear()
            self.oil.clear()

    def _generate(self, snake_body, food_pos, walls, powerup_pos):
        occ = {(int(p.x), int(p.y)) for p in snake_body} | walls
        occ.add((int(food_pos.x), int(food_pos.y)))
        if powerup_pos:
            occ.add((int(powerup_pos.x), int(powerup_pos.y)))
        self.ice.clear()
        self.oil.clear()
        attempts = 0
        while len(self.ice) + len(self.oil) < self.count and attempts < self.count*5:
            x = random.randint(0, self.grid.width-1)
            y = random.randint(0, self.grid.height-1)
            coord = (x, y)
            if coord not in occ:
                if random.random() < 0.5:
                    self.ice.add(coord)
                else:
                    self.oil.add(coord)
                occ.add(coord)
            attempts += 1

    def draw(self, surf):
        t = self.grid.tile
        for x, y in self.ice:
            pygame.draw.rect(surf, ICE_COLOR, (x*t, y*t, t, t))
        for x, y in self.oil:
            pygame.draw.rect(surf, OIL_COLOR, (x*t, y*t, t, t))

class PowerUp:
    def __init__(self):
        self.grid = Grid()
        self.pos  = Vector2()

    def place(self, snake_body, walls, food_pos):
        occ = {(int(p.x), int(p.y)) for p in snake_body} | walls
        occ.add((int(food_pos.x), int(food_pos.y)))
        while True:
            x = random.randint(0, self.grid.width-1)
            y = random.randint(0, self.grid.height-1)
            if (x, y) not in occ:
                self.pos = Vector2(x, y)
                break

    def draw(self, surf):
        t = self.grid.tile
        cx = int(self.pos.x*t + t/2)
        cy = int(self.pos.y*t + t/2)
        pygame.draw.circle(surf, YELLOW, (cx, cy), t//2)

class Food:
    def __init__(self):
        self.grid = Grid()
        self.pos  = Vector2()

    def randomize(self, snake_body, walls, powerup_pos=None):
        occ = {(int(p.x), int(p.y)) for p in snake_body} | walls
        if powerup_pos:
            occ.add((int(powerup_pos.x), int(powerup_pos.y)))
        while True:
            x = random.randint(0, self.grid.width-1)
            y = random.randint(0, self.grid.height-1)
            if (x, y) not in occ:
                self.pos = Vector2(x, y)
                break

    def draw(self, surf):
        t = self.grid.tile
        pygame.draw.rect(surf, RED, (self.pos.x*t, self.pos.y*t, t, t))

class Snake:
    def __init__(self, body):
        self.grid           = Grid()
        self.body           = [Vector2(p) for p in body]
        self.direction      = Vector2(1, 0)
        self.next_direction = Vector2(1, 0)

    @property
    def head(self):
        return self.body[0]

    def set_direction(self, v: Vector2):
        if v + self.direction != Vector2(0, 0):
            self.next_direction = v

    def move(self, walls):
        self.direction = self.next_direction
        new_head = self.head + self.direction
        # Colisión bordes
        if not (0 <= new_head.x < self.grid.width and 0 <= new_head.y < self.grid.height):
            return False
        # Colisión muros internos
        if (int(new_head.x), int(new_head.y)) in walls:
            return False
        # Colisión cola
        if new_head in self.body:
            return False
        self.body.insert(0, new_head)
        return True

    def trim_tail(self):
        self.body.pop()

    def draw(self, surf):
        t = self.grid.tile
        for i, p in enumerate(self.body):
            col = GREEN_HEAD if i == 0 else GREEN
            pygame.draw.rect(surf, col, (p.x*t, p.y*t, t, t))
