from collections import deque
from pathlib import Path
import time, sys

HERE = Path(__file__).parent 

def read_input(filename="input.txt"):
    """Return the puzzle input as a list of lines (trailing newline stripped)."""
    return (HERE/filename).read_text().strip().splitlines()


# Moving common variables to global context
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

directions = {
    "up":     (-1,  0), 
    "down":   ( 1,  0), 
    "left":   ( 0, -1), 
    "right":  ( 0,  1)
}

timings = {
    '|' :  2,
    '-' :  3,
    'F' :  5,
    '7' :  7,
    'L' : 11,
    'J' : 13
}



def print_grid(grid):
    for row in grid:
        print("".join(row))


def calculate_printing_time(grid):
    global timings

    printing_time = 0

    # time to calculate printing time
    for row in range(len(grid)):
        for col in range(len(grid[0])):
            if grid[row][col] in timings:
                # each row from top adds 1 to factor
                # each col from left adds 1000 to factor
                printing_time += timings[grid[row][col]] * (1 + row + (1000*col))

    return printing_time


def part1(lines):
    global connects, opposite, directions

    # separate each character to make a grid
    grid = [
        list(line) for line in lines
    ]

    # keep track of any changes in the grid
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

    # calculate the time it will take to print the traces
    printing_time = calculate_printing_time(grid)

#    print_grid(grid)

    return printing_time


def part2(lines):
    global connects, opposite, directions

    grid = [list(line) for line in lines]

    # keep track of any changes in the grid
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

                # add one rule for part 2
                # if there is one connected side and two free sides
                # follow the trace and check if we arrive to one of
                # our free sides...
                elif len(connected_sides) == 1 and len(free_sides) == 2:
                    # follow the trace of the connected side
                    trace_dir = directions[connected_sides[0]]
                    trace = row + trace_dir[0], col + trace_dir[1]

                    # keep track of where we came from to not turn back 
                    previous = (row, col)

                    # while there is still more trace to follow
                    while grid[trace[0]][trace[1]] != '.':

                        # check all directions to find the connected side
                        for direction, delta in directions.items():
                            dx, dy = delta

                            if grid[trace[0]][trace[1]] not in connects[direction]:
                                # trace does not go this way
                                continue
                            
                            # pointing in this direction
                            n_x, n_y = trace[0] + dx, trace[1] + dy

                            if (n_x, n_y) == previous:
                                # that's the cell we just came from
                                continue

                            # keep track of current cell before moving to the next
                            previous = trace

                            # if here, this is the direction of the next trace
                            trace = (n_x, n_y)

                    # after following the trace, check if one of the free spaces we had
                    # originally found are at the end of the trace (early loops)
                    delta_0 = directions[free_sides[0]]
                    delta_1 = directions[free_sides[1]]
                    free_space_0 = (row + delta_0[0], col + delta_0[1])
                    free_space_1 = (row + delta_1[0], col + delta_1[1])


                    if free_space_0 == trace:
                        # connect to the second free space
                        connected_sides.append(free_sides[1])
                        dir1, dir2 = connected_sides
                        grid[row][col] = connects[dir1].intersection(connects[dir2]).pop()
                        change_flag = True

                    elif free_space_1 == trace:
                        # connect to the first free space
                        connected_sides.append(free_sides[0])
                        dir1, dir2 = connected_sides
                        grid[row][col] = connects[dir1].intersection(connects[dir2]).pop()
                        change_flag = True
                # finished trace-following case


    # finished determining knowable traces

    # calculate the time it will take to print the traces
    printing_time = calculate_printing_time(grid)

#    print_grid(grid)

    return printing_time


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

