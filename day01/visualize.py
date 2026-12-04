"""
Advent of Code 2026 - Day 1 visualization (Part 1).

Animates the stream of ids being counted, as a "bar chart race" of the most
frequent ids. The current top 3 are highlighted gold / silver / bronze and the
running product (the Part 1 answer) is shown as it changes.

Usage:
    python visualize.py                     # uses input.txt next to this file
    python visualize.py --input my.txt      # use another input file
    python visualize.py --demo              # random demo input (no input.txt needed)
    python visualize.py --out day01.mp4     # .gif or .mp4 (mp4 needs ffmpeg)

Requires: matplotlib, pillow   (pip install matplotlib pillow)
"""

import argparse
import random
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation, PillowWriter, FFMpegWriter

HERE = Path(__file__).parent

# --- style -----------------------------------------------------------------
BG, FG, MUTED = "#0f0f23", "#cccccc", "#3a3a5a"     # AoC-ish dark palette
PODIUM = ["#ffd700", "#c0c0c0", "#cd7f32"]           # gold, silver, bronze
SHOW_N = 12                                          # bars shown on screen


# --- 1. data ---------------------------------------------------------------
def load_ids(path):
    return list(map(int, Path(path).read_text().strip().splitlines()))


def demo_ids(n=3000, seed=1):
    """Fake input with a few 'popular' ids so the race is interesting."""
    rng = random.Random(seed)
    pool = list(range(10, 99))
    weights = [rng.paretovariate(1.2) for _ in pool]
    return rng.choices(pool, weights=weights, k=n)


# --- 2. trace: run the algorithm and record snapshots ----------------------
def trace(ids, n_frames):
    """Replay Part 1 step by step, saving the state every few steps.

    Keeping this separate from the drawing code is the main trick:
    the solver produces a list of plain-data snapshots, and the renderer
    just draws them. Any day can follow the same pattern.
    """
    freqs = {}
    snapshots = []
    step = max(1, len(ids) // n_frames)
    for n, i in enumerate(ids, start=1):
        freqs[i] = freqs.get(i, 0) + 1
        if n % step == 0 or n == len(ids):
            top = sorted(freqs.items(), key=lambda kv: -kv[1])[:SHOW_N]
            snapshots.append({"n": n, "current": i, "top": top})
    return snapshots


# --- 3. render -------------------------------------------------------------
def render(snapshots, total, out, fps, hold_seconds=2):
    fig, ax = plt.subplots(figsize=(8, 4.5), dpi=100)
    fig.patch.set_facecolor(BG)

    # repeat the last frame so viewers can read the answer
    frames = snapshots + [snapshots[-1]] * int(fps * hold_seconds)

    def draw(snap):
        ax.clear()
        ax.set_facecolor(BG)
        top = snap["top"]
        labels = [str(k) for k, _ in top][::-1]
        counts = [v for _, v in top][::-1]
        colors = [MUTED] * len(top)
        for rank in range(min(3, len(top))):
            colors[-1 - rank] = PODIUM[rank]

        bars = ax.barh(labels, counts, color=colors)
        for bar, c in zip(bars, counts):
            ax.text(bar.get_width(), bar.get_y() + bar.get_height() / 2,
                    f" {c}", va="center", color=FG, fontsize=9)

        product = 1
        for k, _ in top[:3]:
            product *= k

        ax.set_title(f"Day 1, Part 1  |  {snap['n']:,} / {total:,} ids read",
                     color=FG, fontsize=13, loc="left", fontfamily="monospace")
        ax.text(0.99, 0.04, f"top-3 product = {product:,}",
                transform=ax.transAxes, ha="right", color=PODIUM[0],
                fontsize=12, fontfamily="monospace")
        ax.set_xlabel("times seen", color=FG)
        ax.tick_params(colors=FG)
        ax.set_xlim(0, max(counts) * 1.12)
        for side in ax.spines.values():
            side.set_visible(False)
        fig.tight_layout()

    anim = FuncAnimation(fig, draw, frames=frames, interval=1000 / fps)
    writer = FFMpegWriter(fps=fps) if out.suffix == ".mp4" else PillowWriter(fps=fps)
    anim.save(out, writer=writer)
    plt.close(fig)
    print(f"Saved {out}")


def main():
    p = argparse.ArgumentParser(description=__doc__,
                                formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--input", default=HERE / "input.txt")
    p.add_argument("--demo", action="store_true", help="use random demo input")
    p.add_argument("--out", default=HERE / "day01.gif", type=Path)
    p.add_argument("--frames", type=int, default=120)
    p.add_argument("--fps", type=int, default=20)
    args = p.parse_args()

    ids = demo_ids() if args.demo else load_ids(args.input)
    snapshots = trace(ids, args.frames)
    render(snapshots, len(ids), args.out, args.fps)


if __name__ == "__main__":
    main()
