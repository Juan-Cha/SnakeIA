# utils.py
import os
from config import HIGHSCORE_FILE

def load_highscore() -> int:
    if os.path.exists(HIGHSCORE_FILE):
        try:
            return int(open(HIGHSCORE_FILE).read().strip())
        except:
            return 0
    return 0

def save_highscore(score: int):
    with open(HIGHSCORE_FILE, 'w') as f:
        f.write(str(score))
