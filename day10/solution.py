from collections import deque
from pathlib import Path
import time, sys

HERE = Path(__file__).parent 

def read_input(filename="input.txt"):
    """Return the puzzle input as a list of lines (trailing newline stripped)."""
    lines = (HERE/filename).read_text().strip().splitlines()

    regions = [[]] 

    for line in lines:
        if line == '':
            # start a new region
            regions.append([])
        else:
            # add row to the current region
            regions[-1].append(line)

    return regions


ROBOT   = '@'
PATH    = '.'
CRYSTAL = '#'
SHELTER = 'S'



def find_shelter(region: list[list[str]], robot: tuple[int, int]):
    """Finds the minimum number of instructions (min distance) 
    from a single robot to its designated shelter using BFS."""

    global ROBOT, PATH, CRYSTAL, SHELTER

    directions = [
            ( 1,  0),   # down
            ( 0,  1),   # right
            (-1,  0),   # up
            ( 0, -1)    # left
            ]

    queue = deque()
    queue.append(robot)

    visited = {robot: 0}

#    def in_range(x, y):
#        return x >= 0 and y >= 0 and x < len(region) and y < len(region[0])


    while queue:

        current = queue.pop()
        curr_x, curr_y  = current
        count = visited[current]

        # iterate over each neighbor of the current space
        for dx, dy in directions:

            # get the corresponding coordinates
            next_x, next_y = curr_x + dx, curr_y + dy

            # if found the shelter, return!
            if region[next_x][next_y] == SHELTER:
                return count + 1

            # check if can go here
            if region[next_x][next_y] == CRYSTAL:
                continue
            
            # last, check if already visited there
            if (next_x, next_y) in visited:
                continue

            # mark as visited and add to queue!
            visited[(next_x, next_y)] = count + 1
            queue.append((next_x, next_y))

    # if here, did not fing shelter : (
    return False



def part1(regions):

    global ROBOT, PATH, CRYSTAL, SHELTER
    
    # Need to find the least number of instructions
    # to get each robot in each region to safety
    # and then multiply the region amounts together

    # basically just bfs right?

    # list to keep the instructions per region
    min_per_region = []


    for region in regions:

        robots = []

        # First find where all the robots @ (hehe)
        for r, row in enumerate(region):
            for c, cell in enumerate(row):
                if cell == ROBOT:
                    robots.append((r, c))

        # After finding the robots, do BFS starting at
        # each robot and record the distance to the shelter

        region_count = 0

        for robot in robots:
            min_instructions = find_shelter(region, robot)

            if min_instructions:
                region_count += min_instructions
            else:
                print("kill everything")

        min_per_region.append(region_count)

    product = 1
    
    for number in min_per_region:
        product *= number

    return product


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
    regions = read_input(filename)
    run_timed("Part 1", part1, regions)
    run_timed("Part 2", part2, regions)


if __name__ == "__main__":
    main()

