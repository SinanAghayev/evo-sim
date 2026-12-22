import pygame
import data_types.constants as constants


class PygameRenderer:
    """Draws grid cells onto a pygame surface."""

    def __init__(self, screen):
        self.screen = screen

    def draw_cell(self, x, y, color):
        # Surface.fill on a small rect is much faster than locking a PixelArray
        # for every single cell.
        self.screen.fill(
            color,
            (
                constants.HORIZONTAL_START + x * constants.CREATURE_SIZE,
                constants.VERTICAL_START + y * constants.CREATURE_SIZE,
                constants.CREATURE_SIZE,
                constants.CREATURE_SIZE,
            ),
        )


def init_screen():
    pygame.init()
    return pygame.display.set_mode(constants.SCREEN_SIZE)
