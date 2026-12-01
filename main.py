"""Jeu 2048.

Trois classes :
    Board    : les regles du jeu (grille, deplacements, victoire, defaite)
    Renderer : l'affichage Pygame (grille, tuiles, message de fin)
    Game     : la partie (clavier, etat du jeu, boucle principale)
"""
import random
import pygame

# Configuration de la fenetre et des couleurs
WIDTH = 600
HEIGHT = 600
SIZE = 4
WIN_VALUE = 2048
BACKGROUND = (255, 255, 255)
GRID_COLOR = (0, 0, 0)
TEXT_COLOR = (255, 255, 255)
COLORS = {
    2: (110, 0, 255),      # violet
    4: (240, 0, 255),      # rose vif
    8: (230, 230, 0),      # jaune
    16: (50, 255, 0),      # vert
    32: (255, 0, 0),       # rouge
    64: (170, 0, 110),     # bordeaux
    128: (255, 120, 0),    # orange
    256: (0, 255, 255),    # cyan
    512: (0, 130, 255),    # bleu
    1024: (90, 90, 90),    # gris
    2048: (255, 200, 0),   # or
}

# Touche du clavier -> direction du deplacement
KEY_DIRECTIONS = {
    pygame.K_LEFT: "left",
    pygame.K_RIGHT: "right",
    pygame.K_UP: "up",
    pygame.K_DOWN: "down",
}


class Board:
    """Plateau de jeu : une grille de nombres et les regles du 2048."""

    def __init__(self, size=SIZE):
        """Cree un plateau vide puis ajoute les deux tuiles de depart."""
        self.size = size
        self.grid = self.create_empty_grid()
        self.add_tile()
        self.add_tile()

    def create_empty_grid(self):
        """Retourne une grille remplie de zeros (0 = case vide)."""
        grid = []
        for row in range(self.size):
            new_row = []
            for col in range(self.size):
                new_row.append(0)
            grid.append(new_row)
        return grid

    def get_empty_cells(self):
        """Retourne la liste des coordonnees (ligne, colonne) des cases vides."""
        empty_cells = []
        for row in range(self.size):
            for col in range(self.size):
                if self.grid[row][col] == 0:
                    empty_cells.append((row, col))
        return empty_cells

    def add_tile(self):
        """Ajoute un 2 (90%) ou un 4 (10%) sur une case vide au hasard."""
        empty_cells = self.get_empty_cells()
        if empty_cells:
            row, col = random.choice(empty_cells)
            if random.random() < 0.1:
                self.grid[row][col] = 4
            else:
                self.grid[row][col] = 2

    def compress_row(self, row):
        """Enleve les zeros d'une ligne et regroupe les nombres a gauche."""
        new_row = []
        for value in row:
            if value != 0:
                new_row.append(value)
        zero_amount = self.size - len(new_row)
        for i in range(zero_amount):
            new_row.append(0)
        return new_row

    def merge_row(self, row):
        """Fusionne deux nombres identiques cote a cote (2 + 2 = 4)."""
        for i in range(self.size - 1):
            if row[i] != 0 and row[i] == row[i + 1]:
                row[i] = row[i] * 2
                row[i + 1] = 0
        return row

    def move_row_left(self, row):
        """Deplace une ligne vers la gauche : compresser, fusionner, recompresser."""
        row = self.compress_row(row)
        row = self.merge_row(row)
        row = self.compress_row(row)
        return row

    def move_row_right(self, row):
        """Deplace une ligne vers la droite : inverser, aller a gauche, re-inverser."""
        reversed_row = row[::-1]
        moved_row = self.move_row_left(reversed_row)
        return moved_row[::-1]

    def get_column(self, col):
        """Retourne la colonne numero col sous forme de liste (de haut en bas)."""
        column = []
        for row in range(self.size):
            column.append(self.grid[row][col])
        return column

    def set_column(self, col, values):
        """Ecrit la liste values dans la colonne numero col."""
        for row in range(self.size):
            self.grid[row][col] = values[row]
    
    def move_rows(self, to_left):
        """Deplace toutes les lignes (gauche si to_left, sinon droite).

        Retourne True si au moins une ligne a change.
        """
        moved = False
        for row in range(self.size):
            if to_left:
                new_row = self.move_row_left(self.grid[row])
            else:
                new_row = self.move_row_right(self.grid[row])
            if new_row != self.grid[row]:
                moved = True
            self.grid[row] = new_row
        return moved

    def move_columns(self, to_top):
        """Deplace toutes les colonnes (haut si to_top, sinon bas).

        Retourne True si au moins une colonne a change.
        """
        moved = False
        for col in range(self.size):
            column = self.get_column(col)
            if to_top:
                new_column = self.move_row_left(column)
            else:
                new_column = self.move_row_right(column)
            if new_column != column:
                moved = True
            self.set_column(col, new_column)
        return moved

    def move(self, direction):
        """Joue un coup ("left", "right", "up" ou "down").

        Une nouvelle tuile apparait seulement si le plateau a change.
        Retourne True si le plateau a change.
        """
        moved = False
        if direction == "left":
            moved = self.move_rows(True)
        elif direction == "right":
            moved = self.move_rows(False)
        elif direction == "up":
            moved = self.move_columns(True)
        elif direction == "down":
            moved = self.move_columns(False)
        if moved:
            self.add_tile()
        return moved

    def has_won(self):
        """Retourne True si une tuile 2048 est presente sur le plateau."""
        won = False
        for row in range(self.size):
            for col in range(self.size):
                if self.grid[row][col] == WIN_VALUE:
                    won = True
        return won

    def has_lost(self):
        """Retourne True s'il n'y a plus aucun mouvement possible."""
        lost = True
        for row in range(self.size):
            for col in range(self.size):
                if self.grid[row][col] == 0:
                    lost = False
                if col < self.size - 1 and self.grid[row][col] == self.grid[row][col + 1]:
                    lost = False
                if row < self.size - 1 and self.grid[row][col] == self.grid[row + 1][col]:
                    lost = False
        return lost


