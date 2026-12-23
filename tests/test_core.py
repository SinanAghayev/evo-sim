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


def test_challenges_decide_survival():
    from data_types.challenges import get_challenge

    corners = Simulator(seed=1, challenge="corners")
    creature = make_creature(x=3, y=245)
    corners.create_creature(creature)
    assert corners.surviving_rule(creature)
    creature.x, creature.y = 125, 125
    assert not corners.surviving_rule(creature)

    circle = get_challenge("circle")
    assert circle.safe(125, 125, 1) and not circle.safe(10, 10, 1)


def test_wall_challenge_builds_walls_and_spawns_off_them():
    simulator = Simulator(seed=1, challenge="wall_gap")
    assert simulator.grid[0][124] == constants.WALL
    assert simulator.grid[125][124] == constants.EMPTY  # the gap
    simulator.create()
    for creature in simulator.creatures:
        assert (creature.x, creature.y) not in set(simulator.challenge.walls())


def test_radiation_kills_and_population_refills():
    simulator = Simulator(seed=2, challenge="radiation")
    simulator.create()
    simulator.run_generation()
    assert simulator.history[-1] < 1.0  # some died
    assert len(simulator.creatures) == constants.CREATURE_COUNT


def test_blocked_and_crowd_sensors():
    simulator = Simulator(seed=1)
    creature = make_creature(x=0, y=5)
    simulator.create_creature(creature)
    creature.set_facing_direction(Direction.WEST)
    blocked = creature.get_brain().get_neuron(NeuronRole.BLOCKED_FORWARD)
    assert blocked.sense() == 1.0
    creature.set_facing_direction(Direction.EAST)
    assert blocked.sense() == 0.0
    simulator.create_creature(make_creature(x=1, y=5))
    crowd = creature.get_brain().get_neuron(NeuronRole.CROWD)
    assert crowd.sense() == 1 / 8


def test_jumping_strip_moves():
    from data_types.challenges import get_challenge, DRIFT_START

    jump = get_challenge("jump")
    assert jump.safe(125, 0, DRIFT_START - 1) and not jump.safe(125, 0, DRIFT_START)
    assert jump.safe(30, 0, DRIFT_START)
