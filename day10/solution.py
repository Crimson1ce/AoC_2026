from heapq import heappush, heappop
from collections import deque
from pathlib import Path
import time
import sys

HERE = Path(__file__).parent


def read_input(filename="input.txt"):
    """Return the puzzle input as a list of lines (newline stripped)."""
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


directions = [
    ( 1,  0),   # down
    ( 0,  1),   # right
    (-1,  0),   # up
    ( 0, -1)    # left
]


def find_shelter(region: list[list[str]], robot: tuple[int, int]):
    """Finds the minimum number of instructions (min distance) 
    from a single robot to its designated shelter using BFS."""

    global ROBOT, PATH, CRYSTAL, SHELTER, directions

    queue = deque()
    queue.append(robot)

    visited = {robot: 0}

    while queue:
        current = queue.popleft()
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

    # if here, did not find shelter : (
    return False



def locate_robots(region: list[list[str]]):
    robots = []
    for r, row in enumerate(region):
        for c, cell in enumerate(row):
            if cell == ROBOT:
                robots.append((r, c))
    return robots


def part1(regions):

    global ROBOT, PATH, CRYSTAL, SHELTER
    
    # Need to find the least number of instructions
    # to get each robot in each region to safety
    # and then multiply the region amounts together

    # basically just bfs right?

    # list to keep the instructions per region
    min_per_region = []


    for region in regions:

        # First find where all the robots @ (hehe)
        robots = locate_robots(region)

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


def locate_shelters(region: list[list[str]]):
    shelters = []
    for r, row in enumerate(region):
        for c, cell in enumerate(row):
            if cell == SHELTER:
                shelters.append((r, c))
    return shelters


def record_distance_to_shelters(region, shelters):
    """This method performs BFS from each shelter in a region
       and records the minimum distance of every cell to the
       nearest shelter."""

    global directions

    # keep a dictionary with those distances
    distance_to_shelter = dict()

    # technically could also use a grid of the same
    # size as the region instead of a dictionary,
    # but crystals might account for over 50% of all
    # of the region

    for shelter in shelters:
        # first add the shelter to the dicitonary
        # in the form of (x, y)
        distance_to_shelter[shelter] = 0

        # start the queue for bfs and add shelter
        queue = deque()
        queue.append(shelter)

        while queue:

            current = queue.popleft()
            curr_x, curr_y  = current
            distance = distance_to_shelter[current]

            # iterate over each neighbor of the current space
            for dx, dy in directions:

                # get the corresponding coordinates
                next_x, next_y = curr_x + dx, curr_y + dy

                # unlike before, don't stop if we
                # find the robot: need to map the
                # alternative routes available

                # check if can go here
                if region[next_x][next_y] == CRYSTAL:
                    continue
                
                # check if already visited there
                if (next_x, next_y) in distance_to_shelter:
                    continue

                # mark as visited and add to queue!
                distance_to_shelter[(next_x, next_y)] = distance + 1
                queue.append((next_x, next_y))

    # if here, we have finished mapping the whole region
    return distance_to_shelter


