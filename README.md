# FrameFlow

FrameFlow is a Python page-replacement simulator for **PT 101 – Platform Technologies, Final Project, Topic 3**. It implements FIFO, LRU, and Optimal replacement, shows a frame-by-frame trace, and compares the three algorithms side by side.

## What it does

- Reads a page-reference string and a frame count.
- Simulates each reference in order and marks it as **HIT** or **FAULT**.
- Applies the selected replacement rule when memory is full.
- Shows memory contents, the replaced page, final frames, totals, and percentages.
- Provides step/pause/autoplay playback and an all-algorithm comparison chart.
- Two-column dashboard: controls on the left, full-height trace on the right.
- Step scrubber, keyboard shortcuts, hover feedback, alternating trace rows, and CSV export.

## Requirements

- Python 3.x
- No third-party packages; the GUI uses Python's built-in `tkinter`.
- On Linux, install Tk separately if it is not already available (for example, `python3-tk`).

## Quick start

### Graphical interface

```bash
python main.py
```

The window opens with a sample reference string and three frames already filled in. Press **RUN** or hit **Enter** in either input field.

### Command line

Running with page references skips the GUI and prints a console trace:

```bash
python main.py 1 2 3 1 4 5 2 1 2 3 4 5 -f 3 -a FIFO
python main.py "7 0 1 2 0 3 0 4 2 3 0 3 2" -f 3 -a OPTIMAL
python main.py --gui
```

Options:

| Option | Meaning |
|---|---|
| `references` | Non-negative integers separated by spaces |
| `-f`, `--frames` | Positive number of page frames; default `3` |
| `-a`, `--algorithm` | `FIFO`, `LRU`, or `OPTIMAL`; default `FIFO` |
| `--gui` | Open the graphical interface explicitly |

## Inputs and outputs

**Input**

- Page-reference string, e.g. `1 2 3 1 4 5 2 1 2 3 4 5`
- Number of page frames (the GUI allows 1–20 so the memory boxes stay readable)
- Algorithm selection

**Output**

- Frame-by-frame trace: step number, current page, frame contents, replaced page, and status
- Total hits and page faults
- Hit and fault percentages
- Final frame contents
- Comparison table and page-fault chart for FIFO, LRU, and Optimal

A **hit** means the page is already in memory. A **fault** means it is not; if memory is full, one existing page is evicted according to the algorithm.

## Project structure

| File | Purpose |
|---|---|
| `main.py` | CLI parser and application entry point |
| `simulator.py` | Input validation and simulation dispatch |
| `algorithms.py` | FIFO, LRU, and Optimal implementations |
| `gui.py` | Main Tkinter interface, playback, and trace table |
| `comparison.py` | Shared algorithm-comparison window |
| `display.py` | Console trace formatter |
| `test_algorithms.py` | Unit tests and expected results |
| `docs/` | User guide, testing evidence, demo outline, contribution template |

## Testing

```bash
python -m unittest -v test_algorithms
```

All 12 tests pass on Python 3.14.2. They cover the three required cases, the three screenshot-backed cases, trace fields, single-frame runs, repeated hits, Optimal tie/never-used-again behavior, and invalid inputs.

## Documentation

- [User guide](docs/USER_GUIDE.md)
- [Testing evidence](docs/TESTING_EVIDENCE/TESTING_EVIDENCE.md)
- [Contribution record template](docs/CONTRIBUTIONS.md)

The demo PowerPoint is kept outside the repository.

## References

- Silberschatz, A., Galvin, P. B., & Gagne, G. *Operating System Concepts* — page replacement algorithms.
- Python Software Foundation. *Python documentation* and *Tkinter documentation*. https://docs.python.org/3/

> Academic note: implement and explain your own work. Cite any additional resources or assistance according to your instructor's policy.
