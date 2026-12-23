import random

import data_types.constants as constants
import data_types.config as config

from data_types.creature import Creature
from data_types.enums import Direction
from data_types.challenges import Challenge, get_challenge


class Simulator:
    """Runs the world. Knows nothing about pygame.

    Pass a renderer (any object with draw_cell(x, y, color)) to see it on
    screen, or leave it as None to run headless (fast, for experiments and
    for rendering videos).
    """

    def __init__(
        self,
        renderer=None,
        seed: int | None = None,
        challenge: Challenge | str = "center_strip",
    ):
        if seed is not None:
            random.seed(seed)
        self.renderer = renderer
        self.challenge = (
            get_challenge(challenge) if isinstance(challenge, str) else challenge
        )
        self.grid = [
            [constants.EMPTY for _ in range(constants.GRID_SIZE)]
            for _ in range(constants.GRID_SIZE)
        ]
        for x, y in self.challenge.walls():
            self.grid[y][x] = constants.WALL
        self._mask_gen = None
        self._mask = None
        # creatures killed during the current generation (danger areas)
        self.deaths = 0
        self.creatures: list[Creature] = []
        self.survivors: list[Creature] = []
        self.empty_squares: list[tuple[int, int]] = []
        self.refresh_empty_squares()
        self.previous_survivor_count = 0
        self.t = 0
        self.gen = 1
        # survival rate (0..1) of every finished generation
        self.history: list[float] = []

    # ------------------------------------------------------------------
    # Generation lifecycle
    # ------------------------------------------------------------------
    def prepare_new_generation(self):
        self.erase()
        self.create()

        self.t = 0
        self.gen += 1
        self.deaths = 0
        self.redraw_all()

    def step(self):
        for creature in self.creatures:
            creature.get_brain().evaluate_connections()
            if creature.get_will_move():
                self.move(creature)
                creature.set_will_move(False)
            creature.age += 1

        if config.ENABLE_MUTATION:
            self.mutation()

        if self.challenge.danger is not None:
            self.apply_danger()

        self.t += 1

    def run_generation(self, on_step=None):
        """Run one full generation (MAX_MOVES steps) and breed the next one."""
        while self.t < constants.MAX_MOVES:
            self.step()
            if on_step is not None:
                on_step(self)
        self.prepare_new_generation()

    def refresh_empty_squares(self):
        self.empty_squares = [
            (x, y)
            for x in range(constants.GRID_SIZE)
            for y in range(constants.GRID_SIZE)
            if self.grid[y][x] == constants.EMPTY
        ]
        random.shuffle(self.empty_squares)

    def get_random_coord(self):
        # empty_squares is shuffled, so popping from the end is random and O(1)
        return self.empty_squares.pop()

    def create(self):
        self.creatures = []
        ID = 0

        # Survivors live on, at a new random spot.
        for survivor in self.survivors:
            survivor.x, survivor.y = self.get_random_coord()
            survivor.reset_for_new_generation()
            self.create_creature(survivor)

        # Children: half of the connections from each of two random survivors.
        if len(self.survivors) >= 2:
            while len(self.creatures) < constants.CREATURE_COUNT:
                parent_1, parent_2 = random.sample(self.survivors, 2)
                x, y = self.get_random_coord()
                creature = Creature(
                    x=x,
                    y=y,
                    ID=ID,
                    color=child_color(parent_1.color, parent_2.color),
                    create_new_brain=False,
                )
                ID += 1
                connections = (
                    parent_1.get_brain().get_random_half()
                    + parent_2.get_brain().get_random_half()
                )
                creature.get_brain().add_existing_connections(connections)
                self.create_creature(creature)

        # Fill up with brand new random creatures if needed.
        while len(self.creatures) < constants.CREATURE_COUNT:
            x, y = self.get_random_coord()
            self.create_creature(Creature(x=x, y=y, ID=ID))
            ID += 1

        if config.VERBOSE:
            print(f"c count: {len(self.creatures)}")
        self.survivors = []

    def erase(self):
        self.survivors = []
        for creature in self.creatures.copy():
            self.delete_creature(creature)
            if self.surviving_rule(creature):
                self.survivors.append(creature)

        self.refresh_empty_squares()
        self.previous_survivor_count = len(self.survivors)
        self.history.append(len(self.survivors) / constants.CREATURE_COUNT)
        if config.VERBOSE:
            print(f"survivors: {len(self.survivors)}")
        return self.survivors

    def surviving_rule(self, creature: Creature) -> bool:
        # Take creature, and return true if it survives, otherwise false.
        return self.challenge.survives(creature, self.gen)

    def apply_danger(self):
        """Creatures standing in a deadly area may die this step."""
        danger = self.challenge.danger
        chance = self.challenge.danger_kill_chance
        for creature in self.creatures.copy():
            if danger(creature.x, creature.y, self.gen, self.t) and random.random() < chance:
                self.delete_creature(creature)
                self.deaths += 1

    def safe_mask(self):
        if self._mask_gen != self.gen:
            self._mask = self.challenge.safe_mask(self.gen)
            self._mask_gen = self.gen
        return self._mask

    def background_color(self, x, y):
        if self.renderer is None:
            return constants.COLOR_BACKGROUND
        return (
            constants.COLOR_SAFE_ZONE
            if self.safe_mask()[y][x]
            else constants.COLOR_BACKGROUND
        )

    # Mutation
    def mutation(self):
        for creature in self.creatures:
            if random.random() < constants.MUTATION_CHANCE_PER_STEP:
                creature.get_brain().mutate()

    def add_wall(self, x, y):
        if not self.check_bounds(x, y) or self.grid[y][x] != constants.EMPTY:
            return
        self.grid[y][x] = constants.WALL
        if (x, y) in self.empty_squares:
            self.empty_squares.remove((x, y))
        self.draw(x, y, constants.COLOR_WALL)

    def create_barrier(self):
        for i in range(10, constants.GRID_SIZE - 10):
            self.add_wall(constants.LIMIT + 5, i)

    ############ Moving creature functions
    def move(self, creature: Creature):
        direction = creature.get_facing_direction()
        self.move_creature_in_direction(creature, direction)

    def move_creature_in_direction(self, creature: Creature, direction: Direction):
        dx, dy = direction.delta()
        new_x = creature.x + dx
        new_y = creature.y + dy

        if not self.check_bounds(new_x, new_y):
            return

        if not self.is_position_empty(new_x, new_y):
            return

        self.change_position(creature.x, creature.y, new_x, new_y, creature.color)

        creature.x = new_x
        creature.y = new_y

    ############ Move creature visually
    def change_position(self, x1, y1, x2, y2, color):
        self.grid[y1][x1] = constants.EMPTY
        self.grid[y2][x2] = constants.CREATURE

        self.draw(x1, y1, self.background_color(x1, y1))
        self.draw(x2, y2, color)

    def draw(self, x, y, color):
        if self.renderer is not None:
            self.renderer.draw_cell(x, y, color)

    def redraw_all(self):
        if self.renderer is None:
            return
        for y in range(constants.GRID_SIZE):
            for x in range(constants.GRID_SIZE):
                if self.grid[y][x] == constants.WALL:
                    self.draw(x, y, constants.COLOR_WALL)
                else:
                    self.draw(x, y, self.background_color(x, y))
        for creature in self.creatures:
            self.draw(creature.x, creature.y, creature.color)

    ############ Creature create/delete
    def create_creature(self, creature):
        creature.world = self
        self.grid[creature.y][creature.x] = constants.CREATURE
        self.creatures.append(creature)
        self.draw(creature.x, creature.y, creature.color)

    def delete_creature(self, creature):
        self.grid[creature.y][creature.x] = constants.EMPTY
        self.creatures.remove(creature)
        self.draw(creature.x, creature.y, self.background_color(creature.x, creature.y))

    ############ Grid content functions
    def check_bounds(self, x, y):
        return 0 <= x < constants.GRID_SIZE and 0 <= y < constants.GRID_SIZE

    def is_position_empty(self, x, y):
        return self.grid[y][x] == constants.EMPTY

    def is_blocked(self, x, y):
        return not self.check_bounds(x, y) or self.grid[y][x] != constants.EMPTY

    def crowd_around(self, x, y) -> float:
        """Fraction of the 8 neighbouring cells that hold a creature."""
        count = 0
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                if (dx or dy) and self.check_bounds(x + dx, y + dy):
                    count += self.grid[y + dy][x + dx] == constants.CREATURE
        return count / 8

    ############ Analysis
    def best_survivor_index(self) -> int:
        """Index of a creature that is currently inside the safe zone (or 0)."""
        for i, creature in enumerate(self.creatures):
            if self.surviving_rule(creature):
                return i
        return 0

    def show_connection_graph(self, creature_index=None):
        import networkx as nx
        import matplotlib.pyplot as plt

        if creature_index is None:
            creature_index = self.best_survivor_index()

        G = nx.MultiDiGraph()
        edges = []
        for connection in self.creatures[creature_index].brain.connections:
            edges.append(
                (
                    connection.get_source().get_role().name,
                    connection.get_target().get_role().name,
                    "{:.2f}".format(connection.weight),
                )
            )
        G.add_weighted_edges_from(edges)

        pos = nx.circular_layout(G)
        nx.draw(G, pos, with_labels=True, font_weight="bold", arrows=True)
        edge_labels = {}
        for u, v, key, data in G.edges(data=True, keys=True):
            edge_labels[(u, v, key)] = data["weight"]

        nx.draw_networkx_edge_labels(
            G, pos, edge_labels={(u, v): w for (u, v, _), w in edge_labels.items()}
        )
        plt.show()


def child_color(color_1, color_2):
    """A child takes one parent's color with a small drift.

    Blending both parents would wash every color out to the same grey within a
    few generations; inheriting one keeps family lines visible on screen.
    """
    drift = constants.COLOR_DRIFT
    base = random.choice((color_1, color_2))
    return tuple(max(0, min(230, v + random.randint(-drift, drift))) for v in base)