def broadcast_search(region, robots, shelters, distances):
    """Will perform A* on the search space and find the sequence
       with least instructions to get the robots to safety."""

    global directions, CRYSTAL
    
    # how does A* go again?
    # kinda like DIJKSTRA'S but uses distance + heuristic to move around
    
    # number every open cell
    cells = [(r, c) for r, row in enumerate(region)
                    for c, ch in enumerate(row) if ch != CRYSTAL]
    index = {pos: i for i, pos in enumerate(cells)}
    N = len(cells)

    # move[i][d] = where a robot in cell i ends up after direction d
    move = []
    for (r, c) in cells:
        row = []
        for dr, dc in directions:
            # .get(..., default): if it's a wall, stay in the same cell
            row.append(index.get((r + dr, c + dc), index[(r, c)]))
            # using append means the directions will use indices 0-3 in the same order they appear
        move.append(row)

    # distance to shelter, looked up by cell number
    dist = [distances[pos] for pos in cells]

    R = len(robots)

    # encoder and decoder functions for converting the current positions of
    # all the robots (indices) into a single number (state)
    def encode(idxs):
        state = 0
        for i in idxs:
            state = state * N + i
        return state

    def decode(state):
        idxs = [0] * R
        for k in range(R - 1, -1, -1):
            state, idxs[k] = divmod(state, N)
        return idxs

    # keep track of visited nodes
    # I still need to figure out what exactly will go in visited
    # I think a dictionary makes sense to keep track of how many
    # steps we've taken (we don't actually need to recreate the 
    # path)
    visited = dict()

    # the keys of visited should NOW be a single number: the state
    # the state is unique for a specific combination of robot positions
    # and can be obtained from the list of indices using the function 'encode'

    # have a queue for exploration
    # need a priority queue, use a heap
    heap = []  # list that will be used as heap

    # add the first node (starting positions for all robots)
    start = encode(index[tuple(robot_coords)] for robot_coords in robots)
    heappush(heap, (0, 0, start))   # priority, cost, node

    # we also need to keep track of total cost to get to the current node
    # that's why heuristic should never overestimate! there is no node relaxation
    visited[start] = 0  # already here so cost is 0

    while heap:

        # first returned argument is the priority
        _, count, state = heappop(heap)

        # before, third argument was robot_positions
        # now, it is state, and we can get robot positions using 'decode'
        # don't decode until after the check, though

        # check if this count is still the best in the dictionary
        # if a lower number is found, means we found a cheaper
        # path later on, and this one is obsolete
        if count > visited[state]:
            continue

        # current is the list of robot indices
        current = decode(state)

        # go to every available combination from here
        for d in range(len(directions)):        # each direction is (dx, dy)
    
            # get the resulting index of moving in this direction
            # for every robot
            moved = [move[i][d] for i in current]

            # use those indices to get the next state
            nxt_state = encode(moved)

            # check if this combination was already explored
            # and if it was, check if we already have a better
            # path, and if so, ignore this one
            if nxt_state in visited and visited[nxt_state] <= count + 1:
                continue

            # it hasn't been explored (or better than before), so save it
            visited[nxt_state] = count + 1

            # also add it to priority queue based on
            # the distance traveled to it (count + 1)
            # plus the heuristic (max dist to shelter)
            # p.s. dist is distances but using indices
            heuristic = max(dist[i] for i in moved)

            # if all the robots are in the shelters
            if heuristic == 0:
                return count + 1

            #               priority               cost       node
            heappush(heap, (count + 1 + heuristic, count + 1, nxt_state))

    # loop finished, did not find goal state :(
    return False


def part2(regions):
    """I knew part 2 was gonna be this :,)"""

    global ROBOT, PATH, CRYSTAL, SHELTER

    min_per_region = []


    # got some insight from reddit to try A*
    # a little unsure of how to do it but it's fine


    # A* needs a heuristic: estimate of the distance
    # to the goal. It's IMPORTANT that the heuristic
    # never overestimates the distance to goal, only
    # underestimates or perfectly estimates

    # IDEA: use BFS like in part 1 but start from the
    # shelters instead... keep the distance to each
    # cell, that is the shortest distance possible to
    # each shelter. For A*, we need an estimate of
    # the distance (# of steps needed to get ALL robots
    # to safety) which is at least as many as any one
    # of the distances from the robots to their shelter
    # so just use the MAX of those shelter distances

    # list to keep the instructions per region
    min_per_region = []

    for region in regions:

        # First find where all the robots @ (hehe)
        robots = locate_robots(region)
        
        # This time we also need to find the shelters
        shelters = locate_shelters(region)

        # After finding the robots, do BFS starting at
        # each shelter and record the distance to every coordinate
        distances = record_distance_to_shelters(region, shelters)


        min_instructions = broadcast_search(region, robots, shelters, distances)

        min_per_region.append(min_instructions)

    product = 1
    
    for number in min_per_region:
        product *= number

    return product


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

