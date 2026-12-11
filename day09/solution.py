from pathlib import Path
import time, sys

HERE = Path(__file__).parent 

def read_input(filename="input.txt"):
    """Return the puzzle input as a list of lines (trailing newline stripped)."""
    return (HERE/filename).read_text().strip().splitlines()


def part1(lines):

    # First define what each trace connects to

    connects  = {
        "up":   {'|', 'J', 'L'},
        "down": {'|', '7', 'F'},
        "left": {'-', 'J', '7'},
        "right":{'-', 'L', 'F'}
    }

    opposite = {
        "up":    "down",
        "down":    "up",
        "left": "right",
        "right": "left"
    }

    # separate each character to make a grid
    grid = [
        list(line) for line in lines
    ]

    directions = {
        "up":     (-1,  0), 
        "down":   ( 1,  0), 
        "left":   ( 0, -1), 
        "right":  ( 0,  1)
    }

    # keep track of any changes happening
    change_flag = True

    # stop when there are no changes
    while change_flag:

        # change the flag to False at the start of each round
        change_flag = False

        # iterate over the entire grid
        for row in range(len(grid)):
            for col in range(len(grid[0])):

                # skip obstructions and already known cells
                if grid[row][col] != '.': 
                    continue

                # check the four directions
                # we can determine the trace on the current iff:
                # 1 - There are only two adjacent cells that 
                #     are free or pointing towards this one
                # 2 - There are exactly two adjacent cells
                #     pointing towards us

                connected_sides = []
                free_sides = []

                dirs = []

                for direction, delta in directions.items():
                    dx, dy = delta
                    x, y   = row + dx, col + dy

                    # check if in bounds
                    if x < 0 or y < 0 or x >= len(grid) or y >= len(grid[0]):
                        continue

                    # skip if obstructed
                    if grid[x][y] == '#': continue

                    # get the opposite direction to the one we're checking
                    # because e.g. if we check to the right then that cell
                    # should be pointing left
                    opposite_direction = opposite[direction]

                    # check if free
                    if grid[x][y] == '.':
                        # add to free sides
                        free_sides.append(direction)
                    
                    else:

                        adjacent = grid[x][y]

                        if adjacent in connects[opposite_direction]:
                            # it connects to us
                            connected_sides.append(direction)

                # we gathered all the sides that connect to the current cell

                # if only two, we know which one it is
                if len(connected_sides) == 2:
                    dir1, dir2 = connected_sides
                    grid[row][col] = connects[dir1].intersection(connects[dir2]).pop()
                    change_flag = True

                # if exactly two sides are connected/free
                elif len(connected_sides) + len(free_sides) == 2:
                    connected_sides.extend(free_sides)
                    dir1, dir2 = connected_sides
                    grid[row][col] = connects[dir1].intersection(connects[dir2]).pop()
                    change_flag = True

    # finished determining knowable traces

    timings = {
        '|' :  2,
        '-' :  3,
        'F' :  5,
        '7' :  7,
        'L' : 11,
        'J' : 13
    }

    printing_time = 0

    # time to calculate printing time
    for row in range(len(grid)):
        for col in range(len(grid[0])):
            if grid[row][col] in timings:
                # each row from top adds 1 to factor
                # each col from left adds 1000 to factor
                printing_time += timings[grid[row][col]] * (1 + row + (1000*col))

    return printing_time


def part2(lines):
    # TODO: solve part 2
    return None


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
    lines = read_input(filename)
    run_timed("Part 1", part1, lines)
    run_timed("Part 2", part2, lines)


if __name__ == "__main__":
    main()

