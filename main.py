# main.py
import pygame
import sys
from game import Game
from config import SCREEN_WIDTH, SCREEN_HEIGHT, BLUE, GREEN, WHITE
import metrics
import ui

def main_menu():
    pygame.init()
    screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
    pygame.display.set_caption("Snake IA - Menú")
    font_title = pygame.font.SysFont("consolas", 64)
    font_opt   = pygame.font.SysFont("consolas", 36)
    options = ["Jugar con Teclado", "Ver IA jugar", "Ver estadísticas", "Salir"]
    selected = 0
    clock = pygame.time.Clock()

    def draw_menu():
        screen.fill((0,0,0))
        title_surf = font_title.render("Snake IA", True, GREEN)
        screen.blit(title_surf, ((SCREEN_WIDTH-title_surf.get_width())//2, 80))
        for i, opt in enumerate(options):
            color = BLUE if i == selected else WHITE
            opt_surf = font_opt.render(opt, True, color)
            screen.blit(opt_surf, ((SCREEN_WIDTH-opt_surf.get_width())//2, 250 + i*50))
        pygame.display.flip()

    def show_stats_menu():
        stats = metrics.get_stats()
        lines = [
            f"Partidas jugadas: {stats['played']}",
            f"Pasos promedio:    {stats['avg_steps']:.1f}",
            f"Distancia prom.:   {stats['avg_distance']:.1f}",
            f"Puntaje promedio:  {stats['avg_score']:.1f}",
        ]
        while True:
            screen.fill((0,0,0))
            header = font_title.render("Estadísticas", True, GREEN)
            screen.blit(header, ((SCREEN_WIDTH-header.get_width())//2, 80))
            for idx, ln in enumerate(lines):
                surf = font_opt.render(ln, True, WHITE)
                screen.blit(surf, (100, 200 + idx*40))
            prompt = font_opt.render("ENTER para volver", True, BLUE)
            screen.blit(prompt, ((SCREEN_WIDTH-prompt.get_width())//2, SCREEN_HEIGHT-80))
            pygame.display.flip()
            for e in pygame.event.get():
                if e.type == pygame.QUIT:
                    pygame.quit(); sys.exit()
                if e.type == pygame.KEYDOWN and e.key == pygame.K_RETURN:
                    return
            clock.tick(15)

    while True:
        draw_menu()
        for e in pygame.event.get():
            if e.type == pygame.QUIT:
                pygame.quit(); sys.exit()
            elif e.type == pygame.KEYDOWN:
                if e.key == pygame.K_UP:
                    selected = (selected - 1) % len(options)
                elif e.key == pygame.K_DOWN:
                    selected = (selected + 1) % len(options)
                elif e.key == pygame.K_RETURN:
                    if selected == 0:
                        Game(mode="player").run()
                    elif selected == 1:
                        Game(mode="ai_aggressive").run()
                    elif selected == 2:
                        show_stats_menu()
                    else:
                        pygame.quit(); sys.exit()
        clock.tick(15)

if __name__ == "__main__":
    ui.main_menu()
