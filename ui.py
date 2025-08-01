# ui.py
import sys
import pygame
from config import SCREEN_WIDTH, SCREEN_HEIGHT, WHITE, BLUE, GREEN, RED
import metrics
from logic import Game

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
        screen.fill((0, 0, 0))
        # Título
        title_surf = font_title.render("Snake IA", True, GREEN)
        screen.blit(
            title_surf,
            ((SCREEN_WIDTH - title_surf.get_width()) // 2, 80)
        )
        # Opciones, empezando más arriba para que quepan 4
        base_y = 200
        spacing = 50
        for i, opt in enumerate(options):
            color = BLUE if i == selected else WHITE
            opt_surf = font_opt.render(opt, True, color)
            screen.blit(
                opt_surf,
                ((SCREEN_WIDTH - opt_surf.get_width()) // 2, base_y + i * spacing)
            )
        pygame.display.flip()

    def show_stats_menu():
        stats = metrics.get_stats()
        lines = [
            f"Partidas jugadas:   {stats['played']}",
            f"Pasos promedio:     {stats['avg_steps']:.1f}",
            f"Distancia prom.:    {stats['avg_distance']:.1f}",
            f"Puntaje promedio:   {stats['avg_score']:.1f}",
        ]
        while True:
            screen.fill((0, 0, 0))
            header = font_title.render("Estadísticas", True, GREEN)
            screen.blit(
                header,
                ((SCREEN_WIDTH - header.get_width()) // 2, 80)
            )
            # Imprimir líneas de stats
            for idx, line in enumerate(lines):
                surf = font_opt.render(line, True, WHITE)
                screen.blit(surf, (100, 200 + idx * 40))
            # Prompt abajo de las estadísticas
            prompt_y = 200 + len(lines) * 40 + 20
            prompt = font_opt.render("ENTER para volver", True, BLUE)
            screen.blit(
                prompt,
                ((SCREEN_WIDTH - prompt.get_width()) // 2, prompt_y)
            )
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
                        Game("player").run()
                    elif selected == 1:
                        Game("ai_aggressive").run()
                    elif selected == 2:
                        show_stats_menu()
                    else:
                        pygame.quit(); sys.exit()
        clock.tick(15)

def game_over_screen(game: Game) -> str:
    """
    Muestra el menú de Game Over y devuelve:
    'ver_replay', 'jugar_de_nuevo', 'menu_principal', 'ver_estadisticas'
    """
    screen = game.screen
    font_l = game.font_l
    font_s = game.font
    options = ["Ver replay", "Jugar de nuevo", "Menu principal", "Ver estadisticas"]
    selected = 0
    clock = pygame.time.Clock()

    while True:
        screen.fill((0, 0, 0))
        go_txt = font_l.render("¡Perdiste!", True, RED)
        screen.blit(
            go_txt,
            ((SCREEN_WIDTH - go_txt.get_width()) // 2, SCREEN_HEIGHT // 3)
        )
        # Opciones (3 de espacio para que quepan)
        base_y = SCREEN_HEIGHT // 2
        spacing = 50
        for i, opt in enumerate(options):
            color = BLUE if i == selected else WHITE
            surf = font_s.render(opt, True, color)
            screen.blit(
                surf,
                ((SCREEN_WIDTH - surf.get_width()) // 2, base_y + i * spacing)
            )
        pygame.display.flip()

        for e in pygame.event.get():
            if e.type == pygame.QUIT:
                pygame.quit(); sys.exit()
            elif e.type == pygame.KEYDOWN:
                if e.key == pygame.K_UP:
                    selected = (selected - 1) % len(options)
                elif e.key == pygame.K_DOWN:
                    selected = (selected + 1) % len(options)
                elif e.key == pygame.K_RETURN:
                    return options[selected].lower().replace(" ", "_")
        clock.tick(15)

def show_stats(game: Game):
    """
    Muestra estadísticas detalladas para el perfil de la partida.
    """
    screen = game.screen
    font_l = game.font_l
    font_s = game.font
    stats = metrics.get_stats(game.profile)
    lines = [
        f"Perfil:            {game.profile}",
        f"Partidas jugadas:  {stats['played']}",
        f"Pasos promedio:    {stats['avg_steps']:.1f}",
        f"Distancia prom.:   {stats['avg_distance']:.1f}",
        f"Puntaje prom.:     {stats['avg_score']:.1f}",
    ]
    clock = pygame.time.Clock()

    while True:
        screen.fill((0, 0, 0))
        header = font_l.render("Estadísticas", True, GREEN)
        screen.blit(
            header,
            ((SCREEN_WIDTH - header.get_width()) // 2, 80)
        )
        for i, line in enumerate(lines):
            surf = font_s.render(line, True, WHITE)
            screen.blit(surf, (100, 200 + i * 30))
        prompt_y = 200 + len(lines) * 30 + 20
        prompt = font_s.render("ENTER para volver", True, BLUE)
        screen.blit(
            prompt,
            ((SCREEN_WIDTH - prompt.get_width()) // 2, prompt_y)
        )
        pygame.display.flip()

        for e in pygame.event.get():
            if e.type == pygame.QUIT:
                pygame.quit(); sys.exit()
            if e.type == pygame.KEYDOWN and e.key == pygame.K_RETURN:
                return
        clock.tick(15)
