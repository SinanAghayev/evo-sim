import random

import data_types.constants as constants
from data_types.brain import Brain
from data_types.creature import Creature
from data_types.enums import Direction
from data_types.neuron_role import NeuronRole
from data_types.simulator import Simulator


def make_creature(x=10, y=20):
    creature = Creature(x=x, y=y, create_new_brain=False)
    return creature


def test_sensors_read_the_world():
    creature = make_creature(x=50, y=200)
    brain = creature.get_brain()
    neuron = brain.get_neuron(NeuronRole.X_COORD)
    assert neuron.sense() == 50 / constants.GRID_SIZE
    east = brain.get_neuron(NeuronRole.DIST_TO_EAST)
    assert east.sense() == (constants.GRID_SIZE - 1 - 50) / constants.GRID_SIZE
    assert brain.get_neuron(NeuronRole.BIAS).sense() == 1.0


def test_brain_reacts_to_inputs():
    # bias -> move_east with a positive weight must make the creature move east
    creature = make_creature()
    creature.set_facing_direction(Direction.WEST)
    brain = creature.get_brain()
    from data_types.connection import Connection

    brain.connections = [
        Connection(
            brain.get_neuron(NeuronRole.BIAS),
            brain.get_neuron(NeuronRole.MOVE_EAST),
            2.0,
            creature,
        )
    ]
    brain.evaluate_connections()
    assert creature.get_will_move()
    assert creature.get_facing_direction() == Direction.EAST


def test_mutation_keeps_brain_valid():
    random.seed(3)
    creature = Creature()
    brain = creature.get_brain()
    for _ in range(2000):
        brain.mutate()
        assert len(brain.connections) == constants.BRAIN_COMPLEXITY
        for connection in brain.connections:
            source = connection.get_source().get_role()
            target = connection.get_target().get_role()
            assert source.is_input or source.is_internal
            assert target.is_output or target.is_internal
            assert abs(connection.get_weight()) <= constants.WEIGHT_RANGE
            assert brain.all_neurons[source] is connection.get_source()
            assert brain.all_neurons[target] is connection.get_target()


def test_generation_keeps_population_and_grid_consistent():
    simulator = Simulator(seed=1)
    simulator.create()
    simulator.run_generation()
    assert len(simulator.creatures) == constants.CREATURE_COUNT
    occupied = sum(
        cell == constants.CREATURE for row in simulator.grid for cell in row
    )
    assert occupied == constants.CREATURE_COUNT
    for creature in simulator.creatures:
        assert simulator.grid[creature.y][creature.x] == constants.CREATURE
        assert creature.get_age() == 0
    assert len(simulator.history) == 1


def test_walls_block_movement():
    simulator = Simulator(seed=1)
    creature = make_creature(x=5, y=5)
    simulator.create_creature(creature)
    simulator.add_wall(6, 5)
    simulator.move_creature_in_direction(creature, Direction.EAST)
    assert (creature.x, creature.y) == (5, 5)
