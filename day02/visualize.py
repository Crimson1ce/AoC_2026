"""
Advent of Code 2026 - Day 2 visualization (Part 1 and Part 2).

The robot walks clockwise around a six-colour wheel (r o y g b v). Each
instruction names the next colour to stop on; landing on the colour you are
already on costs a full lap (6 steps).

  * Part 1 follows the instructions in the order given.
  * Part 2 replays the same instructions in the greedy order from solution.py:
    every repeat of the current colour first (a full lap each), then one step
    backwards on the wheel (5 steps), so every single move wraps.

By default both run side by side, advancing one instruction at a time in lock
step, with a shared "distance so far" chart underneath. The inner wedges show
how many instructions of each colour are still waiting to be executed.

Usage:
    python visualize.py                     # uses input.txt next to this file
    python visualize.py --input my.txt      # use another input file
    python visualize.py --demo              # random demo input (no input.txt needed)
    python visualize.py --part 1            # only one part (1, 2 or both)
    python visualize.py --out day02.mp4     # .gif or .mp4 (mp4 needs ffmpeg)

Requires: matplotlib, pillow   (pip install matplotlib pillow)
"""

import argparse
import math
import random
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation, PillowWriter, FFMpegWriter
from matplotlib.patches import Wedge, Circle

from solution import part1, part2

HERE = Path(__file__).parent

# --- style -----------------------------------------------------------------
BG, FG, MUTED = "#0f0f23", "#cccccc", "#3a3a5a"     # same palette as day 1
WHEEL = "roygbv"                                     # clockwise, r at the top
NAMES = dict(r="red", o="orange", y="yellow", g="green", b="blue", v="violet")
HUE = dict(r="#ff5c5c", o="#ff9f43", y="#ffd84d",
           g="#5ad16b", b="#4d8dff", v="#b06cff")
LINE = {1: "#7fb3ff", 2: "#ffd700"}                  # part 1 / part 2 lines
POS = {c: i for i, c in enumerate(WHEEL)}


# --- 1. data ---------------------------------------------------------------
def load_instructions(path):
    return "".join(Path(path).read_text().split())


def demo_instructions(n=400, seed=2):
    rng = random.Random(seed)
    return "".join(rng.choices(WHEEL, weights=[3, 2, 2, 1, 2, 3], k=n))


def greedy_order(instructions):
    """The order Part 2's greedy walk visits things in: r, v, b, g, y, o.

    (Same answer as solution.part2, but as an explicit sequence so it can be
    replayed step by step.)
    """
    return "".join(sorted(instructions, key=lambda c: (-POS[c]) % 6))


# --- 2. trace: run the walk and record plain-data state ---------------------
def trace(seq):
    """Per instruction: where the move starts, how far it goes, running total,
    and how many of each colour are still waiting afterwards."""
    remaining = {c: seq.count(c) for c in WHEEL}
    pos, total = 0, 0
    starts, dists, totals, rem = [], [], [0], [dict(remaining)]
    for c in seq:
        d = (POS[c] - pos) % 6 or 6
        starts.append(pos)
        dists.append(d)
        total += d
        totals.append(total)
        remaining[c] -= 1
        rem.append(dict(remaining))
        pos = POS[c]
    return dict(seq=seq, starts=starts, dists=dists, totals=totals, rem=rem,
                counts={c: seq.count(c) for c in WHEEL})


def state_at(tr, t):
    """Interpolated state after t (float) instructions."""
    n = len(tr["seq"])
    i = min(int(t), n)
    if i >= n:
        return dict(i=n, wheel_pos=POS[tr["seq"][-1]] if n else 0,
                    dist=tr["totals"][-1], target=None, rem=tr["rem"][-1])
    u = t - i
    return dict(i=i,
                wheel_pos=tr["starts"][i] + u * tr["dists"][i],
                dist=tr["totals"][i] + u * tr["dists"][i],
                target=tr["seq"][i], rem=tr["rem"][i])


# --- 3. render -------------------------------------------------------------
def angle(p):
    """Wheel position (0..6, fractional ok) -> degrees, clockwise from top."""
    return 90 - p * 60


