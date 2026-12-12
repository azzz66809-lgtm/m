"""
Shuttle Stop Crowd Ranking - Merge Sort Visualizer (CISC 121)

Problem : rank campus shuttle stops by crowd_count (most crowded first) so we
          know where to send an extra shuttle.
Algorithm: Merge Sort, written by hand (no sorted(), list.sort(), or `in`).
Data     : list of (stop_name: str, crowd_count: int) tuples.
"""

import html
import os
import random
import time

import gradio as gr

MAX_STOPS = 30  # keeps the visualization readable

SAMPLE_DATA = """Stauffer Library, 42
ARC (Athletics & Recreation Centre), 87
Goodwin Hall, 15
Kingston Hall, 63
Union & University, 120
Mac-Corry, 28
Duncan McArthur Hall, 9
West Campus, 51"""

# Pool of realistic-sounding stop names used by the random generator
STOP_POOL = [
    "Stauffer Library", "ARC", "Goodwin Hall", "Kingston Hall",
    "Union & University", "Mac-Corry", "Duncan McArthur Hall", "West Campus",
    "Beamish-Munro Hall", "Jeffery Hall", "Biosciences Complex", "Richardson Stadium",
    "Victoria Hall", "Leonard Hall", "Ban Righ Hall", "Dunning Hall",
    "Botterell Hall", "Miller Hall", "Nicol Hall", "Walter Light Hall",
    "Grant Hall", "Queen's Centre", "Mitchell Hall", "Harkness Hall",
    "Craine Building", "Chernoff Hall", "Clark Hall", "Etherington Hall",
    "Kingston General Hospital", "Residence Commons",
]


# ----------------------------------------------------------------------------
# 1. INPUT PARSING + VALIDATION
# ----------------------------------------------------------------------------
def parse_stops(text):
    """Turn the textbox contents into a list of (name, count) tuples.

    Returns (stops, error_message). Exactly one of them is None.
    Expected format: one stop per line, `stop name, crowd count`.
    """
    if text is None or text.strip() == "":
        return None, "The input is empty. Add at least one line like `Library, 42`."

    stops = []
    for line_no, raw in enumerate(text.splitlines(), start=1):
        line = raw.strip()
        if line == "":
            continue  # ignore blank lines

        # rsplit so stop names may contain commas
        parts = line.rsplit(",", 1)
        if len(parts) != 2:
            return None, f"Line {line_no} (`{line}`): use the format `stop name, crowd count`."

        name, count_text = parts[0].strip(), parts[1].strip()
        if name == "":
            return None, f"Line {line_no}: the stop name is missing."
        if not count_text.lstrip("-").isdigit():
            return None, f"Line {line_no} (`{line}`): crowd count `{count_text}` must be a whole number."
        count = int(count_text)
        if count < 0:
            return None, f"Line {line_no}: crowd count can't be negative (got {count})."
        if count > 100000:
            return None, f"Line {line_no}: crowd count {count} is unrealistically large (max 100000)."
        stops.append((name, count))

    if len(stops) == 0:
        return None, "No valid stops found. Add at least one line like `Library, 42`."
    if len(stops) > MAX_STOPS:
        return None, f"Too many stops ({len(stops)}). Please use at most {MAX_STOPS}."
    return stops, None


def generate_random_stops(n):
    """Generate n random stops (names from STOP_POOL, random crowd counts)."""
    n = int(n)
    names = list(STOP_POOL)
    random.shuffle(names)
    lines = []
    for i in range(n):
        lines.append(f"{names[i]}, {random.randint(0, 150)}")
    return "\n".join(lines)


