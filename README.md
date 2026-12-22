# evo-sim

An evolution simulation: 500 creatures, each with a tiny neural network for a
brain, live on a 250 x 250 grid for 400 steps. At the end of each generation only
the creatures standing in the green **safe zone** survive. Survivors live on and
breed: each child gets half of its brain connections from each of two random
survivors, sometimes with a mutation. Nobody tells them where the zone is, yet
after a few dozen generations most of the population learns to walk there and
stay.

## Run it

```bash
pip install -r requirements.txt
python main.py                         # window
python main.py --seed 7                # reproducible run
python main.py --headless --generations 60   # no window, prints survival per generation
```

Keys in the window: `V` show a survivor's brain graph at the end of each
generation, `M` toggle mutation, `S` toggle drawing (much faster), `L` slow
mode. Drag with the left mouse button to draw walls.

Tests: `python -m pytest tests`

## How a brain works

A brain is a list of weighted connections (the genome, `BRAIN_COMPLEXITY` of
them). Neurons come in three kinds:

- **Inputs (sensors):** age, x, y, distance to each wall, a constant bias, a slow
  oscillator, and random noise.
- **Internal neurons:** three of them; they keep their value from the previous
  step, so they work as a little memory.
- **Outputs (actions):** move west, north, east or south, move left, forward,
  right, backward or randomly, turn left or right, or do nothing.

Every step the sensors are read, signals flow through the weighted connections,
internal and output neurons are squashed with `tanh`, and the strongest positive
output fires.

## Tweaking

- `data_types/constants.py`: world size, population, brain size, safe zone,
  mutation rates.
- `data_types/config.py`: feature switches (mutation, radiation, verbose logs).
- `Simulator.surviving_rule` decides who survives; change it to set a new
  challenge.

`Simulator` does not depend on pygame: give it a renderer with
`draw_cell(x, y, color)` or run it headless.
