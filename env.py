# env.py
import gym
from gym import spaces
from pygame.math import Vector2
from core import Snake, WallsManager, TerrainManager, PowerUp, Food
from ai import AdvancedAI
from config import SCREEN_WIDTH, SCREEN_HEIGHT, TILE_SIZE, GRID_WIDTH, GRID_HEIGHT

class SnakeEnv(gym.Env):
    metadata = {'render.modes': ['human']}

    def __init__(self, profile='aggressive'):
        super().__init__()
        self.profile = profile
        self.action_space      = spaces.Discrete(4)
        self.observation_space = spaces.Box(low=0, high=max(GRID_WIDTH,GRID_HEIGHT),
                                            shape=(4,), dtype=int)
        self._init_game()

    def _init_game(self):
        mid = Vector2(GRID_WIDTH//2, GRID_HEIGHT//2)
        body = [mid, mid-Vector2(1,0), mid-Vector2(2,0)]
        self.snake    = Snake(body)
        self.walls    = WallsManager()
        self.terrain  = TerrainManager()
        self.food     = Food();    self.food.randomize(self.snake.body, set())
        self.powerup  = None
        self.ai       = AdvancedAI(profile=self.profile)
        self.score    = 0
        self.done     = False

    def reset(self):
        self._init_game()
        return self._get_obs()

    def step(self, action):
        if self.done:
            return self._get_obs(), 0, True, {}

        dir_map = {
            0: Vector2(0,-1),
            1: Vector2(0,1),
            2: Vector2(-1,0),
            3: Vector2(1,0),
        }
        self.snake.set_direction(dir_map[action])
        alive = self.snake.move(self.walls.positions)
        self.walls.update(self.snake, self.food, self.powerup)
        self.terrain.update(self.snake, self.food, self.walls.positions, self.powerup)

        reward = -0.01
        if not alive:
            self.done = True
            reward = -1
        elif self.snake.head == self.food.pos:
            self.score += 1
            reward = 1
            self.food.randomize(self.snake.body, self.walls.positions)

        return self._get_obs(), reward, self.done, {}

    def render(self, mode='human'):
        pass

    def close(self):
        pass

    def _get_obs(self):
        return [
            int(self.snake.head.x),
            int(self.snake.head.y),
            int(self.food.pos.x),
            int(self.food.pos.y)
        ]
