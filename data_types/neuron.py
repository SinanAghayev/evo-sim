from data_types.neuron_role import NeuronRole


class Neuron(object):
    """A node in a creature's brain.

    Input neurons read a sensor every step, internal neurons keep their value
    between steps (a tiny bit of memory), output neurons trigger an action.
    """

    def __init__(self, role: NeuronRole, creature):
        self.role = role
        self.creature = creature

        self.temp_value = 0.0
        self.value = 0.0

    def sense(self) -> float:
        """Read this neuron's sensor (input neurons only) into value."""
        self.value = self.role.read_value(self.creature)
        return self.value

    def activate(self):
        self.role.activate(self.creature)

    # Getter and setter for role
    def get_role(self) -> NeuronRole:
        return self.role

    def set_role(self, value: NeuronRole):
        self.role = value

    # Getter and setter for creature
    def get_creature(self):
        return self.creature

    def set_creature(self, value):
        self.creature = value

    # Getter and setter for temp_value
    def get_temp_value(self):
        return self.temp_value

    def set_temp_value(self, value):
        self.temp_value = value

    # Getter and setter for value
    def get_value(self):
        return self.value

    def set_value(self, value):
        self.value = value
