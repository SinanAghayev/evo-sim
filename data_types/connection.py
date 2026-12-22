import random
import data_types.constants as constants
from data_types.neuron import Neuron


class Connection(object):

    def __init__(self, source: Neuron, target: Neuron, weight: float, creature):
        self.source = source
        self.target = target
        self.weight = weight
        self.creature = creature

    def mutate_weight(self, verbose: bool = False):
        if random.random() < 0.25:
            if verbose:
                print("Mutating weight")
            self.weight = random_weight()
        else:
            if verbose:
                print("Mutating weight slightly")
            self.weight += (random.random() - 0.5) / 5
        self.weight = max(-constants.WEIGHT_RANGE, min(constants.WEIGHT_RANGE, self.weight))

    def __str__(self):
        return f"{self.source.role} -> {self.weight:.2f} -> {self.target.role}"

    # Getter and setter for source
    def get_source(self):
        return self.source

    def set_source(self, value):
        self.source = value

    # Getter and setter for target
    def get_target(self):
        return self.target

    def set_target(self, value):
        self.target = value

    # Getter and setter for weight
    def get_weight(self):
        return self.weight

    def set_weight(self, value):
        self.weight = value

    # Getter and setter for creature
    def get_creature(self):
        return self.creature

    def set_creature(self, value):
        self.creature = value


def random_weight() -> float:
    return (random.random() * 2 - 1) * constants.WEIGHT_RANGE