class Renderer:
    """Affichage Pygame : dessine le plateau, les tuiles et le message de fin."""

    def __init__(self, screen, board_size):
        """Memorise la fenetre, calcule la taille d'une case et cree les polices."""
        self.screen = screen
        self.cell = WIDTH // board_size
        self.font = pygame.font.Font(None, 40)
        self.big_font = pygame.font.Font(None, 90)

    def draw_tile(self, row, col, value):
        """Dessine une case : couleur de fond, cadre, puis le nombre."""
        x = col * self.cell
        y = row * self.cell
        if value != 0:
            color = COLORS.get(value, (0, 0, 0))
            pygame.draw.rect(self.screen, color, (x, y, self.cell, self.cell))
        pygame.draw.rect(self.screen, GRID_COLOR, (x, y, self.cell, self.cell), 2)
        if value != 0:
            text = self.font.render(str(value), True, TEXT_COLOR)
            text_rect = text.get_rect(center=(x + self.cell // 2, y + self.cell // 2))
            self.screen.blit(text, text_rect)

    def draw_board(self, board):
        """Dessine toutes les cases du plateau."""
        for row in range(board.size):
            for col in range(board.size):
                self.draw_tile(row, col, board.grid[row][col])

    def draw_message(self, message):
        """Affiche le message de fin au centre (rien si le message est vide)."""
        if message != "":
            pygame.draw.rect(self.screen, (0, 0, 0), (0, HEIGHT // 2 - 60, WIDTH, 120))
            end_text = self.big_font.render(message, True, (255, 255, 255))
            end_rect = end_text.get_rect(center=(WIDTH // 2, HEIGHT // 2))
            self.screen.blit(end_text, end_rect)

    def draw(self, board, message):
        """Dessine une image complete du jeu puis l'affiche a l'ecran."""
        self.screen.fill(BACKGROUND)
        self.draw_board(board)
        self.draw_message(message)
        pygame.display.flip()


class Game:
    """Une partie : gere le clavier, l'etat du jeu et la boucle principale."""

    def __init__(self):
        """Ouvre la fenetre et cree le plateau et l'affichage."""
        pygame.init()
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        pygame.display.set_caption("2048")
        self.clock = pygame.time.Clock()
        self.board = Board(SIZE)
        self.renderer = Renderer(self.screen, SIZE)
        self.message = ""
        self.running = True

    def handle_key(self, key):
        """Joue un coup si la touche est une fleche et que la partie continue."""
        if key in KEY_DIRECTIONS and self.message == "":
            self.board.move(KEY_DIRECTIONS[key])

    def handle_events(self):
        """Lit les evenements : fermeture de la fenetre et touches du clavier."""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            elif event.type == pygame.KEYDOWN:
                self.handle_key(event.key)

    def update_state(self):
        """Met a jour le message de fin (victoire ou defaite)."""
        if self.board.has_won():
            self.message = "You Win!"
        elif self.board.has_lost():
            self.message = "Game over"

    def run(self):
        """Boucle principale du jeu."""
        while self.running:
            self.handle_events()
            self.update_state()
            self.renderer.draw(self.board, self.message)
            self.clock.tick(60)
        pygame.quit()


def main():
    """Point d'entree du programme."""
    game = Game()
    game.run()


if __name__ == "__main__":
    main()
