import argparse
import sys
import time

import data_types.constants as constants
import data_types.config as config
from data_types.challenges import CHALLENGES
from data_types.simulator import Simulator


def parse_args():
    parser = argparse.ArgumentParser(description="Evolution simulation")
    parser.add_argument(
        "--headless",
        action="store_true",
        help="run without a window and print survival per generation",
    )
    parser.add_argument(
        "--generations", type=int, default=50, help="generations to run (headless)"
    )
    parser.add_argument("--seed", type=int, default=None, help="random seed")
    parser.add_argument(
        "--challenge",
        default="center_strip",
        choices=sorted(CHALLENGES),
        help="survival rule / world setup (see data_types/challenges.py)",
    )
    parser.add_argument(
        "--brain-size", type=int, default=None, help="connections per brain"
    )
    parser.add_argument(
        "--verbose", action="store_true", help="print every mutation"
    )
    return parser.parse_args()


def run_headless(args):
    simulator = Simulator(seed=args.seed, challenge=args.challenge)
    print(f"Challenge: {simulator.challenge.title} - {simulator.challenge.description}")
    simulator.create()
    start = time.time()
    for _ in range(args.generations):
        gen = simulator.gen
        simulator.run_generation()
        rate = simulator.history[-1]
        print(
            f"gen {gen:4d}  survivors {simulator.previous_survivor_count:4d}"
            f"  ({rate:5.1%})  {time.time() - start:6.1f}s",
            flush=True,
        )


def run_window(args):
    import pygame
    from utils.ui_utils import PygameRenderer, init_screen

    screen = init_screen()
    pygame.display.set_caption("Evolution simulation")
    font = pygame.font.Font(pygame.font.get_default_font(), 24)
    small_font = pygame.font.Font(pygame.font.get_default_font(), 16)

    screen.fill(constants.COLOR_BLACK)
    # White frame around the world
    screen.fill(
        constants.COLOR_WHITE,
        (2, 2, constants.SCREEN_WIDTH - 4, constants.SCREEN_HEIGHT - 4),
    )
    world_rect = (
        constants.HORIZONTAL_START - 2,
        constants.VERTICAL_START - 2,
        constants.HORIZONTAL_END - constants.HORIZONTAL_START + 4,
        constants.VERTICAL_END - constants.VERTICAL_START + 4,
    )
    pygame.draw.rect(screen, constants.COLOR_BLACK, world_rect, 2)

    simulator = Simulator(
        renderer=PygameRenderer(screen), seed=args.seed, challenge=args.challenge
    )
    pygame.display.set_caption(f"Evolution simulation - {simulator.challenge.title}")
    simulator.redraw_all()
    simulator.create()

    help_lines = [
        "Keys:",
        "V  brain graph at gen end",
        "M  toggle mutation",
        "S  toggle drawing (faster)",
        "L  slow mode",
        "Mouse  draw walls",
    ]

    pygame.display.flip()
    panel_x = constants.HORIZONTAL_END + 20

    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                sys.exit()
            elif event.type == pygame.MOUSEMOTION and event.buttons[0]:
                x_pos = (event.pos[0] - constants.HORIZONTAL_START) // constants.CREATURE_SIZE
                y_pos = (event.pos[1] - constants.VERTICAL_START) // constants.CREATURE_SIZE
                simulator.add_wall(x_pos, y_pos)

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_v:
                    config.SHOW_CONNECTION_GRAPHS = not config.SHOW_CONNECTION_GRAPHS
                    print(f"{config.SHOW_CONNECTION_GRAPHS=}")
                if event.key == pygame.K_m:
                    config.ENABLE_MUTATION = not config.ENABLE_MUTATION
                    print(f"{config.ENABLE_MUTATION=}")
                if event.key == pygame.K_s:
                    config.SHOW_VISUALS = not config.SHOW_VISUALS
                    print(f"{config.SHOW_VISUALS=}")
                if event.key == pygame.K_l:
                    config.SLOW_MODE = not config.SLOW_MODE
                    print(f"{config.SLOW_MODE=}")

        last_rate = simulator.history[-1] if simulator.history else 0.0
        text_lines = [
            f"Gen: {simulator.gen}",
            f"Population: {len(simulator.creatures)}",
            f"Survivors: {simulator.previous_survivor_count} ({last_rate:.0%})",
            f"Step: {simulator.t}/{constants.MAX_MOVES}",
        ]
        line_height = 36
        pygame.draw.rect(
            screen,
            constants.COLOR_WHITE,
            (panel_x, 40, constants.SCREEN_WIDTH - panel_x - 10, len(text_lines) * line_height),
        )
        y = 40
        for line in text_lines:
            screen.blit(font.render(line, True, constants.COLOR_BLACK), (panel_x, y))
            y += line_height
        y += 20
        for line in help_lines:
            screen.blit(small_font.render(line, True, constants.COLOR_GRAY), (panel_x, y))
            y += 22

        if simulator.t >= constants.MAX_MOVES:
            if config.SHOW_CONNECTION_GRAPHS:
                simulator.show_connection_graph()
            simulator.prepare_new_generation()

        simulator.step()

        if config.SLOW_MODE:
            pygame.time.wait(100)

        if config.SHOW_VISUALS:
            pygame.display.flip()


if __name__ == "__main__":
    arguments = parse_args()
    config.VERBOSE = arguments.verbose
    if arguments.brain_size:
        constants.BRAIN_COMPLEXITY = arguments.brain_size
    if arguments.headless:
        run_headless(arguments)
    else:
        run_window(arguments)
