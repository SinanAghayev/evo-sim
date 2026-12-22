import random, math
import data_types.constants as constants
import data_types.config as config

from data_types.neuron_role import NeuronRole
from data_types.neuron import Neuron
from data_types.connection import Connection, random_weight


SOURCE_ROLES = [n for n in NeuronRole if n.is_input or n.is_internal]
TARGET_ROLES = [n for n in NeuronRole if n.is_output or n.is_internal]


class Brain(object):
    """A small neural network made of weighted connections (the "genome").

    Each step:
      1. input neurons read their sensors,
      2. inputs and internal neurons (using last step's values, so internals act
         as memory) send weighted signals forward,
      3. internal and output neurons squash their sum with tanh,
      4. the strongest positive output neuron fires its action.
    """

    connections: list[Connection]
    all_neurons: dict[NeuronRole, Neuron]

    def __init__(self, creature):
        self.creature = creature

        self.connections = []
        self.all_neurons = {}

    def get_neuron(self, role: NeuronRole) -> Neuron:
        neuron = self.all_neurons.get(role)
        if neuron is None:
            neuron = Neuron(role, self.creature)
            self.all_neurons[role] = neuron
        return neuron

    def generate_brain(self):
        self.connections = []
        self.all_neurons = {}
        for _ in range(constants.BRAIN_COMPLEXITY):
            self.create_new_connection()

    def create_new_connection(self):
        source_neuron = self.get_neuron(random.choice(SOURCE_ROLES))
        target_neuron = self.get_neuron(random.choice(TARGET_ROLES))
        connection = Connection(
            source_neuron, target_neuron, random_weight(), self.creature
        )
        self.connections.append(connection)

    # This function is for "reproduction" purposes.
    def add_existing_connections(self, connections: list[Connection]):
        self.connections = []
        self.all_neurons = {}

        for connection in connections:
            new_connection = Connection(
                self.get_neuron(connection.get_source().get_role()),
                self.get_neuron(connection.get_target().get_role()),
                connection.weight,
                self.creature,
            )
            self.connections.append(new_connection)

        if random.random() < constants.MUTATION_CHANCE_AT_BIRTH:
            self.mutate()

    def evaluate_connections(self):
        # 1. Sensors
        for neuron in self.all_neurons.values():
            if neuron.get_role().is_input:
                neuron.sense()
            neuron.set_temp_value(0.0)

        # 2. Forward pass. Internal sources use the value from the previous
        # step, so loops between internal neurons are well defined.
        for connection in self.connections:
            source = connection.get_source()
            target = connection.get_target()
            target.set_temp_value(
                target.get_temp_value() + source.get_value() * connection.get_weight()
            )

        # 3. Squash internal and output neurons
        for neuron in self.all_neurons.values():
            if not neuron.get_role().is_input:
                neuron.set_value(activation(neuron.get_temp_value()))

        # 4. Act
        self.activate_neurons()

    def activate_neurons(self):
        max_value = 0.0
        max_neuron = None
        for neuron in self.all_neurons.values():
            if neuron.get_role().is_output and neuron.get_value() > max_value:
                max_value = neuron.get_value()
                max_neuron = neuron

        if max_neuron is not None:
            max_neuron.activate()

    def mutate(self):
        if not self.connections:
            return
        connection = random.choice(self.connections)
        rnd = random.random()
        if rnd < 0.1:
            # Rewire the source end to another valid source neuron
            if config.VERBOSE:
                print("Mutating source neuron")
            connection.set_source(self.get_neuron(random.choice(SOURCE_ROLES)))
        elif rnd < 0.2:
            # Rewire the target end to another valid target neuron
            if config.VERBOSE:
                print("Mutating target neuron")
            connection.set_target(self.get_neuron(random.choice(TARGET_ROLES)))
        elif rnd < 0.3:
            # Replace the whole connection
            if config.VERBOSE:
                print("Mutating whole connection")
            self.connections.remove(connection)
            self.create_new_connection()
        else:
            connection.mutate_weight(config.VERBOSE)
        self.prune_unused_neurons()

    def prune_unused_neurons(self):
        used = set()
        for connection in self.connections:
            used.add(connection.get_source().get_role())
            used.add(connection.get_target().get_role())
        for role in list(self.all_neurons):
            if role not in used:
                del self.all_neurons[role]

    def get_random_half(self):
        n = len(self.connections)
        indices = random.sample(range(0, n), n // 2)
        return [self.connections[i] for i in indices]

    def __str__(self):
        temp = ""
        for c in self.connections:
            temp += f"{c.get_source().get_role()}, {c.get_weight():.2f}, {c.get_target().get_role()}\n"
        return temp


def activation(x):
    return math.tanh(x)
