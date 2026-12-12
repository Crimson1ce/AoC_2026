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


def deduce_shapes(grid):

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
    # return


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

    # find the shapes of the traces that cannot be anything else
    deduce_shapes(grid)

    # calculate the time it will take to print the traces
    printing_time = calculate_printing_time(grid)

    return printing_time


def part2(lines):
    global connects, opposite, directions

    grid = [list(line) for line in lines]

    # Just like in part 1, first deduce the knowable shapes
    deduce_shapes(grid)

    # Count how many obstructions in total
#    obstruction_count = sum(sum(1 if cell == '#' else 0 for cell in row) for row in grid)

    # Subtract obstructions from total
#    trace_count = ( len(grid) * len(grid[0]) ) - obstruction_count

    # Count the free cells
    free_count = sum(sum(1 if cell == '.' else 0 for cell in row) for row in grid)



    def is_valid(x, y):
        return x>=0 and y>=0 and x<len(grid) and y<len(grid[0])


    # Custom function that checks if a trace fits in a specific grid space
    def check_fits(shape, row, col):

        for direction, delta in directions.items():

            dx, dy = delta
            x, y   = row + dx, col + dy

            # check if given shape connects to this direction
            if shape in connects[direction]:

                # if it connects to something out of range, then it doesn't fit
                if not is_valid(x, y):
                    print(f"Connects to invalid side")
                    return False

                # check if the neighbor in this direction connects back to here
                # or if it is a free cell
                neighbor = grid[x][y]

                # if connects to obstruction
                if neighbor == '#':
                    print(f"Connects to obstructed side")
                    return False

                # if the neighboring cell does not connect back
                if neighbor != '.' and neighbor not in connects[opposite[direction]]:
                    return False
        
            else:
                # if it doesn't connect, check if this direction
                # connects to us (it shouldn't)
                if is_valid(x, y):
                    neighbor  = grid[x][y]
                    if neighbor in connects[opposite[direction]]:
                        return False

        # passed every test case!
        return True


    visited = set()

    # Find shapes for every trace so that the result is a closed loop
    # Use recursion when more than one option available
    # return True is a suitable arrangement found
    # keep count of how many traces in loop so far
    def find_loop(x, y, count):

        print(f"Checking coordinate {(x, y)}")


        # if count is equal to the free count, then we have filled every cell
#        if count == free_count:
#            return True

        # Two cases:
        #   1. Current cell is already known:  follow the traces
        #   2. Current cell is unknkown ('.'): try options that fit and recurse

        # unknown
        if grid[x][y] == '.':

            print("The coordinate is a free cell!")
            
            # free cell! try every shape that fits

            for shape in timings.keys():
                print("Now trying shape", shape)
                # check if this shape fits
                if not check_fits(shape, x, y):
                    print(f"Shape {shape} didn't fit :(")
                    # doesn't fit, try the next one
                    continue

                print("Trying the shape", shape)
                
                # the shape fits! replace it on the grid
                grid[x][y] = shape
                
                # check if this shape closes the loop
                if count == free_count:
                    return True
                
                print(f"Shape {shape} did not work at {(x, y)}")

                # it doesn't close the loop, keep following the trace
                # do it by making a recursive call on this same cell
                finished = find_loop(x, y, count)

                if finished:
                    # we closed the loop down the line!
                    return True


            # none of the shapes worked, there was a mistake up the line
            # go back to being a free cell and return false after the branch
            grid[x][y] = '.'

        # known
        else:
            # go to the connection not yet in visited set
            # if both in visited set, we closed the loop too early
            # return false

            print("The coordinate is already a known shape!")

            # keeps track of the cells visited on this function call
            path = deque()

            found_next = True

            # follow the trace until we find a free cell
            while grid[x][y] != '.' and found_next:

                print(f"\tAt coordinate {(x, y)}")

                # add to both visited set and the path
                path.append((x, y))
                visited.add((x, y))

                found_next = False

                # check which direction we have to go to
                for direction, delta in directions.items():
                    """
                    print(directions)

                    print(grid[x][y])
                    print(direction, delta)
                    print(opposite[direction])
                    print(connects[opposite[direction]])
                    print()
                    """

                    print("Trying to go", direction)
            
                    # only check sides the current cell is connected to
                    if grid[x][y] not in connects[direction]:
                        print("\tNot connected to that side...")
                        continue

                    next_x, next_y = x + delta[0], y + delta[1]

                    # if direction is invalid, skip it
                    if not is_valid(next_x, next_y):
                        print("Should not print. Connected to edge????")
                        continue

                    # if the direction is already in visited
                    if (next_x, next_y) in visited:
                        # first check if we have finished the loop
#                        if count == free_count:
#                            return True

                        print("Connected to cell that has already been explored!")

                        # otherwise...
                        # it can either be the side we just came from...
                        continue

                    # ...or the side we have to go to next
                    x, y = next_x, next_y
                    found_next = True
                    break

                """
                # No direction to go to from here
                # Check if already done with the loop
                if count == free_count:
                    return True

                # if not, then we return false
                return False
                """
            # being out of the loop means we found a free cell or hit a roadblock

            if found_next:

                # function call with a free cell
                finished = find_loop(x, y, count + 1)

                if finished:
                    # The loop was closed successfully!
                    return True
                else:
                    print(f"Came back to coordinate {(x, y)}")

            # We hit a roadblock down the line, retrace our steps
            while path:
                node = path.pop()
                visited.remove(node)
                print("Traced back from", node)

        return False


    # Find an appropriate coordinate to start from!
    # Needs to be a known shape
    
    x, y = 0, 0
    flag = False
    for i in range(len(grid)):
        for j in range(len(grid[0])):
            print(grid[i][j], "checking if valid")
            if grid[i][j] in timings.keys():
                print("valid!")
                x, y = i, j
                flag = True
                break
        if flag: break

    print(f"Starting at {(x, y)}")

    find_loop(x, y, 0)


    # after closing the loop, calculate the time it will take to print
    printing_time = calculate_printing_time(grid)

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

