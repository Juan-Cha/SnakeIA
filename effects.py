# effects.py
import pygame, random
from pygame.math import Vector2
from config import SCREEN_WIDTH, SCREEN_HEIGHT

class Particle:
    def __init__(self, pos):
        self.pos = Vector2(pos)
        self.vel = Vector2(random.uniform(-1,1), random.uniform(-1,1))*random.uniform(2,5)
        self.timer = random.randint(20,40)
        self.max_timer = self.timer
        self.radius = random.randint(2,5)

    def update(self):
        self.pos += self.vel
        self.timer -= 1

    def alive(self):
        return self.timer > 0

    def draw(self, surf):
        # radiu decrece con el tiempo
        r = int(self.radius * (self.timer/self.max_timer))
        if r > 0:
            pygame.draw.circle(surf, (255,255,255), (int(self.pos.x), int(self.pos.y)), r)

class ParticleManager:
    def __init__(self):
        self.particles = []

    def emit(self, pos, count=20):
        for _ in range(count):
            self.particles.append(Particle(pos))

    def update(self):
        for p in self.particles[:]:
            p.update()
            if not p.alive():
                self.particles.remove(p)

    def draw(self, surf):
        for p in self.particles:
            p.draw(surf)

class FadeOverlay:
    def __init__(self):
        self.surface = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        self.surface.fill((0,0,0))
        self.alpha = 0
        self.target = 0
        self.step = 15

    def fade_in(self):
        self.target = 150

    def fade_out(self):
        self.target = 0

    def update(self):
        if self.alpha < self.target:
            self.alpha = min(self.target, self.alpha + self.step)
        elif self.alpha > self.target:
            self.alpha = max(self.target, self.alpha - self.step)

    def draw(self, surf):
        if self.alpha > 0:
            self.surface.set_alpha(self.alpha)
            surf.blit(self.surface, (0,0))
