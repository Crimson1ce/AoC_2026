from pathlib import Path
import sys

HERE = Path(__file__).parent 

def read_input(filename="input.txt"):
    """Return the puzzle input as a string."""
    return (HERE/filename).read_text().strip()


def part1(instructions):
    """take the instructions for the robot as input and output the total distance traveled"""

    colors = {
            'r' : 6,
            'o' : 7,
            'y' : 8,
            'g' : 9,
            'b' : 10,
            'v' : 11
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
    # TODO: solve part 2
    return None


def main():
    filename = sys.argv[1] if len(sys.argv) > 1 else "input.txt"
    instructions = read_input(filename)
    print("Part 1:", part1(instructions))
    print("Part 2:", part2(instructions))


if __name__ == "__main__":
    main()

