# Testing Evidence

## Purpose

This document shows that FrameFlow produces correct, repeatable results for the three required test cases, three screenshot-backed GUI cases, and several edge cases. The expected totals were checked independently from the algorithms, not copied from program output.

**Environment:** Python 3.14.2, Windows, standard library only (`tkinter`, `unittest`, `argparse`).

## How to reproduce

```bash
cd FrameFlow
python -m unittest -v test_algorithms
```

Expected console summary:

```text
Ran 12 tests

OK
```

Console trace mode can be checked with:

```bash
python main.py 1 2 3 1 4 5 2 1 2 3 4 5 -f 3 -a FIFO
```

## Automated test inventory

| Test | What it verifies |
|---|---|
| `test_all_algorithms` | The three required cases: hits, faults, trace length, and frame bounds. |
| `test_screenshot_evidence_cases` | The three screenshot-backed cases: totals, rates, final frames, and HIT/FAULT pattern. |
| `test_trace_fields_and_final_frames` | Step numbers, status values, frame contents, victim index, and final frames. |
| `test_single_frame` | Correct behavior with one frame. |
| `test_all_hits_after_first_reference` | Repeated references after the first fault. |
| `test_optimal_evicts_page_never_used_again` | Optimal victim choice with infinity/never-used pages. |
| `test_algorithm_name_is_case_insensitive` | Input normalization for algorithm names. |
| `test_invalid_frame_count` | Zero frames are rejected. |
| `test_empty_reference_string` | Empty input is rejected. |
| `test_invalid_algorithm` | Unknown algorithm is rejected. |
| `test_validation_edge_cases` | Boolean frame/page values, negative pages, non-string algorithm, and `None` input. |
| `test_reference_generator_is_accepted` | Generic iterables of pages are accepted. |

## Required test cases — expected vs. actual

### Test Case 1

**Input:** `1 2 3 1 4 5 2 1 2 3 4 5` · **Frames:** `3`

| Algorithm | Expected (hits / faults) | Actual hits | Actual faults | Actual hit rate | Actual fault rate | Actual final frames |
|---|---:|---:|---:|---:|---:|---|
| FIFO | 2 / 10 | 2 | 10 | 16.67% | 83.33% | `[5, 3, 4]` |
| LRU | 2 / 10 | 2 | 10 | 16.67% | 83.33% | `[5, 4, 3]` |
| OPTIMAL | 5 / 7 | 5 | 7 | 41.67% | 58.33% | `[4, 2, 5]` |

### Test Case 2

**Input:** `1 2 3 4 1 2 5 1 2 3 4 5` · **Frames:** `3`

| Algorithm | Expected (hits / faults) | Actual hits | Actual faults | Actual hit rate | Actual fault rate | Actual final frames |
|---|---:|---:|---:|---:|---:|---|
| FIFO | 3 / 9 | 3 | 9 | 25.00% | 75.00% | `[5, 3, 4]` |
| LRU | 2 / 10 | 2 | 10 | 16.67% | 83.33% | `[3, 4, 5]` |
| OPTIMAL | 5 / 7 | 5 | 7 | 41.67% | 58.33% | `[4, 2, 5]` |

### Test Case 3

**Input:** `7 0 1 2 0 3 0 4 2 3 0 3 2` · **Frames:** `3`

| Algorithm | Expected (hits / faults) | Actual hits | Actual faults | Actual hit rate | Actual fault rate | Actual final frames |
|---|---:|---:|---:|---:|---:|---|
| FIFO | 3 / 10 | 3 | 10 | 23.08% | 76.92% | `[0, 2, 3]` |
| LRU | 4 / 9 | 4 | 9 | 30.77% | 69.23% | `[0, 3, 2]` |
| OPTIMAL | 6 / 7 | 6 | 7 | 46.15% | 53.85% | `[2, 0, 3]` |

All nine expected pairs match the actual results.

## Screenshot-backed results

The following screenshots were captured from the GUI and are stored beside this file. The expected values were derived from the visible reference strings and checked independently; the algorithms were not changed to make the output match the screenshots.

**Screenshot A — FIFO**

![FIFO result](<Screenshot 2026-11-30 141350.png>)

**Screenshot B — LRU**

![LRU result](<Screenshot 2026-11-30 141622.png>)

**Screenshot C — Optimal**

![Optimal result](<Screenshot 2026-11-30 141639.png>)

