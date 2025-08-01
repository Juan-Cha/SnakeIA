# train.py
from stable_baselines3 import DQN, PPO
from env import SnakeEnv

def train(profile: str, algo: str, timesteps: int = 100_000):
    env = SnakeEnv(profile=profile)
    if algo == 'dqn':
        model = DQN('MlpPolicy', env, verbose=1)
    else:
        model = PPO('MlpPolicy', env, verbose=1)

    model.learn(total_timesteps=timesteps)
    model.save(f'snake_{profile}_{algo}')