# ----------------------------------------------------------------------------
# 2. MERGE SORT (hand-written) THAT RECORDS EVERY STEP
# ----------------------------------------------------------------------------
# Sorting order: DESCENDING by crowd_count (most crowded first).
# Stability: on a tie we take from the LEFT run first (>=), so stops with equal
# crowds keep their original relative order.
#
# Each recorded "frame" is a dict:
#   items : list of (name, count) in the order currently displayed
#   roles : list of strings, one per item:
#           "idle"   - not involved right now
#           "range"  - inside the sub-list currently being split
#           "merged" - already placed into the merged output
#           "left"   - still waiting in the left run
#           "right"  - still waiting in the right run
#           "done"   - final sorted result
#   compare : indices of the two items being compared (or [])
#   message : plain-English explanation of this step
def merge_sort_with_steps(stops):
    """Sort `stops` by crowd (descending) using Merge Sort.

    Returns (sorted_list, frames, stats) where stats counts comparisons.
    """
    arr = list(stops)          # work on a copy; never mutate the caller's list
    frames = []
    stats = {"comparisons": 0}

    def record(message, roles=None, compare=None, items=None):
        frames.append({
            "items": list(items) if items is not None else list(arr),
            "roles": list(roles) if roles is not None else ["idle"] * len(arr),
            "compare": list(compare) if compare else [],
            "message": message,
        })

    def roles_for_range(lo, hi):
        roles = ["idle"] * len(arr)
        for i in range(lo, hi):
            roles[i] = "range"
        return roles

    def merge(lo, mid, hi):
        """Merge the two sorted runs arr[lo:mid] and arr[mid:hi]."""
        left = arr[lo:mid]     # copy of left run
        right = arr[mid:hi]    # copy of right run
        i = j = 0              # next unused item in left / right
        k = lo                 # next free slot in the output
        n_left, n_right = len(left), len(right)

        # Compare the fronts of both runs; the more crowded stop goes first.
        while i < n_left and j < n_right:
            stats["comparisons"] += 1
            # Build the "in flight" view: merged | left remaining | right remaining
            view = arr[lo:k] + left[i:] + right[j:]
            roles = ["merged"] * (k - lo) + ["left"] * (n_left - i) + ["right"] * (n_right - j)
            cmp_left = k - lo                  # position of left[i] in the view
            cmp_right = cmp_left + (n_left - i)  # position of right[j] in the view
            full_items = arr[:lo] + view + arr[hi:]
            full_roles = ["idle"] * lo + roles + ["idle"] * (len(arr) - hi)
            record(
                f"Compare {left[i][0]} ({left[i][1]}) with {right[j][0]} ({right[j][1]}). "
                f"The more crowded stop goes next.",
                full_roles, [lo + cmp_left, lo + cmp_right], full_items,
            )
            if left[i][1] >= right[j][1]:      # >= keeps the sort stable
                arr[k] = left[i]
                i += 1
            else:
                arr[k] = right[j]
                j += 1
            k += 1

        # One run is empty: copy whatever is left of the other run.
        while i < n_left:
            arr[k] = left[i]
            i += 1
            k += 1
        while j < n_right:
            arr[k] = right[j]
            j += 1
            k += 1

        roles = ["idle"] * len(arr)
        for p in range(lo, hi):
            roles[p] = "merged"
        record(f"Merged positions {lo + 1}-{hi} into one sorted run.", roles)

    def sort(lo, hi):
        """Recursively sort arr[lo:hi] (hi is exclusive)."""
        if hi - lo <= 1:       # base case: 0 or 1 item is already sorted
            return
        mid = (lo + hi) // 2
        record(f"Split positions {lo + 1}-{hi} into [{lo + 1}-{mid}] and [{mid + 1}-{hi}].",
               roles_for_range(lo, hi))
        sort(lo, mid)          # sort left half
        sort(mid, hi)          # sort right half
        merge(lo, mid, hi)     # combine the two sorted halves

    record("Starting list (unsorted).")
    sort(0, len(arr))
    record("Done! The list is sorted from most to least crowded.", ["done"] * len(arr))
    return arr, frames, stats


# ----------------------------------------------------------------------------
# 3. RENDERING (HTML bars)
# ----------------------------------------------------------------------------
ROLE_COLORS = {
    "idle": "#9ca3af",    # grey
    "range": "#a78bfa",   # purple  - being split
    "merged": "#34d399",  # green   - placed in merged output
    "left": "#60a5fa",    # blue    - waiting in left run
    "right": "#fb923c",   # orange  - waiting in right run
    "done": "#10b981",    # dark green - final
}

LEGEND_HTML = """
<div style="display:flex;flex-wrap:wrap;gap:12px;font-size:0.85em;margin:6px 0;">
  <span><span style="background:#a78bfa;padding:0 10px;border-radius:3px;">&nbsp;</span> being split</span>
  <span><span style="background:#60a5fa;padding:0 10px;border-radius:3px;">&nbsp;</span> left run (waiting)</span>
  <span><span style="background:#fb923c;padding:0 10px;border-radius:3px;">&nbsp;</span> right run (waiting)</span>
  <span><span style="background:#34d399;padding:0 10px;border-radius:3px;">&nbsp;</span> merged (placed)</span>
  <span><span style="background:#9ca3af;padding:0 10px;border-radius:3px;">&nbsp;</span> not involved</span>
  <span><span style="border:3px solid #facc15;padding:0 7px;border-radius:3px;">&nbsp;</span> being compared</span>
  <span><span style="background:#10b981;padding:0 10px;border-radius:3px;">&nbsp;</span> final</span>
</div>
"""


def render_frame(frame, step, total):
    """Return an HTML string showing one frame as horizontal bars."""
    items, roles, compare = frame["items"], frame["roles"], frame["compare"]
    biggest = max(count for _, count in items)
    biggest = biggest if biggest > 0 else 1

    rows = []
    for idx, (name, count) in enumerate(items):
        width = max(2, int(100 * count / biggest))  # keep zero-count bars visible
        color = ROLE_COLORS[roles[idx]]
        is_compared = len(compare) == 2 and (idx == compare[0] or idx == compare[1])
        border = "3px solid #facc15" if is_compared else "3px solid transparent"
        rows.append(
            f'<div style="display:flex;align-items:center;gap:8px;margin:3px 0;">'
            f'<div style="width:28px;text-align:right;opacity:0.6;font-size:0.8em;">{idx + 1}</div>'
            f'<div style="width:210px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;'
            f'font-size:0.9em;" title="{html.escape(name)}">{html.escape(name)}</div>'
            f'<div style="flex:1;"><div style="width:{width}%;background:{color};border:{border};'
            f'border-radius:4px;padding:2px 6px;box-sizing:border-box;color:#111;'
            f'font-weight:600;font-size:0.85em;min-width:34px;">{count}</div></div>'
            f'</div>'
        )

    return (
        f'<div style="font-size:0.9em;margin-bottom:6px;"><b>Step {step + 1} of {total}:</b> '
        f'{html.escape(frame["message"])}</div>' + "".join(rows)
    )


