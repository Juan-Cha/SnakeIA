# ai.py
import heapq
from pygame.math import Vector2
from core import Snake
from config import GRID_WIDTH, GRID_HEIGHT

class AdvancedAI:
    def __init__(self, profile='aggressive', lookahead=10, tail_thresh=5):
        self.profile     = profile
        self.lookahead   = lookahead
        self.tail_thresh = tail_thresh

    def choose(self, snake: Snake, food, powerup, walls: set) -> Vector2:
        head = (int(snake.head.x), int(snake.head.y))
        target = (int(powerup.pos.x), int(powerup.pos.y)) if powerup else (int(food.pos.x), int(food.pos.y))

        # 1) Perfil "fearful"
        if self.profile == 'fearful':
            dist = min(abs(head[0]-p.x) + abs(head[1]-p.y) for p in snake.body)
            if dist < self.tail_thresh:
                return self._flee(snake, walls)

        # 2) Perfil "simulated"
        if self.profile == 'simulated':
            return self._simulate(snake, walls)

        # 3) Perfil "aggressive" o fallback: A* sin wrap-around
        occ = {(int(p.x), int(p.y)) for p in snake.body} | walls
        path = self._a_star(head, target, occ)
        if path and len(path) > 1:
            dx = path[1][0] - head[0]
            dy = path[1][1] - head[1]
            return Vector2(dx, dy)

        # 4) fallback a un movimiento seguro
        for dx, dy in [(1,0),(-1,0),(0,1),(0,-1)]:
            nx, ny = head[0]+dx, head[1]+dy
            if 0 <= nx < GRID_WIDTH and 0 <= ny < GRID_HEIGHT and (nx, ny) not in occ:
                return Vector2(dx, dy)

        return snake.direction

    def _flee(self, snake, walls):
        head = (int(snake.head.x), int(snake.head.y))
        moves = [(1,0),(-1,0),(0,1),(0,-1)]
        best = max(moves, key=lambda d: self._min_tail_dist((head[0]+d[0], head[1]+d[1]), snake))
        return Vector2(best)

    def _simulate(self, snake, walls):
        head = (int(snake.head.x), int(snake.head.y))
        moves, best_score, best = [(1,0),(-1,0),(0,1),(0,-1)], -1, None
        for d in moves:
            score = self._sim_score(snake, walls, Vector2(d))
            if score > best_score:
                best_score, best = score, d
        return Vector2(best)

    def _sim_score(self, snake, walls, direction):
        # Clona la serpiente
        sim = Snake([(p.x,p.y) for p in snake.body])
        sim.direction = snake.direction
        sim.next_direction = direction
        score = 0
        for _ in range(self.lookahead):
            if not sim.move(walls):
                break
            score += 1
        return score

    def _min_tail_dist(self, pos, snake):
        return min(abs(pos[0]-p.x) + abs(pos[1]-p.y) for p in snake.body)

    def _a_star(self, start, goal, obs):
        g = {start: 0}
        f = {start: abs(start[0]-goal[0]) + abs(start[1]-goal[1])}
        open_set = [(f[start], start)]
        came = {}

        while open_set:
            _, cur = heapq.heappop(open_set)
            if cur == goal:
                return self._reconstruct(came, cur)
            for dx, dy in [(1,0),(-1,0),(0,1),(0,-1)]:
                nb = (cur[0]+dx, cur[1]+dy)
                # **Sin módulo**: descartamos vecinos fuera de la grilla
                if not (0 <= nb[0] < GRID_WIDTH and 0 <= nb[1] < GRID_HEIGHT):
                    continue
                if nb in obs and nb != goal:
                    continue
                tg = g[cur] + 1
                if tg < g.get(nb, float('inf')):
                    came[nb] = cur
                    g[nb] = tg
                    h = abs(nb[0]-goal[0]) + abs(nb[1]-goal[1])
                    f_nb = tg + h
                    heapq.heappush(open_set, (f_nb, nb))
        return None

    def _reconstruct(self, came, cur):
        path = [cur]
        while cur in came:
            cur = came[cur]
            path.append(cur)
        return path[::-1]
