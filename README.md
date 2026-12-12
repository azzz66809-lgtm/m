# Shuttle Stop Crowd Ranking – Merge Sort Visualizer

## Chosen Problem

Campus shuttle stops each have a crowd estimate (`stop_name`, `crowd_count`). The app ranks the stops from most to least crowded so the operator knows where to send an extra shuttle, and shows step by step how the ranking is built.

## Chosen Algorithm

**Merge Sort** (written by hand: no `sorted()`, `list.sort()` or `in` in the sorting code).

- **Why it fits:** Merge Sort always takes O(n log n) comparisons, whatever the order of the data, so crowd data that arrives in any order is handled equally well. Its split → merge structure is easy to animate: each step is either a split or one comparison between two run fronts.
- **Stable:** stops with equal crowds keep their original order (ties take the left item first).
- **Assumptions:** every stop has a name and a whole-number crowd count between 0 and 100000.
- **Preconditions:** none on the order of the data (it does not need to be pre-sorted). The app *does* check the input format before sorting (see Testing), and limits input to 30 stops so the visualization stays readable.
- **Data structure:** a Python `list` of `(stop_name: str, crowd_count: int)` tuples. Sorted in **descending** order of `crowd_count`.

## Demo

![Start of a run](screenshot_start.png)

![Auto-play of a full run](demo.gif)

![Final result](screenshot_final.png)

## Problem Breakdown & Computational Thinking

### Flowchart

```mermaid
flowchart TD
    A[User types stops or clicks Generate random] --> B[Click Sort and visualize]
    B --> C{Input valid?}
    C -- No --> D[Show helpful error message]
    D --> A
    C -- Yes --> E[Merge Sort the list and record every step as a frame]
    E --> F[Show frame 1 plus result summary and final ranking]
    F --> G[User drags Step slider or presses Play]
    G --> H[Render the chosen frame as coloured bars]
    H --> G
```

Inside Merge Sort:

```mermaid
flowchart TD
    S[sort lo..hi] --> B{1 item or fewer?}
    B -- Yes --> R[Return: already sorted]
    B -- No --> M[Split at middle and record a frame]
    M --> L[sort left half]
    L --> RT[sort right half]
    RT --> MG[merge: compare fronts of both runs, take the more crowded one, record a frame each time]
    MG --> R
```

### Four Pillars

- **Decomposition:** (1) parse and validate input, (2) split the list into halves until each has 1 stop, (3) merge two sorted halves by comparing their front items, (4) record a frame after each split/comparison/merge, (5) render a frame and the final ranking.
- **Pattern Recognition:** the same pattern repeats at every level: split in half → sort each half → merge. Merging always repeats "compare the two front items, take the more crowded one, advance".
- **Abstraction:**
  - *Shown:* the list of stops as bars, which part is being split or merged, the two items being compared, and a plain-English sentence for each step.
  - *Hidden:* array indices and slicing details, recursion call stack, and the temporary copy arrays.
- **Algorithm Design:** *Input* (text box of `name, count` lines or random generator) → *Processing* (validate, Merge Sort with step recording) → *Output* (result sentence, step-by-step bar visualization, final ranking table).

### What the user sees (highlight legend)

| Colour | Meaning |
|--------|---------|
| Purple | Sub-list currently being split |
| Blue | Item waiting in the **left** run during a merge |
| Orange | Item waiting in the **right** run during a merge |
| Green | Item already placed in the merged output |
| Grey | Not involved in this step |
| Yellow outline | The two items being compared right now |
| Dark green | Final sorted result |

## Steps to Run (local)

```bash
git clone https://github.com/TODO_USERNAME/TODO_REPO.git
cd TODO_REPO
pip install -r requirements.txt
python app.py
```

Open http://127.0.0.1:7860 in your browser. Run the tests with `python tests.py`.

**requirements.txt**

```
gradio>=6.0,<7.0
```

**Using the app:** enter stops one per line as `stop name, crowd count` (or click *Generate random stops*), click *Sort & visualize*, then drag the *Step* slider or press *Play*. Data is either typed by the user or randomly generated; there is no fixed dataset file.

## Render Link

TODO: https://TODO.onrender.com

(Render settings: Build command `pip install -r requirements.txt`, Start command `python app.py`. The app reads Render's `PORT` variable.)

GitHub: https://github.com/TODO_USERNAME/TODO_REPO

## Testing

`python tests.py` runs 27 automated checks. Python's `sorted()` is used **only in the tests** to verify the hand-written Merge Sort. All checks passed (27 passed, 0 failed).

| # | Test | Input | Expected | Actual | Pass |
|---|------|-------|----------|--------|------|
| 1 | Typical list | A10, B50, C30, D5 | B50, C30, A10, D5 | Same | ✅ |
| 2 | Already sorted (descending) | A9, B7, C3 | A9, B7, C3 | Same | ✅ |
| 3 | Reverse sorted | A1, B2, C3, D4 | D4, C3, B2, A1 | Same | ✅ |
| 4 | Duplicates / ties | A5, B5, C9, D5 | C9, A5, B5, D5 (stable) | Same | ✅ |
| 5 | All equal | A4, B4, C4 | A4, B4, C4 | Same | ✅ |
| 6 | Single stop | Only 7 | Only 7 | Same | ✅ |
| 7 | Zeros | A0, B0, C3 | C3, A0, B0 | Same | ✅ |
| 8 | 300 random lists with many ties | random | Match reference sort, stable | All matched | ✅ |
| 9 | Input list not modified | any | Original unchanged | Unchanged | ✅ |
| 10 | Frames: first = input, last = sorted, no items lost | any | Yes | Yes | ✅ |
| 11 | Empty / whitespace-only input | `` | Error message | Error message | ✅ |
| 12 | Missing comma | `Library 42` | Error message | Error message | ✅ |
| 13 | Text or decimal instead of whole number | `Library, lots` / `Library, 4.5` | Error message | Error message | ✅ |
| 14 | Negative count | `Library, -3` | Error message | Error message | ✅ |
| 15 | Missing name | `, 5` | Error message | Error message | ✅ |
| 16 | More than 30 stops | 31 lines | Error message | Error message | ✅ |
| 17 | Comma in stop name | `Union, University, 12` | Accepted as one stop | Accepted | ✅ |

The screenshots and GIF above show a full run on the sample data (8 stops, 33 steps). The app was also run through Gradio's API with the sample data (result: Union & University is most crowded, 120 people) and with invalid input (clear error shown).

## Author & Acknowledgment

- **Author:** TODO (name, student number)
- **Sources:** course notes for Merge Sort; Gradio documentation; VisuAlgo (idea of step-by-step sorting display).
- **AI use:** Claude (Anthropic) generated the first draft of `app.py`, `tests.py` and this README from the project guidelines. I reviewed, ran and tested the code before submitting. TODO: edit this to reflect what you actually did (must stay within AI Level 4).
