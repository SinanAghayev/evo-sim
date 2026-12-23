import random

import data_types.constants as constants
from data_types.brain import Brain
from data_types.enums import Direction, Turn


class Creature(object):

    def __init__(
        self,
        color: tuple[int, int, int] | None = None,
        x: int = 0,
        y: int = 0,
        ID: int = 0,
        create_new_brain: bool = True,
    ):
        """initialize color and x and y coordinates"""
        # A random color for a brand new creature; children get a blend of
        # their parents' colors (see Simulator), so lineages stay visible.
        self.color = color if color is not None else random_color()
        self.ID = ID

        self.age = 0
        self.x = x
        self.y = y

        # 0=west, 1=north, 2=east, 3=south
        self.facing_direction: Direction = random.choice(list(Direction))
        self.will_move = False

        self.world = None  # set by the Simulator, used by some sensors

        self.brain: Brain = Brain(self)
        if create_new_brain:
            self.brain.generate_brain()

    def distance_to_direction(self, direction):
        if direction == Direction.WEST:
            return self.x
        if direction == Direction.NORTH:
            return self.y
        if direction == Direction.EAST:
            return constants.GRID_SIZE - 1 - self.x
        if direction == Direction.SOUTH:
            return constants.GRID_SIZE - 1 - self.y
        return 0

    def reset_for_new_generation(self):
        self.age = 0
        self.will_move = False
        self.facing_direction = random.choice(list(Direction))
        for neuron in self.brain.all_neurons.values():
            neuron.set_value(0.0)
            neuron.set_temp_value(0.0)

    def choose_move_direction(self, command):
        if isinstance(command, Direction):
            self.facing_direction = command

        elif command == Turn.LEFT:
            self.facing_direction = self.facing_direction.turn_left()
        elif command == Turn.RIGHT:
            self.facing_direction = self.facing_direction.turn_right()
        elif command == Turn.BACKWARD:
            self.facing_direction = self.facing_direction.turn_backward()
        elif command == Turn.RANDOM:
            self.facing_direction = Direction.random()

    def move(self, direction):
        self.choose_move_direction(direction)
        self.will_move = True

    # Getter and setter for x
    def get_x(self):
        return self.x

    def set_x(self, value):
        self.x = value

    # Getter and setter for y
    def get_y(self):
        return self.y

    def set_y(self, value):
        self.y = value

    # Getter for brain
    def get_brain(self):
        return self.brain

    def set_brain(self, value):
        self.brain = value

    # Getter for age
    def get_age(self):
        return self.age

    def set_age(self, value):
        self.age = value

    def get_facing_direction(self):
        return self.facing_direction

    def set_facing_direction(self, value):
        self.facing_direction = value

    def get_will_move(self):
        return self.will_move

    def set_will_move(self, value):
        self.will_move = value


def random_color() -> tuple[int, int, int]:
    return (
        random.randint(0, 220),
        random.randint(0, 220),
        random.randint(0, 220),
    )