| Case | Input | Frames | Expected hits / faults | Screenshot hits / faults | Hit rate | Fault rate | Final frames | Status pattern |
|---|---|---:|---:|---:|---:|---:|---|---|
| A — FIFO | `1 2 3 1 4 5 2 1 2 3 4 5` | 3 | 2 / 10 | 2 / 10 | 16.67% | 83.33% | `[5, 3, 4]` | `FFFHFFFFHFFF` |
| B — LRU | `5 0 6 4 9 7 5 5 6 8 8 0` | 3 | 2 / 10 | 2 / 10 | 16.67% | 83.33% | `[0, 6, 8]` | `FFFFFFFHFFHF` |
| C — OPTIMAL | `1 2 5 0 2 4 2 6 7 0 0 3` | 3 | 4 / 8 | 4 / 8 | 33.33% | 66.67% | `[3, 7, 4]` | `FFFFHFHFFHHF` |

`F` means FAULT and `H` means HIT, in reference order. The rates are computed as `count / 12 × 100`. All three screenshot results match the independently derived expected values.

## Frame-by-frame sample — FIFO, Test Case 1

| Step | Page | Frames after step | Replaced | Status |
|---:|---:|---|---:|---|
| 1 | 1 | `[1]` | - | FAULT |
| 2 | 2 | `[1, 2]` | - | FAULT |
| 3 | 3 | `[1, 2, 3]` | - | FAULT |
| 4 | 1 | `[1, 2, 3]` | - | HIT |
| 5 | 4 | `[4, 2, 3]` | 1 | FAULT |
| 6 | 5 | `[4, 5, 3]` | 2 | FAULT |
| 7 | 2 | `[4, 5, 2]` | 3 | FAULT |
| 8 | 1 | `[1, 5, 2]` | 4 | FAULT |
| 9 | 2 | `[1, 5, 2]` | - | HIT |
| 10 | 3 | `[1, 3, 2]` | 5 | FAULT |
| 11 | 4 | `[1, 3, 4]` | 2 | FAULT |
| 12 | 5 | `[5, 3, 4]` | 1 | FAULT |

The FIFO queue advances only on replacement; hits at steps 4 and 9 do not change the pointer.

## Edge-case verification

| Case | Input | Result |
|---|---|---|
| One frame | `[1, 1, 2, 1, 3]`, frames `1` | FIFO/LRU/Optimal: 1 hit, 4 faults, final `[3]`. |
| Repeated page | `[4, 4, 4, 4, 4, 4]`, frames `2` | 5 hits, 1 fault, final `[4]`. |
| Never-used-again page | `[1, 2, 3, 3, 2]`, frames `2`, OPTIMAL | Step 3 evicts page `1`; 2 hits, 3 faults. |
| Lower-case algorithm | `[1, 2, 3]`, frames `2`, `"  lru  "` | Normalized to `LRU`; runs correctly. |
| Invalid values | `0` frames, `True` as frame count, negative page, `None` algorithm, `None` input | Each raises `ValueError`. |
| Generator input | `(p for p in [1, 2, 1, 3])` | Accepted and simulated. |

## GUI verification

The interface was smoke-tested at its default `1180×960` size and at the `980×720` minimum. The following checks passed:

| Check | Result |
|---|---|
| Run, step, previous, reset, autoplay, algorithm switch | Passed |
| Enter-to-run in both input fields | Passed |
| Step scrubber and `← / →`, `A`, `R` shortcuts | Passed |
| Autoplay advance, pause, user scrub interrupt, and clean stop at the final step | Passed |
| Mouse wheel over the form scrolls the dashboard; wheel over the trace keeps native table scrolling | Passed |
| Random generator with auto-run on and off | Passed |
| CSV export | Header plus 12 trace rows written correctly |
| Comparison window | Winner badge, highlighted winner row and bar, gridlines, algorithm names, and summary all render correctly |
| Screenshot-backed GUI results | FIFO, LRU, and OPTIMAL displays match the independently derived expected totals and final frames |

## Conclusion

The implementation satisfies the guideline requirement: frame-by-frame traces, HIT/FAULT per reference, final frames, total hits/faults, and ratios are all produced and verified. The Optimal algorithm consistently has the fewest faults in the three required cases, as expected for an algorithm with future knowledge. The screenshot-backed cases independently confirm the same totals, rates, and final frames shown by the GUI, and the GUI checks above confirm that the presentation layer is usable at both the default and minimum window sizes.