def ranking_table(sorted_stops):
    """Markdown table of the final ranking."""
    lines = ["| Rank | Stop | Crowd |", "|---:|---|---:|"]
    for rank, (name, count) in enumerate(sorted_stops, start=1):
        # escape pipes so a stop name can't break the table
        lines.append(f"| {rank} | {name.replace('|', '/')} | {count} |")
    return "\n".join(lines)


def explain_result(sorted_stops, stats):
    """Plain-English summary of the result for the user."""
    top_name, top_count = sorted_stops[0]
    msg = (f"### Result\n**Send the extra shuttle to: {top_name}** "
           f"({top_count} people waiting).\n\n")
    if len(sorted_stops) > 1:
        second_name, second_count = sorted_stops[1]
        msg += f"Next most crowded: {second_name} ({second_count}).\n\n"
    msg += (f"Merge Sort made **{stats['comparisons']} comparisons** for "
            f"{len(sorted_stops)} stops. Stops with equal crowds keep their original order (stable sort).")
    return msg


# ----------------------------------------------------------------------------
# 4. GRADIO EVENT HANDLERS
# ----------------------------------------------------------------------------
def run_sort(text):
    """Validate input, sort, and prepare everything the UI needs."""
    stops, error = parse_stops(text)
    if error:
        return (
            f"### Input problem\n{error}", "", [], gr.Slider(minimum=0, maximum=1, value=0, step=1, interactive=False), "",
        )

    sorted_stops, frames, stats = merge_sort_with_steps(stops)
    last = len(frames) - 1
    return (
        explain_result(sorted_stops, stats),
        render_frame(frames[0], 0, len(frames)),
        frames,
        gr.Slider(minimum=0, maximum=last, value=0, step=1, interactive=True),
        ranking_table(sorted_stops),
    )


def show_step(frames, step):
    """Show the frame chosen with the slider."""
    if not frames:
        return ""
    step = int(step)
    return render_frame(frames[step], step, len(frames))


def play(frames, start, speed):
    """Auto-play: yield one frame at a time with a short pause."""
    if not frames:
        yield "", 0
        return
    start = int(start)
    if start >= len(frames) - 1:
        start = 0  # replay from the beginning if already at the end
    for step in range(start, len(frames)):
        yield render_frame(frames[step], step, len(frames)), step
        time.sleep(speed)


# ----------------------------------------------------------------------------
# 5. UI
# ----------------------------------------------------------------------------
INTRO = """
# 🚌 Shuttle Stop Crowd Ranking - Merge Sort Visualizer
**Goal:** find which campus shuttle stop is most crowded so you know where to send an extra shuttle.

**How to use**
1. Enter stops below (one per line as `stop name, crowd count`) **or** click *Generate random stops*.
2. Click **Sort & visualize**.
3. Step through with the slider, or press **Play**.

**How Merge Sort works:** split the list in half again and again until each piece has 1 stop,
then merge pieces back together, always taking the more crowded stop first.
"""

with gr.Blocks(title="Shuttle Stop Merge Sort") as demo:
    gr.Markdown(INTRO)
    frames_state = gr.State([])

    with gr.Row():
        with gr.Column(scale=1):
            stops_in = gr.Textbox(
                label="Stops (one per line: stop name, crowd count)",
                value=SAMPLE_DATA, lines=12,
                info=f"Crowd count must be a whole number >= 0. Max {MAX_STOPS} stops.",
            )
            n_random = gr.Slider(3, MAX_STOPS, value=10, step=1, label="Number of random stops")
            with gr.Row():
                random_btn = gr.Button("🎲 Generate random stops")
                sort_btn = gr.Button("▶ Sort & visualize", variant="primary")
        with gr.Column(scale=2):
            result_md = gr.Markdown()
            gr.HTML(LEGEND_HTML)
            viz = gr.HTML(label="Visualization")
            step_slider = gr.Slider(0, 1, value=0, step=1, label="Step", interactive=False)
            with gr.Row():
                speed = gr.Slider(0.1, 2.0, value=0.6, step=0.1, label="Play speed (seconds per step)")
                play_btn = gr.Button("⏯ Play")
            with gr.Accordion("Final ranking", open=True):
                table_md = gr.Markdown()

    random_btn.click(generate_random_stops, n_random, stops_in)
    sort_btn.click(run_sort, stops_in, [result_md, viz, frames_state, step_slider, table_md])
    step_slider.input(show_step, [frames_state, step_slider], viz)  # user-driven only
    play_btn.click(play, [frames_state, step_slider, speed], [viz, step_slider])

if __name__ == "__main__":
    # Render provides the port through the PORT environment variable.
    demo.launch(server_name="0.0.0.0", server_port=int(os.environ.get("PORT", 7860)))
