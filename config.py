# config.py

# ————— Tamaño de cada casilla —————
TILE_SIZE   = 20

# ————— Resolución de la ventana —————
SCREEN_WIDTH  = 800
SCREEN_HEIGHT = 600

# ————— Grilla interna —————
GRID_WIDTH  = SCREEN_WIDTH  // TILE_SIZE   # 800/20 = 40 celdas de ancho
GRID_HEIGHT = SCREEN_HEIGHT // TILE_SIZE   # 600/20 = 30 celdas de alto

# ————— Velocidad base —————
BASE_SPEED = 10

# ————— Archivo de récord —————
HIGHSCORE_FILE = "highscore.txt"

# ————— Colores —————
BLACK      = (30, 30, 30)
GREEN      = (0, 200, 0)
GREEN_HEAD = (0, 255, 0)
RED        = (255, 0, 0)
GRID_COLOR = (50, 50, 50)
WHITE      = (255, 255, 255)
BLUE       = (0, 150, 255)
GRAY       = (100, 100, 100)
YELLOW     = (255, 255, 0)
ICE_COLOR  = (0, 255, 255)
OIL_COLOR  = (255, 165, 0)
