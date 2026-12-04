from pathlib import Path
import time, sys

HERE = Path(__file__).parent 

def read_input(filename="input.txt"):
    """Return the puzzle input as a string."""
    return (HERE/filename).read_text().strip()


def part1(instructions):
    """take the instructions for the robot as input and output the total distance traveled"""

    colors = {
            'r' : 0,
            'o' : 1,
            'y' : 2,
            'g' : 3,
            'b' : 4,
            'v' : 5
            }

    current = 'r'  # always start on red
    total_steps = 0

    for next_color in instructions:
        next_pos = colors[next_color]
        curr_pos = colors[current]

        steps = next_pos - curr_pos

        if steps <= 0: steps += 6
        
        total_steps += steps
        current = next_color

    return total_steps


def part2(instructions):
    """Implement a greedy solution to maximize the distance traveled."""

    color_list = 'oygbvr'

    current_color = 'r'
    current_color_id = 5 # r needs to be the last color

    color_freqs = {color : 0 for color in color_list}  # init dictionary
    total_steps = 0

    # count the occurrences of every color instruction
    for color in instructions:
        color_freqs[color] += 1

    while True:
        # we always add the same ones first
        total_steps += 6 * color_freqs[current_color]

        # update current color freq
        color_freqs[current_color] = 0

        # find the next color to go to (go in the reverse color order)
        next_color_id = current_color_id - 1
        while next_color_id >= 0 and color_freqs[color_list[next_color_id]] == 0:
            next_color_id -=1

        # There is no next color to go to
        if next_color_id < 0: break

        # add the steps needed to get to the next color
        steps = next_color_id - current_color_id 
        if steps <= 0: steps += 6
        total_steps += steps

        # update frequency dictionary
        color_freqs[color_list[next_color_id]] -= 1

        # update the current color and its id
        current_color_id = next_color_id
        current_color = color_list[next_color_id]

    return total_steps


def run_timed(label, func, data):
    start = time.perf_counter()
    result = func(data)
    elapsed = time.perf_counter() - start

    if elapsed < 1:
        took = f"{elapsed * 1000:.2f} ms"
    else:
        took = f"{elapsed:.3f} s"

    print(f"{label}: {result} - Took {took}")


def main():
    filename = sys.argv[1] if len(sys.argv) > 1 else "input.txt"
    instructions = read_input(filename)
    run_timed("Part 1", part1, instructions)
    run_timed("Part 2", part2, instructions)


if __name__ == "__main__":
    main()

