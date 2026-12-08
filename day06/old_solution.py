from pathlib import Path
from collections import deque
import time, sys

HERE = Path(__file__).parent 

def read_input(filename="input.txt"):
    """Return the puzzle input as a list of lines (trailing newline stripped)."""
    lines = (HERE/filename).read_text().strip().splitlines()
    connections = (line.split('-') for line in lines)
    return [(int(connection[0]), list(map(int, connection[1].split(',')))) for connection in connections]


def parse_graph(lines):
    edges = dict()

    # parse input into an edge-list graph
    for line in lines:
        first = line[0]

        # initialize edge list
        if first not in edges: edges[first] = list()

        edges[first].extend(line[1])
        
        for second in line[1]:
            # might also need to initialize
            if second not in edges: edges[second] = list()
   
            edges[second].append(first)
    return edges

def part1(lines):

    # treat it like a graph
    edges = parse_graph(lines)
  
    
    # count all the occuring frequencies
    # alternatively, use a list of length 4
    # since there can be no more than 4 
    # connections per node
    freqs = dict()
    for node, edge_list in edges.items():
        freqs[len(edge_list)] = freqs.get(len(edge_list), 0) + 1

    # I tested the input before solving, the given input
    # is a complete grid, no connections are missing
    #
    # IDEA: go along one of the edges until we reach the middle
    # we can get the size of the grid from the edge count
    # after the middle, turn 90 degrees and move to the node
    # that is connected to a node we've seen before (but not
    # explored)
    #
    # start from a corner (a node that has 2 edges) and move along
    # through edge nodes (ones that have 3 edges) until we arrive at the middle
    #
    # keep a set of seen nodes (including both the ones we have explored
    # and any adjacent nodes)
    seen = set()
    visited = set()

    width = 2 + (freqs[3] // 4) # 2 for the corners on a single dimension
                                # and the rest for the edges in between
    
    target = width // 2         # our answer is the number in the middle of the grid

    # get a node with 2 edges to start (corner)
    current = None
    for node, edge_list in edges.items():
        if len(edge_list) == 2:
            current = node
            break


    # found the starting node, now move actross the edge and store what we've seen
    # stop at the middle point
    next_node = None
    for _ in range(target):
        visited.add(current)
        neighbors = edges[current]
        seen.update(neighbors)

        for neigh in neighbors:

            # check if it is new and has 3 edges
            # if so that will be the next node
            if neigh not in visited and len(edges[neigh]) == 3:
                next_node = neigh

        current = next_node

    # at this point, we traveled halfway through the grid
    # we want to turn inwards and take exactly one step

    # to do that, we find the neighbor with 4 edges
    for neighbor in edges[current]:
        if len(edges[neighbor]) == 4:
            next_node = neighbor
            break

    # before advancing to that node, label the adjacent and current
    visited.add(current)
    seen.update(edges[current])

    # advance to that node
    current = next_node

    # custom function to count how many seen neighbors a node has
    def count_seen_neighbors(number):
        total = 0
        for neighbor in edges[number]:
            # the neighbor we're coming from shouldn't count towards the total
            if neighbor in seen or neighbor in visited:
                total += 1
        return total

    for _ in range(target - 1): # -1 to discount the previous step
        # add it to visited and the neighbors of the node to seen
        visited.add(current)
        seen.update(edges[current])

        # find the next node
        # it should have exactly 1 seen neighbors (the one we just came from)
        for neigh in edges[current]:

            if neigh not in visited and count_seen_neighbors(neigh) == 1:
                next_node = neigh
                break
        else:
            print("Problem! No suitable next node found!")

        # once the next node has been found, advance
        current = next_node

    # the answer should be the current node
    return current


def part2(lines):
    # Need to untangle the grid
    # light 1 is at 47, 30  (x, y)
    # light 2 is at 29, 59
    # light 3 is at 56, 35

    # looks roughly like this:
    """
    y
    |       NOT TO SCALE
    .........................................
    .........................................
    .................2.......................
    .........................................
    .........................................
    .........................................
    ................................3........
    .........................................
    ........................1................
    .........................................
    .........................................
    .........................................
    .........................................
    .........................................
    .........................................  -> x
    """

    # can start with a breadth first search
    # from two of the nodes to the remaining one
    # e.g.: do bfs from 2->1 and 3->1
    # each search will arrive at the target
    # from two sides at the same time
    # (above and one of the sides)

    # I just need to store which sides those are
    # the one that they both arrive to is UP (positive y direction)
    # the remaining one that 2 arrives from is
    # LEFT (negative x direction), while from 3 it arrives from
    # the RIGHT (positive x direction). The remaining edge of 
    # node 1 is the DOWN direction


    graph = parse_graph(lines)

    def bfs(start, target):
        """returns the two edges from which we reach the target first"""

        dq = deque()
        seen = set()

        dq.append(start)

        found_first_flag = False
        first_neighbor = None

        while len(dq) > 0:

            current = dq.popleft()

            if current in seen:
                continue

            seen.add(current)

            # check every neighbor for the target
            for neighbor in graph[current]:
                # if neighbor in seen: continue 

                if neighbor == target:
                    if found_first_flag == True:
                        return first_neighbor, current

                    found_first_flag = True
                    first_neighbor = current
                else:
                    # add the neighbors to the queue
                    dq.append(neighbor)
        return None

#    UP, DOWN, LEFT, RIGHT = 0, 0, 0, 0

    from_2 = bfs(2, 1)
    from_3 = bfs(3, 1)

    for neighbor in from_2:
        if neighbor in from_3:
            up_from_1 = neighbor
        else:
            left_from_1 = neighbor
    for neighbor in from_3:
        if neighbor != up_from_1:
            right_from_1 = neighbor
    for neighbor in graph[1]:
        if neighbor not in (left_from_1, up_from_1, right_from_1):
            down_from_1 = neighbor

    # got the directions of the four edges connected to 1

    # should keep a dictionary of coordinates we already know
    coords = {
#            3: (56, 35),
#            2: (29, 59),
            1: (47, 30)
            }

    # also add the recently discovered neighbors of 1 to the coords map
#    coords[up_from_1]    = (47, 30 + 1)
#    coords[down_from_1]  = (47, 30 - 1)
#    coords[left_from_1]  = (47 - 1, 30)
#    coords[right_from_1] = (47 + 1, 30)

    directions = {
            "up":       ( 0,  1),   # up
            "right":    ( 1,  0),   # right
            "down":     ( 0, -1),   # down
            "left":     (-1,  0)    # left
            }

    # maybe keep a grid? idk
    # I could probably get away with a 100x100 matrix
    grid = [[0 for _ in range(100)] for _ in range(100)]

    # initialize the first 3
    grid[47][30] = 1
    grid[29][59] = 2
    grid[56][35] = 3

    grid[47][30 + 1] = up_from_1
    grid[47][30 - 1] = down_from_1
    grid[47 + 1][30] = right_from_1
    grid[47 - 1][30] = left_from_1


    # custom function that gets the current coordinates from a list of neighbors and a direction
    # this method assumed the negihbors have been visited and their coords recorded
    def get_coords_from_neighbors(neighbors, direction):

        # trivial case (3 or 4 neighbors)
        if len(neighbors) > 2:
            
            # check for matching columns or rows
            for i in range(3):
                first  = coords[neighbors[i]]
                second = neighbors[(i + 1) % 3]
                
                if first[0] == second[0]:   # same x position, vertically aligned
                    return (first[0], (first[1] + second[1]) // 2)
                if first[1] == second[1]:   # same y position, horizontally aligned
                    return ((first[0] + second[0]) // 2, first[1])

        
        dx, dy = directions.get(direction, 'up')

        # case with 2 neighbors (usually the two neighbors are diagonal but idk if it's certain)
        if len(neighbors) == 2:
            first  = coords[neighbors[0]]   # extract coordinate points
            second = coords[neighbors[1]]

            if first[0] == second[0]:   # same x position, vertically aligned
                return (first[0], (first[1] + second[1]) // 2)
            if first[1] == second[1]:   # same y position, horizontally aligned
                return ((first[0] + second[0]) // 2, first[1])

            # if they are diagonal, use the direciton
            # it should be a string like 'up'

            # if adding the directions to one of them result in matching the other,
            # then that is our answer
            f_new_x =  first[0] + dx
            f_new_y =  first[1] + dy
            s_new_x = second[0] + dx
            s_new_y = second[1] + dy

            # try moving the first
            if f_new_x == second[0] or f_new_y == second[1]:
                return (f_new_x, f_new_y)
            # and also the second
            elif s_new_x == first[0] or s_new_y == first[1]:
                return (s_new_x, s_new_y)

        # last case: only one neighbor
        # simply return the provided coordinates shifted in the provided direction
        old = coords[neighbors[0]]
        return (old[0] + dx, old[0] + dy)


    # define custom traversal function that keeps direciton data
    def directional_bsf(target):

        # my idea is that, when we go to a new node, check
        # how many of its neighbors we already know
        # with 3 or 4 neighbors is trivially easy to determine
        # the current node's coords
        # but with 2 or 1 we need to take direction into account
        # (logic is in the method get_coords_from_neighbors)

        direction_queue = deque()
        coords_queue = deque()
        node_queue = deque()

        # start (node 1) is already in the dictionary, so we add
        # its neighbors before starting the loop
        # do it manually
        for label, delta in directions.items():
            # starting point is x = 47, y = 30

            x = 47 + delta[0]
            y = 30 + delta[1]

            node = grid[x][y]
            next_coords = get_coords_from_neighbors(list(known for known in graph[node] if known in coords), label)
            coords[node] = next_coords

#            print(f"adding {node} to the queue")

            # add them to the queues
            direction_queue.append(label)
            node_queue.append(node)
#            coords_queue.append(?)

            # In theory I would add the grid coords here but they were already added
        
#        print(f"1's neighbors:", graph[1])
        # bfs loop
        while len(node_queue) > 0:

            current_node = node_queue.popleft()
            direction = direction_queue.popleft()
#            current_coords = coords_queue.popleft()
#            print(f"popped node", current_node)

#            current_coords = get_coords_from_neighbor(current_node, direction)
#            coords[current_coords] = tuple(current_coords)

            # iterate over its neighbors
            for neigh in graph[current_node]:
                # skip any that we've already seen
                if neigh in coords: continue

#                print(f"\tNow dealing with node", neigh)
#                print(graph[neigh])

                # only pass a list of known neighbors to the function (neighbors in coords dictionary)
                # list(known for known in graph[node] if known in coords)
                next_coords = get_coords_from_neighbors(list(known for known in graph[neigh] if known in coords), direction)

                ###################################
                #####    PROBLEM SOLUTION!    #####
                ###################################

                if neigh == target:
                    return next_coords

                # add to coords (visited)
                coords[neigh] = next_coords

                # add to grid
                grid[next_coords[0]][next_coords[1]] = neigh

                # add this neighbor to the queue
                # include the direction (will only be used when
                # there is only one previously explored neighbor)
                node_queue.append(neigh)
                direction_queue.append(direction)

#                for neighs_neigh in graph[neigh]:
#                    node_queue.append(neighs_neigh)
#                    direction_queue.append(direction)

        # while loop ends - queue is empty
        # end of the method, returns none if nothing found

    return directional_bsf(2026)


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

