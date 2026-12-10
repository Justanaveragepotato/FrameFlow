# FrameFlow User Guide

## 1. Starting the program

From the project folder:

```bash
python main.py
```

The main window opens with:

- **Page references:** `1 2 3 1 4 5 2 1 2 3 4 5`
- **Frame count:** `3`
- **Algorithm:** `FIFO`

You may replace these with your own values.

## 2. Entering an input

### Page references

Type non-negative integers separated by spaces:

```text
7 0 1 2 0 3 0 4 2 3 0 3 2
```

Commas are not accepted. Negative numbers and text are rejected with an error dialog.

### Frame count

Enter a positive whole number from 1 to 20. The limit keeps the memory boxes readable on screen. The command-line interface does not apply this display limit.

### Algorithm

Choose one of:

| Algorithm | Rule |
|---|---|
| `FIFO` | Evict the page that has been in memory the longest. |
| `LRU` | Evict the page that has not been used for the longest time. |
| `OPTIMAL` | Evict the page whose next use is farthest in the future. |

The description below the fields updates when you change the selection.

## 3. Main buttons

| Button | What it does |
|---|---|
| **RUN** | Validates the input, runs the selected algorithm, rebuilds the trace table, and resets playback to step 0. |
| **COMPARE** | Runs FIFO, LRU, and Optimal on the same input and opens a window with a results table, bar chart, and winner summary. |
| **RANDOM** | Opens a generator for a random reference string. By default it runs the new simulation immediately; uncheck **Run simulation after generating** to only fill the input field. |

Pressing **Enter** in either input field is the same as clicking **RUN**.

### Random generator

The dialog asks for the number of references (1–100) and the maximum page number (0–999). Press **Enter** in either field or click **GENERATE REFERENCES**. The dialog opens focused, with the length already selected.

With **Run simulation after generating** checked, the new references replace the input and the simulation runs immediately. Uncheck it if you want to review or edit the generated string first; the old results are cleared so they cannot be confused with the new input.

## 4. Reading the results

### Statistics cards

- **HITS:** number of references already found in memory.
- **PAGE FAULTS:** number of references not found in memory.
- **HIT RATE:** `hits / total references × 100`.
- **FAULT RATE:** `faults / total references × 100`.

### Physical memory panel

- **Current Page** shows the page being processed at the current step.
- **Final Frames** shows the memory contents after the last reference.
- Each frame box is color-highlighted for the current step:
  - Green — a hit; the requested page was already in that frame.
  - Red — a fault that replaced the page in that frame.
  - Blue — a fault that loaded a page into an empty frame.
- A small legend under the status line shows the same meanings.

### Trace table

| Column | Meaning |
|---|---|
| `STEP` | Reference number, starting at 1. |
| `PAGE` | The page requested at that step. |
| `FRAME 1…N` | Memory contents after the step. `-` means the frame is still empty. |
| `REPLACED` | Page that was evicted, or `-` for a hit or a fault that filled an empty frame. |
| `STATUS` | `HIT` in green or `FAULT` in red. |

The current row is selected automatically during playback.

## 5. Playback controls

| Control | What it does |
|---|---|
| **PREVIOUS** | Moves one step back and stops autoplay. |
| **RESET** | Returns to step 0 and clears the memory display. |
| **AUTO PLAY** | Advances one step every 0.8 seconds; click again to pause. |
| **NEXT** | Moves one step forward and stops autoplay. |
| Slider | Drag to jump directly to any step; stops autoplay. |
| `Step X / Y` | Current step out of total references. |

Keyboard shortcuts work when an input field is not focused: **← / →** step, **A** toggles autoplay, **R** resets.

At step 0, memory is empty and the status says “Ready to begin simulation.”

### Trace extras

- The **EXPORT CSV** button in the trace header saves the visible trace, including the header row, to a `.csv` file.
- Trace rows alternate background shade to make long traces easier to follow.
- The header badge shows the active algorithm, frame count, and reference count.

## 6. Comparison window

**COMPARE** opens a separate window containing:

- A table with hits, faults, hit rate, and fault rate for each algorithm.
- A horizontal bar chart of page faults with gridlines; shorter is better.
- A green winner badge, a highlighted winning row and bar, and a summary naming the algorithm with the fewest faults or a tie.

The comparison uses the same input and frame count for all three algorithms, which makes the comparison fair.

## 7. Command-line mode

Run the GUI with no arguments. Supply references to print a console trace instead:

```bash
python main.py 1 2 3 1 4 5 2 1 2 3 4 5 -f 3 -a LRU
```

Example output columns are `PAGE`, `FRAMES`, `REPLACED`, and `STATUS`, followed by final frames, totals, and percentages.

Use `python main.py --help` for all options.

## 8. Troubleshooting

| Message | Cause / fix |
|---|---|
| `Page reference string cannot be empty.` | Enter at least one page number. |
| `Page references must be integers separated by spaces.` | Remove commas, letters, or extra punctuation. |
| `Page references cannot be negative.` | Use `0` or a positive integer. |
| `Frame count must be a valid integer.` | Enter a whole number. |
| `Frame count cannot exceed 20.` | Use the CLI for larger frame counts. |
| `Unknown algorithm. Choose FIFO, LRU, or OPTIMAL.` | Select a valid algorithm in the dropdown. |

After an invalid run, previous results are cleared so stale output is not mistaken for a valid result.

## 9. Presentation tip

Use the default input for a first run, step through the first five references slowly, then use **COMPARE** to show that Optimal produces the fewest faults. Keep a backup copy of the source code on a flash drive as required by the guideline.
