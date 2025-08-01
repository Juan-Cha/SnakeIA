# game.py
import sys, pygame
from pygame.math import Vector2
from config import SCREEN_WIDTH, SCREEN_HEIGHT, BASE_SPEED, GRID_WIDTH, GRID_HEIGHT
from config import BLACK, WHITE, BLUE, RED
from core import Grid, WallsManager, TerrainManager, PowerUp, Food, Snake
from ai import AdvancedAI
from utils import load_highscore, save_highscore
from effects import ParticleManager, FadeOverlay
from audio import AudioManager
import metrics

class Game:
    def __init__(self, mode: str):
        pygame.init()
        self.mode    = mode
        self.profile = mode.split('_',1)[1] if '_' in mode else "player"

        # Mundo
        self.grid    = Grid()
        self.walls   = WallsManager()
        self.terrain = TerrainManager()

        # Serpiente
        mid  = Vector2(GRID_WIDTH // 2, GRID_HEIGHT // 2)
        body = [mid - Vector2(i, 0) for i in range(3)]
        self.snake  = Snake(body)

        # Comida y power-ups
        self.food    = Food(); self.food.randomize(self.snake.body, self.walls.positions)
        self.powerup = None

        # Replay y métricas
        self.path    = []            # registra (x,y) cada tick
        self.steps   = 0             # contaje de movimientos

        # Efectos y audio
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

        # Pygame ventana
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("Snake IA Avanzada")
        self.clock  = pygame.time.Clock()
        self.font   = pygame.font.SysFont("consolas",24)
        self.font_l = pygame.font.SysFont("consolas",48)

    def run(self):
        while True:
            self._handle_events()

            if not self.paused:
                # IA decide
                if self.profile != "player":
                    d = self.ai.choose(self.snake, self.food, self.powerup, self.walls.positions)
                    self.snake.set_direction(d)

                # Mover serpiente
                alive = self.snake.move(self.walls.positions)
                self.audio.on_move()
                self.steps += 1
                self.path.append((int(self.snake.head.x), int(self.snake.head.y)))

                if not alive:
                    self.audio.play('death')
                    # grabar métricas
                    metrics.record_session(self.profile, self.steps, self.steps, self.score)
                    choice = self._game_over_screen()
                    if choice == "replay":
                        self._replay()
                        continue
                    if choice == "retry":
                        self.__init__(self.mode)
                        continue
                    return

                # Comer comida
                hx, hy = int(self.snake.head.x), int(self.snake.head.y)
                if (hx, hy) == (int(self.food.pos.x), int(self.food.pos.y)):
                    self.score += 1
                    self.audio.play('eat')
                    self.audio.update_music(self.score)
                    cx = hx * self.grid.tile + self.grid.tile//2
                    cy = hy * self.grid.tile + self.grid.tile//2
                    self.particles.emit((cx, cy), count=30)
                    self.food.randomize(self.snake.body, self.walls.positions)
                    if self.score % 5 == 0:
                        pu = PowerUp()
                        pu.place(self.snake.body, self.walls.positions, self.food.pos)
                        self.powerup = pu
                else:
                    self.snake.trim_tail()

                # Comer power-up
                if self.powerup:
                    px_cell = int(self.powerup.pos.x)
                    py_cell = int(self.powerup.pos.y)
                    if (hx, hy) == (px_cell, py_cell):
                        self.audio.play('eat')
                        self.speed_boost = 2
                        self.boost_time  = 50
                        cx = px_cell * self.grid.tile + self.grid.tile//2
                        cy = py_cell * self.grid.tile + self.grid.tile//2
                        self.particles.emit((cx, cy), count=40)
                        self.powerup = None
                        self.walls.positions.discard((px_cell, py_cell))
                        self.terrain.ice.discard((px_cell, py_cell))
                        self.terrain.oil.discard((px_cell, py_cell))

                # Actualizar muros/terreno
                self.walls.update(self.snake, self.food, self.powerup)
                self.terrain.update(self.snake, self.food, self.walls.positions, self.powerup)

                # Modificador terreno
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

            # Efectos visuales
            self.particles.update()
            self.fade.update()

            # Dibujar
            self._draw()
            self.particles.draw(self.screen)
            self.fade.draw(self.screen)

            # FPS
            speed = (BASE_SPEED + self.score // 5) * self.speed_boost * self.terrain_mod
            self.clock.tick(max(1, int(speed)))

    def _handle_events(self):
        for e in pygame.event.get():
            if e.type == pygame.QUIT:
                pygame.quit(); sys.exit()
            if e.type == pygame.KEYDOWN:
                # pausa / fade
                if e.key == pygame.K_p:
                    self.paused = not self.paused
                    if self.paused: self.fade.fade_in()
                    else:          self.fade.fade_out()
                # volumen
                elif e.key in (pygame.K_PLUS, pygame.K_EQUALS):
                    self.audio.adjust_volume(+0.1)
                elif e.key == pygame.K_MINUS:
                    self.audio.adjust_volume(-0.1)
                elif e.key == pygame.K_m:
                    self.audio.toggle_mute()
                # movimiento jugador
                if self.profile == "player" and not self.paused:
                    dirs = {
                        pygame.K_UP:    Vector2(0,-1),
                        pygame.K_DOWN:  Vector2(0,1),
                        pygame.K_LEFT:  Vector2(-1,0),
                        pygame.K_RIGHT: Vector2(1,0),
                    }
                    if e.key in dirs:
                        self.snake.set_direction(dirs[e.key])

    def _draw(self):
        self.screen.fill(BLACK)
        self.grid.draw(self.screen)
        self.walls.draw(self.screen)
        self.terrain.draw(self.screen)
        self.snake.draw(self.screen)
        self.food.draw(self.screen)
        if self.powerup:
            self.powerup.draw(self.screen)
        self.screen.blit(self.font.render(f"Puntos: {self.score}", True, WHITE), (10,10))
        self.screen.blit(self.font.render(f"Récord: {self.high}", True, WHITE), (10,40))
        if self.paused:
            txt = self.font_l.render("PAUSA", True, BLUE)
            self.screen.blit(txt, ((SCREEN_WIDTH-txt.get_width())//2,
                                   (SCREEN_HEIGHT-txt.get_height())//2))
        pygame.display.flip()

    def _game_over_screen(self):
        options = ["Ver replay", "Jugar de nuevo", "Menú principal", "Ver estadísticas"]
        sel = 0
        clock = pygame.time.Clock()
        while True:
            self.screen.fill(BLACK)
            go_txt = self.font_l.render("¡Perdiste!", True, RED)
            self.screen.blit(go_txt, ((SCREEN_WIDTH-go_txt.get_width())//2, SCREEN_HEIGHT//3))
            for i, opt in enumerate(options):
                color = BLUE if i==sel else WHITE
                surf  = self.font.render(opt, True, color)
                self.screen.blit(surf, ((SCREEN_WIDTH-surf.get_width())//2, SCREEN_HEIGHT//2 + i*40))
            pygame.display.flip()
            for e in pygame.event.get():
                if e.type == pygame.QUIT:
                    pygame.quit(); sys.exit()
                if e.type == pygame.KEYDOWN:
                    if e.key == pygame.K_UP:
                        sel = (sel-1) % len(options)
                    elif e.key == pygame.K_DOWN:
                        sel = (sel+1) % len(options)
                    elif e.key == pygame.K_RETURN:
                        return options[sel].lower().replace(" ", "_")

            clock.tick(15)

    def _replay(self):
        # Dibuja paso a paso el recorrido guardado en self.path
        clock = pygame.time.Clock()
        for x,y in self.path:
            self.screen.fill(BLACK)
            self.grid.draw(self.screen)
            # dibuja ruta
            for px,py in self.path[:self.path.index((x,y))+1]:
                pygame.draw.rect(self.screen, WHITE, (px*self.grid.tile, py*self.grid.tile, self.grid.tile, self.grid.tile), 1)
            pygame.display.flip()
            clock.tick(20)

    def _show_stats(self):
        # Obtiene estadísticas de metrics y las imprime
        stats = metrics.get_stats(self.profile)
        lines = [
            f"Perfil: {self.profile}",
            f"Partidas jugadas: {stats['played']}",
            f"Pasos promedio: {stats['avg_steps']:.1f}",
            f"Distancia promedio: {stats['avg_distance']:.1f}",
            f"Puntaje promedio: {stats['avg_score']:.1f}",
        ]
        clock = pygame.time.Clock()
        idx = 0
        while True:
            self.screen.fill(BLACK)
            for i,ln in enumerate(lines):
                surf = self.font.render(ln, True, WHITE)
                self.screen.blit(surf, (50, 100 + i*30))
            surf2 = self.font.render("Presiona ENTER para volver", True, BLUE)
            self.screen.blit(surf2, ((SCREEN_WIDTH-surf2.get_width())//2, SCREEN_HEIGHT-60))
            pygame.display.flip()
            for e in pygame.event.get():
                if e.type==pygame.QUIT:
                    pygame.quit(); sys.exit()
                if e.type==pygame.KEYDOWN and e.key==pygame.K_RETURN:
                    return
            clock.tick(15)
# game.py
import sys, pygame
from pygame.math import Vector2
from config import SCREEN_WIDTH, SCREEN_HEIGHT, BASE_SPEED, GRID_WIDTH, GRID_HEIGHT
from config import BLACK, WHITE, BLUE, RED
from core import Grid, WallsManager, TerrainManager, PowerUp, Food, Snake
from ai import AdvancedAI
from utils import load_highscore, save_highscore
from effects import ParticleManager, FadeOverlay
from audio import AudioManager
import metrics

class Game:
    def __init__(self, mode: str):
        pygame.init()
        self.mode    = mode
        self.profile = mode.split('_',1)[1] if '_' in mode else "player"

        # Mundo
        self.grid    = Grid()
        self.walls   = WallsManager()
        self.terrain = TerrainManager()

        # Serpiente
        mid  = Vector2(GRID_WIDTH // 2, GRID_HEIGHT // 2)
        body = [mid - Vector2(i, 0) for i in range(3)]
        self.snake  = Snake(body)

        # Comida y power-ups
        self.food    = Food(); self.food.randomize(self.snake.body, self.walls.positions)
        self.powerup = None

        # Replay y métricas
        self.path    = []            # registra (x,y) cada tick
        self.steps   = 0             # contaje de movimientos

        # Efectos y audio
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

        # Pygame ventana
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("Snake IA Avanzada")
        self.clock  = pygame.time.Clock()
        self.font   = pygame.font.SysFont("consolas",24)
        self.font_l = pygame.font.SysFont("consolas",48)

    def run(self):
        while True:
            self._handle_events()

            if not self.paused:
                # IA decide
                if self.profile != "player":
                    d = self.ai.choose(self.snake, self.food, self.powerup, self.walls.positions)
                    self.snake.set_direction(d)

                # Mover serpiente
                alive = self.snake.move(self.walls.positions)
                self.audio.on_move()
                self.steps += 1
                self.path.append((int(self.snake.head.x), int(self.snake.head.y)))

                if not alive:
                    self.audio.play('death')
                    # grabar métricas
                    metrics.record_session(self.profile, self.steps, self.steps, self.score)
                    choice = self._game_over_screen()
                    if choice == "replay":
                        self._replay()
                        continue
                    if choice == "retry":
                        self.__init__(self.mode)
                        continue
                    return

                # Comer comida
                hx, hy = int(self.snake.head.x), int(self.snake.head.y)
                if (hx, hy) == (int(self.food.pos.x), int(self.food.pos.y)):
                    self.score += 1
                    self.audio.play('eat')
                    self.audio.update_music(self.score)
                    cx = hx * self.grid.tile + self.grid.tile//2
                    cy = hy * self.grid.tile + self.grid.tile//2
                    self.particles.emit((cx, cy), count=30)
                    self.food.randomize(self.snake.body, self.walls.positions)
                    if self.score % 5 == 0:
                        pu = PowerUp()
                        pu.place(self.snake.body, self.walls.positions, self.food.pos)
                        self.powerup = pu
                else:
                    self.snake.trim_tail()

                # Comer power-up
                if self.powerup:
                    px_cell = int(self.powerup.pos.x)
                    py_cell = int(self.powerup.pos.y)
                    if (hx, hy) == (px_cell, py_cell):
                        self.audio.play('eat')
                        self.speed_boost = 2
                        self.boost_time  = 50
                        cx = px_cell * self.grid.tile + self.grid.tile//2
                        cy = py_cell * self.grid.tile + self.grid.tile//2
                        self.particles.emit((cx, cy), count=40)
                        self.powerup = None
                        self.walls.positions.discard((px_cell, py_cell))
                        self.terrain.ice.discard((px_cell, py_cell))
                        self.terrain.oil.discard((px_cell, py_cell))

                # Actualizar muros/terreno
                self.walls.update(self.snake, self.food, self.powerup)
                self.terrain.update(self.snake, self.food, self.walls.positions, self.powerup)

                # Modificador terreno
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

            # Efectos visuales
            self.particles.update()
            self.fade.update()

            # Dibujar
            self._draw()
            self.particles.draw(self.screen)
            self.fade.draw(self.screen)

            # FPS
            speed = (BASE_SPEED + self.score // 5) * self.speed_boost * self.terrain_mod
            self.clock.tick(max(1, int(speed)))

    def _handle_events(self):
        for e in pygame.event.get():
            if e.type == pygame.QUIT:
                pygame.quit(); sys.exit()
            if e.type == pygame.KEYDOWN:
                # pausa / fade
                if e.key == pygame.K_p:
                    self.paused = not self.paused
                    if self.paused: self.fade.fade_in()
                    else:          self.fade.fade_out()
                # volumen
                elif e.key in (pygame.K_PLUS, pygame.K_EQUALS):
                    self.audio.adjust_volume(+0.1)
                elif e.key == pygame.K_MINUS:
                    self.audio.adjust_volume(-0.1)
                elif e.key == pygame.K_m:
                    self.audio.toggle_mute()
                # movimiento jugador
                if self.profile == "player" and not self.paused:
                    dirs = {
                        pygame.K_UP:    Vector2(0,-1),
                        pygame.K_DOWN:  Vector2(0,1),
                        pygame.K_LEFT:  Vector2(-1,0),
                        pygame.K_RIGHT: Vector2(1,0),
                    }
                    if e.key in dirs:
                        self.snake.set_direction(dirs[e.key])

    def _draw(self):
        self.screen.fill(BLACK)
        self.grid.draw(self.screen)
        self.walls.draw(self.screen)
        self.terrain.draw(self.screen)
        self.snake.draw(self.screen)
        self.food.draw(self.screen)
        if self.powerup:
            self.powerup.draw(self.screen)
        self.screen.blit(self.font.render(f"Puntos: {self.score}", True, WHITE), (10,10))
        self.screen.blit(self.font.render(f"Récord: {self.high}", True, WHITE), (10,40))
        if self.paused:
            txt = self.font_l.render("PAUSA", True, BLUE)
            self.screen.blit(txt, ((SCREEN_WIDTH-txt.get_width())//2,
                                   (SCREEN_HEIGHT-txt.get_height())//2))
        pygame.display.flip()

    def _game_over_screen(self):
        options = ["Ver replay", "Jugar de nuevo", "Menú principal", "Ver estadísticas"]
        sel = 0
        clock = pygame.time.Clock()
        while True:
            self.screen.fill(BLACK)
            go_txt = self.font_l.render("¡Perdiste!", True, RED)
            self.screen.blit(go_txt, ((SCREEN_WIDTH-go_txt.get_width())//2, SCREEN_HEIGHT//3))
            for i, opt in enumerate(options):
                color = BLUE if i==sel else WHITE
                surf  = self.font.render(opt, True, color)
                self.screen.blit(surf, ((SCREEN_WIDTH-surf.get_width())//2, SCREEN_HEIGHT//2 + i*40))
            pygame.display.flip()
            for e in pygame.event.get():
                if e.type == pygame.QUIT:
                    pygame.quit(); sys.exit()
                if e.type == pygame.KEYDOWN:
                    if e.key == pygame.K_UP:
                        sel = (sel-1) % len(options)
                    elif e.key == pygame.K_DOWN:
                        sel = (sel+1) % len(options)
                    elif e.key == pygame.K_RETURN:
                        return options[sel].lower().replace(" ", "_")

            clock.tick(15)

    def _replay(self):
        # Dibuja paso a paso el recorrido guardado en self.path
        clock = pygame.time.Clock()
        for x,y in self.path:
            self.screen.fill(BLACK)
            self.grid.draw(self.screen)
            # dibuja ruta
            for px,py in self.path[:self.path.index((x,y))+1]:
                pygame.draw.rect(self.screen, WHITE, (px*self.grid.tile, py*self.grid.tile, self.grid.tile, self.grid.tile), 1)
            pygame.display.flip()
            clock.tick(20)

    def _show_stats(self):
        # Obtiene estadísticas de metrics y las imprime
        stats = metrics.get_stats(self.profile)
        lines = [
            f"Perfil: {self.profile}",
            f"Partidas jugadas: {stats['played']}",
            f"Pasos promedio: {stats['avg_steps']:.1f}",
            f"Distancia promedio: {stats['avg_distance']:.1f}",
            f"Puntaje promedio: {stats['avg_score']:.1f}",
        ]
        clock = pygame.time.Clock()
        idx = 0
        while True:
            self.screen.fill(BLACK)
            for i,ln in enumerate(lines):
                surf = self.font.render(ln, True, WHITE)
                self.screen.blit(surf, (50, 100 + i*30))
            surf2 = self.font.render("Presiona ENTER para volver", True, BLUE)
            self.screen.blit(surf2, ((SCREEN_WIDTH-surf2.get_width())//2, SCREEN_HEIGHT-60))
            pygame.display.flip()
            for e in pygame.event.get():
                if e.type==pygame.QUIT:
                    pygame.quit(); sys.exit()
                if e.type==pygame.KEYDOWN and e.key==pygame.K_RETURN:
                    return
            clock.tick(15)
