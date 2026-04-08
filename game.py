# ─────────────────────────────────────────────────────────────
#  ŽAIDIMO KLASĖ  –  pagrindinis ciklas, logika, piešimas
# ─────────────────────────────────────────────────────────────
import sys
import math
import pygame

from constants import (
    CELL_SIZE, COLS, ROWS, WIDTH, HEIGHT, FPS,
    BLACK, BLUE, DBLUE, WHITE, RED, PINK,
    YELLOW, GOLD, GREEN, DGRAY,
)
from map_data import ORIGINAL_MAP
from enums import GhostState, GhostName
from ghost import Ghost
from player import Pacman


class Game:
    CHASE_DUR   = 420   # ~7 sek.
    SCATTER_DUR = 300   # ~5 sek.

    def __init__(self):
        pygame.init()
        pygame.display.set_caption("Pac-Man   |   AI: A* + FSM")
        self.screen   = pygame.display.set_mode((WIDTH, HEIGHT))
        self.clock    = pygame.time.Clock()
        self.font     = pygame.font.SysFont("monospace", 16, bold=True)
        self.font_big = pygame.font.SysFont("monospace", 30, bold=True)
        self.reset_game()

    # ── Inicializacija ──────────────────────────────────────────────────────

    def reset_game(self):
        self.grid = [row[:] for row in ORIGINAL_MAP]
        self.score = 0
        self.lives = 3
        self.level = 1
        self.total_dots  = sum(c in (0, 3) for row in self.grid for c in row)
        self.dots_eaten  = 0
        self.global_state = GhostState.SCATTER
        self.state_timer  = self.SCATTER_DUR
        self.scatter_count = 0
        self.game_over = False
        self.win       = False
        self.paused    = False
        self.death_timer   = 0
        self.score_popups  = []   # (tekstas, x, y, laikmatis)
        self._init_entities()

    def _init_entities(self):
        self.pacman = Pacman()
        self.ghosts = [
            Ghost(GhostName.BLINKY, 11, 13, self.grid),
            Ghost(GhostName.PINKY,  13, 13, self.grid),
            Ghost(GhostName.INKY,   13, 11, self.grid),
            Ghost(GhostName.CLYDE,  13, 15, self.grid),
        ]
        # Blinky iš karto aktyvus ir išorėje
        g = self.ghosts[0]
        g.state       = GhostState.CHASE
        g.has_exited  = True
        g.house_timer = 0
        # Likusios dvasios išeina paeiliui
        self.ghosts[1].house_timer = 120
        self.ghosts[2].house_timer = 200
        self.ghosts[3].house_timer = 280

    def reset_after_death(self):
        self.pacman.reset()
        for g in self.ghosts:
            g.reset()
        self.global_state  = GhostState.SCATTER
        self.state_timer   = self.SCATTER_DUR
        self.scatter_count = 0
        self.death_timer   = 90   # pauzė po mirties

    # ── Globalus FSM ────────────────────────────────────────────────────────

    def update_global_state(self):
        """
        Globalus Chase ↔ Scatter ciklas keičiasi visoms dvasioms vienu metu.
        Po 4 scatter fazių – nuolatinis CHASE.
        """
        self.state_timer -= 1
        if self.state_timer > 0:
            return
        if self.global_state == GhostState.SCATTER:
            self.global_state = GhostState.CHASE
            self.state_timer  = self.CHASE_DUR
        else:
            self.scatter_count += 1
            if self.scatter_count >= 4:
                self.global_state = GhostState.CHASE
                self.state_timer  = 99999
            else:
                self.global_state = GhostState.SCATTER
                self.state_timer  = self.SCATTER_DUR

    # ── Žaidimo logika ──────────────────────────────────────────────────────

    def check_eating(self):
        r, c = self.pacman.row, self.pacman.col
        cell = self.grid[r][c]
        if cell == 0:               # paprastas taškas
            self.grid[r][c] = 2
            self.score += 10
            self.dots_eaten += 1
        elif cell == 3:             # galios taškas
            self.grid[r][c] = 2
            self.score += 50
            self.dots_eaten += 1
            for g in self.ghosts:
                g.frighten()
        if self.dots_eaten >= self.total_dots:
            self.win = True

    def check_ghost_collision(self):
        """
        Susidūrimas tikrinamas tik ant tos pačios celės
        (tiksli plytelės kolizija, ne Manhattan atstumas).
        """
        combo = 200
        for g in self.ghosts:
            if g.row == self.pacman.row and g.col == self.pacman.col:
                if g.state == GhostState.FRIGHTENED:
                    g.eat()
                    self.score += combo
                    self.score_popups.append(
                        (f"+{combo}", int(g.px), int(g.py), 60))
                    combo *= 2
                elif g.state not in (GhostState.EATEN, GhostState.HOUSE):
                    self.lives -= 1
                    if self.lives <= 0:
                        self.game_over = True
                    else:
                        self.reset_after_death()
                    return

    # ── Pagrindinis ciklas ──────────────────────────────────────────────────

    def run(self):
        while True:
            self._handle_events()
            if self.death_timer > 0:
                self.death_timer -= 1
            elif not self.paused and not self.game_over and not self.win:
                self._update()
            self._draw()
            self.clock.tick(FPS)

    def _handle_events(self):
        DIR_KEYS = {
            pygame.K_LEFT:  (0, -1),
            pygame.K_RIGHT: (0,  1),
            pygame.K_UP:    (-1, 0),
            pygame.K_DOWN:  (1,  0),
        }
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit(); sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key in DIR_KEYS:
                    self.pacman.next_dir = DIR_KEYS[event.key]
                elif event.key == pygame.K_p:
                    self.paused = not self.paused
                elif event.key == pygame.K_r:
                    self.reset_game()
                elif event.key == pygame.K_ESCAPE:
                    pygame.quit(); sys.exit()

    def _update(self):
        self.update_global_state()
        self.pacman.update(self.grid)
        self.check_eating()

        blinky = self.ghosts[0]
        for g in self.ghosts:
            g.update(
                self.pacman.row, self.pacman.col, self.pacman.dir,
                blinky.row, blinky.col,
                self.global_state
            )
        self.check_ghost_collision()

        self.score_popups = [
            (t, x, y, timer - 1)
            for t, x, y, timer in self.score_popups
            if timer > 0
        ]

    # ── Piešimas ────────────────────────────────────────────────────────────

    def _draw(self):
        self.screen.fill(BLACK)
        self._draw_grid()
        self._draw_dots()
        for g in self.ghosts:
            g.draw(self.screen)
        self.pacman.draw(self.screen)
        self._draw_hud()
        self._draw_popups()

        if self.game_over:
            self._draw_overlay("GAME OVER  [R] iš naujo", RED)
        elif self.win:
            self._draw_overlay("LAIMĖJAI!  [R] iš naujo", GOLD)
        elif self.paused:
            self._draw_overlay("PAUZĖ  [P] tęsti", WHITE)

        pygame.display.flip()

    def _draw_grid(self):
        for r in range(ROWS):
            for c in range(COLS):
                x, y = c * CELL_SIZE, r * CELL_SIZE
                cell = self.grid[r][c]
                if cell == 1:
                    pygame.draw.rect(self.screen, BLUE,
                                     (x, y, CELL_SIZE, CELL_SIZE))
                    pygame.draw.rect(self.screen, DBLUE,
                                     (x+1, y+1, CELL_SIZE-2, CELL_SIZE-2))
                elif cell == 4:
                    pygame.draw.rect(self.screen, PINK,
                                     (x, y + CELL_SIZE//2 - 1, CELL_SIZE, 3))

    def _draw_dots(self):
        t = pygame.time.get_ticks()
        for r in range(ROWS):
            for c in range(COLS):
                cell = self.grid[r][c]
                x = c * CELL_SIZE + CELL_SIZE // 2
                y = r * CELL_SIZE + CELL_SIZE // 2
                if cell == 0:
                    pygame.draw.circle(self.screen, WHITE, (x, y), 2)
                elif cell == 3:
                    pulse = int(4 + 2 * math.sin(t / 200))
                    pygame.draw.circle(self.screen, WHITE, (x, y), pulse)

    def _draw_hud(self):
        y = ROWS * CELL_SIZE + 8

        # Taškai
        self.screen.blit(
            self.font.render(f"TAŠKAI: {self.score}", True, WHITE), (8, y))

        # Gyvybės
        self.screen.blit(
            self.font.render("♥", True, RED), (WIDTH//2 - 80, y))
        for i in range(self.lives):
            pygame.draw.circle(self.screen, YELLOW,
                                (WIDTH//2 - 50 + i * 22, y + 8), 7)

        # Lygis
        self.screen.blit(
            self.font.render(f"LYG {self.level}", True, GOLD), (WIDTH-65, y))

        # AI būsena
        sc = {GhostState.CHASE: RED, GhostState.SCATTER: GREEN}
        sc = sc.get(self.global_state, WHITE)
        self.screen.blit(
            self.font.render(
                f"AI: {self.global_state.value.upper()}", True, sc),
            (8, y + 22))

        # Valdymo pagalba
        hint = self.font.render(
            "[←↑↓→] judėti   [P] pauzė   [R] iš naujo   [ESC] išeiti",
            True, DGRAY)
        self.screen.blit(hint, (WIDTH//2 - hint.get_width()//2, y + 22))

    def _draw_popups(self):
        for text, x, y, timer in self.score_popups:
            surf = self.font.render(text, True, GOLD)
            surf.set_alpha(min(255, timer * 5))
            self.screen.blit(surf, (x, y - (60 - timer)))

    def _draw_overlay(self, msg, color):
        ov = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        ov.fill((0, 0, 0, 160))
        self.screen.blit(ov, (0, 0))
        surf = self.font_big.render(msg, True, color)
        self.screen.blit(surf,
            (WIDTH//2 - surf.get_width()//2, HEIGHT//2 - 18))
