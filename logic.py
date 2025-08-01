# logic.py
import sys
import pygame
from pygame.math import Vector2
from config import (
    SCREEN_WIDTH, SCREEN_HEIGHT,
    BASE_SPEED, GRID_WIDTH, GRID_HEIGHT,
    BLACK, WHITE
)
from core import Grid, WallsManager, TerrainManager, PowerUp, Food, Snake
from ai import AdvancedAI
from utils import load_highscore, save_highscore
from effects import ParticleManager, FadeOverlay
from audio import AudioManager
import metrics
import ui  # para game_over_screen y show_stats

class Game:
    def __init__(self, mode: str):
        pygame.init()
        self.mode    = mode
        self.profile = mode.split('_', 1)[1] if '_' in mode else "player"

        # Mundo
        self.grid    = Grid()
        self.walls   = WallsManager()
        self.terrain = TerrainManager()

        # Serpiente
        mid  = Vector2(GRID_WIDTH // 2, GRID_HEIGHT // 2)
        body = [mid - Vector2(i, 0) for i in range(3)]
        self.snake  = Snake(body)

        # Comida y power-ups
        self.food    = Food()
        self.food.randomize(self.snake.body, self.walls.positions)
        self.powerup = None

        # Métricas y replay
        self.steps = 0
        self.path  = []

        # Efectos visuales y audio
        self.particles = ParticleManager()
        self.fade      = FadeOverlay()
        self.audio     = AudioManager()

        # Velocidad y boost
        self.speed_boost = 1
        self.boost_time  = 0
        self.terrain_mod = 1

        # IA si aplica
        if self.profile != "player":
            self.ai = AdvancedAI(profile=self.profile)

        # Puntuación y estado
        self.score  = 0
        self.high   = load_highscore()
        self.paused = False

        # Ventana y fuentes
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("Snake IA")
        self.clock  = pygame.time.Clock()
        self.font   = pygame.font.SysFont("consolas", 24)
        self.font_l = pygame.font.SysFont("consolas", 48)

    def run(self):
        while True:
            self._handle_events()

            if not self.paused:
                # IA o jugador decide dirección
                if self.profile != "player":
                    d = self.ai.choose(
                        self.snake, self.food, self.powerup, self.walls.positions
                    )
                    self.snake.set_direction(d)

                # Mover serpiente
                alive = self.snake.move(self.walls.positions)
                self.audio.on_move()
                self.steps += 1
                head = self.snake.head
                self.path.append((int(head.x), int(head.y)))

                if not alive:
                    self.audio.play('death')
                    metrics.record_session(
                        self.profile, self.steps, self.steps, self.score
                    )
                    choice = ui.game_over_screen(self)
                    if choice == "ver_replay":
                        self._replay()
                        continue
                    if choice == "jugar_de_nuevo":
                        self.__init__(self.mode)
                        continue
                    if choice == "ver_estadisticas":
                        ui.show_stats(self)
                        continue
                    # 'menu_principal'
                    return

                # Colisión con comida
                hx, hy = int(head.x), int(head.y)
                if (hx, hy) == (int(self.food.pos.x), int(self.food.pos.y)):
                    self._eat_food(hx, hy)
                else:
                    self.snake.trim_tail()

                # Colisión con power-up
                if (self.powerup and
                    (hx, hy) == (int(self.powerup.pos.x), int(self.powerup.pos.y))):
                    self._eat_powerup(hx, hy)

                # Actualizar muros y terreno
                self.walls.update(self.snake, self.food, self.powerup)
                self.terrain.update(
                    self.snake, self.food, self.walls.positions, self.powerup
                )

                # Modificador de terreno
                if (hx, hy) in self.terrain.ice:
                    self.terrain_mod = 0.5
                elif (hx, hy) in self.terrain.oil:
                    self.terrain_mod = 1.5
                else:
                    self.terrain_mod = 1

                # Reducir boost
                if self.boost_time > 0:
                    self.boost_time -= 1
                else:
                    self.speed_boost = 1

            # Actualizar efectos
            self.particles.update()
            self.fade.update()

            # Dibujar todo
            self._draw()
            self.particles.draw(self.screen)
            self.fade.draw(self.screen)

            # Control de FPS
            speed = (BASE_SPEED + self.score // 5) * self.speed_boost * self.terrain_mod
            self.clock.tick(max(1, int(speed)))

    def _handle_events(self):
        for e in pygame.event.get():
            if e.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if e.type == pygame.KEYDOWN:
                # Pausa con fade
                if e.key == pygame.K_p:
                    self.paused = not self.paused
                    if self.paused:
                        self.fade.fade_in()
                    else:
                        self.fade.fade_out()
                # Control de volumen
                elif e.key in (pygame.K_PLUS, pygame.K_EQUALS):
                    self.audio.adjust_volume(+0.1)
                elif e.key == pygame.K_MINUS:
                    self.audio.adjust_volume(-0.1)
                elif e.key == pygame.K_m:
                    self.audio.toggle_mute()
                # Movimiento del jugador
                if self.profile == "player" and not self.paused:
                    dirs = {
                        pygame.K_UP:    Vector2(0, -1),
                        pygame.K_DOWN:  Vector2(0,  1),
                        pygame.K_LEFT:  Vector2(-1, 0),
                        pygame.K_RIGHT: Vector2(1,  0),
                    }
                    if e.key in dirs:
                        self.snake.set_direction(dirs[e.key])

    def _eat_food(self, hx, hy):
        self.score += 1
        self.audio.play('eat')
        self.audio.update_music(self.score)
        cx = hx * self.grid.tile + self.grid.tile // 2
        cy = hy * self.grid.tile + self.grid.tile // 2
        self.particles.emit((cx, cy), count=30)
        self.food.randomize(self.snake.body, self.walls.positions)
        if self.score % 5 == 0:
            pu = PowerUp()
            pu.place(self.snake.body, self.walls.positions, self.food.pos)
            self.powerup = pu

    def _eat_powerup(self, hx, hy):
        self.audio.play('eat')
        self.speed_boost = 2
        self.boost_time  = 50
        cx = hx * self.grid.tile + self.grid.tile // 2
        cy = hy * self.grid.tile + self.grid.tile // 2
        self.particles.emit((cx, cy), count=40)
        self.powerup = None
        self.walls.positions.discard((hx, hy))
        self.terrain.ice.discard((hx, hy))
        self.terrain.oil.discard((hx, hy))

    def _draw(self):
        self.screen.fill(BLACK)
        self.grid.draw(self.screen)
        self.walls.draw(self.screen)
        self.terrain.draw(self.screen)
        self.snake.draw(self.screen)
        self.food.draw(self.screen)
        if self.powerup:
            self.powerup.draw(self.screen)
        self.screen.blit(self.font.render(f"Puntos: {self.score}", True, WHITE), (10, 10))
        self.screen.blit(self.font.render(f"Récord: {self.high}", True, WHITE), (10, 40))
        if self.paused:
            txt = self.font_l.render("PAUSA", True, WHITE)
            self.screen.blit(
                txt,
                ((SCREEN_WIDTH - txt.get_width()) // 2,
                 (SCREEN_HEIGHT - txt.get_height()) // 2)
            )
        pygame.display.flip()

    def _replay(self):
        clock = pygame.time.Clock()
        for i, (x, y) in enumerate(self.path):
            self.screen.fill(BLACK)
            self.grid.draw(self.screen)
            for px, py in self.path[:i+1]:
                pygame.draw.rect(
                    self.screen, WHITE,
                    (px * self.grid.tile, py * self.grid.tile,
                     self.grid.tile, self.grid.tile),
                    1
                )
            pygame.display.flip()
            clock.tick(20)