def draw_wheel(ax, tr, st, title, line_color):
    ax.clear()
    ax.set_facecolor(BG)
    ax.set_aspect("equal")
    ax.set_xlim(-1.35, 1.35)
    ax.set_ylim(-1.35, 1.35)
    ax.axis("off")

    biggest = max(tr["counts"].values()) or 1
    for c in WHEEL:
        a = angle(POS[c])
        lit = c == st["target"]
        # outer ring: the wheel itself
        ax.add_patch(Wedge((0, 0), 1.0, a - 29, a + 29, width=0.22,
                           color=HUE[c], alpha=1.0 if lit else 0.45,
                           ec=FG if lit else BG, lw=2 if lit else 0))
        # inner wedge: how many of this colour are still waiting
        r = 0.25 + 0.5 * st["rem"][c] / biggest
        if st["rem"][c]:
            ax.add_patch(Wedge((0, 0), r, a - 27, a + 27, width=r - 0.22,
                               color=HUE[c], alpha=0.35))
        lx, ly = 1.2 * math.cos(math.radians(a)), 1.2 * math.sin(math.radians(a))
        ax.text(lx, ly, f"{c}\n{st['rem'][c]}", ha="center", va="center",
                color=FG, fontsize=8, fontfamily="monospace")

    # the robot
    a = math.radians(angle(st["wheel_pos"]))
    ax.add_patch(Circle((0.89 * math.cos(a), 0.89 * math.sin(a)), 0.075,
                        color="white", ec=BG, lw=2, zorder=5))

    ax.add_patch(Circle((0, 0), 0.2, color=BG, zorder=4))
    ax.text(0, 0.03, f"{int(st['dist']):,}", ha="center", va="center",
            color=line_color, fontsize=12, fontweight="bold",
            fontfamily="monospace", zorder=6)
    ax.text(0, -0.1, "steps", ha="center", va="center", color=FG,
            fontsize=7, fontfamily="monospace", zorder=6)
    ax.set_title(title, color=FG, fontsize=11, fontfamily="monospace")


def render(traces, out, n_frames, fps, hold_seconds=2):
    """traces: {part_number: trace}"""
    parts = sorted(traces)
    n = len(traces[parts[0]]["seq"])
    fig = plt.figure(figsize=(4.6 * len(parts) + 0.6, 7), dpi=100)
    fig.patch.set_facecolor(BG)
    gs = fig.add_gridspec(2, len(parts), height_ratios=[3, 1.4], hspace=0.25)
    wheel_axes = {p: fig.add_subplot(gs[0, k]) for k, p in enumerate(parts)}
    line_ax = fig.add_subplot(gs[1, :])

    times = [n * f / n_frames for f in range(n_frames + 1)]
    times += [n] * int(fps * hold_seconds)       # hold on the answer
    ymax = max(tr["totals"][-1] for tr in traces.values()) or 1
    subtitle = {1: "Part 1: input order", 2: "Part 2: greedy order"}

    def draw(t):
        for p in parts:
            st = state_at(traces[p], t)
            draw_wheel(wheel_axes[p], traces[p], st, subtitle[p], LINE[p])

        ax = line_ax
        ax.clear()
        ax.set_facecolor(BG)
        i = min(int(t), n)
        for p in parts:
            tot = traces[p]["totals"]
            ax.plot(range(i + 1), tot[:i + 1], color=LINE[p], lw=2)
            ax.text(i, tot[i], f" {tot[i]:,}", color=FG, fontsize=8,
                    va="center", fontfamily="monospace")
            ax.plot([], [], color=LINE[p], lw=2, label=f"Part {p}")
        ax.set_xlim(0, max(n, 1) * 1.08)
        ax.set_ylim(0, ymax * 1.08)
        ax.set_xlabel("instructions executed", color=FG, fontsize=9)
        ax.set_ylabel("distance", color=FG, fontsize=9)
        ax.tick_params(colors=FG, labelsize=8)
        ax.grid(color=MUTED, lw=0.5, alpha=0.6)
        for side in ax.spines.values():
            side.set_visible(False)
        if len(parts) > 1:
            ax.legend(loc="upper left", frameon=False, labelcolor=FG, fontsize=8)

        fig.suptitle(f"Day 2  |  {i:,} / {n:,} instructions", color=FG,
                     fontsize=13, fontfamily="monospace", x=0.02, ha="left")

    anim = FuncAnimation(fig, draw, frames=times, interval=1000 / fps)
    writer = FFMpegWriter(fps=fps) if out.suffix == ".mp4" else PillowWriter(fps=fps)
    anim.save(out, writer=writer)
    plt.close(fig)
    print(f"Saved {out}")


def main():
    p = argparse.ArgumentParser(description=__doc__,
                                formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--input", default=HERE / "input.txt")
    p.add_argument("--demo", action="store_true", help="use random demo input")
    p.add_argument("--part", choices=["1", "2", "both"], default="both")
    p.add_argument("--out", default=HERE / "day02.gif", type=Path)
    p.add_argument("--frames", type=int, default=240)
    p.add_argument("--fps", type=int, default=24)
    args = p.parse_args()

    instructions = demo_instructions() if args.demo else load_instructions(args.input)

    traces = {}
    if args.part in ("1", "both"):
        traces[1] = trace(instructions)
        assert traces[1]["totals"][-1] == part1(instructions)
    if args.part in ("2", "both"):
        traces[2] = trace(greedy_order(instructions))
        assert traces[2]["totals"][-1] == part2(instructions)

    render(traces, args.out, args.frames, args.fps)


if __name__ == "__main__":
    main()
