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
    .......(2026)............................
    ........................1................
    .........................................
    .........................................
    .........................................
    .........................................
    .........................................
    .........................................  -> x
    """

    # my first attempt did not work... ideas?
    # I checked reddit and kinda have an idea
    # of how others did it...
    # I could still do a bfs but this time from
    # a corner until I find all 4 of the relevant
    # points (1, 2, 3, and 2026) which will tell
    # me their Manhattan distance
    # OR
    # start from a corner and advance along the edge
    # when getting to the other corner, make a u-turn
    # and go in the opposite direction
    # do this with 2 stacks that keep switching
    # in the end make sure the coordinates
    # for the 3 given points all align with what we
    # recorded, and if not then filter and remake the
    # mapping

    graph = parse_graph(lines)

    # find a corner to start from (a node with only 2 connections)
    for node, edge_list in graph.items():
        if len(edge_list) == 2:
            current_node = node
    
    # 'current_node' is the starting corner

    # to store nodes we've already visited and their local coordinates
    local_coords = dict()

    stack_forward  = deque()
    stack_backward = deque()


    def is_corner(node):
        return len(graph[node]) == 2

    def is_edge(node):
        return len(graph[node]) == 3

    x, y = 0, 0

    local_coords[current_node] = (x, y)

    next_node = None

    # need to do an initial pass first
    while True:

        next_node = None

        # go to the one that is an edge
        for adjacent in graph[current_node]:
            
            # don't go to any previously visited nodes
            if adjacent in local_coords: continue

            if (is_edge(adjacent) or is_corner(adjacent)) and next_node is None:
                next_node = adjacent
            else:
                # add to stack to reach it later
                stack_backward.append(adjacent)

        current_node = next_node
        
        # update x
        x += 1

        # add this one to the coordinate dictionary
        local_coords[current_node] = (x, y)

        # find a corner? break
        if is_corner(current_node):
            break
    
    # end of first pass (while loop)
    # add the corner's neighbor to the stack
    for neighbor in graph[current_node]:
        if neighbor in local_coords: continue
        stack_backward.append(neighbor)

    # update y value
    y += 1

    # set x direction
    x_dir = -1
        

#    print(len(stack_backward))

    stack_forward, stack_backward = stack_backward, stack_forward

    def count_visited_neighbors(node):
        total = 0
        for neighbor in graph[node]:
            if neighbor in local_coords:
                total += 1
        return total

    # then start the repeating loop
    while stack_forward:

        # get next node to visit
        current_node = stack_forward.pop()

        # decide next node, should be connected to one visited node
        # important that the current node isn't yet added to the dictionary
        for neighbor in graph[current_node]:

            # skip any we've already visited
            if neighbor in local_coords: continue

            visited_neighbor_count = count_visited_neighbors(neighbor)

            if visited_neighbor_count == 1:     # this is our next node
                next_node = neighbor
            else:                               # this is added to the stack
                stack_backward.append(neighbor)

        # add current to visited only after deciding next and adding to the stack
        local_coords[current_node] = (x, y)
        current_node = next_node

        x += x_dir

        if not stack_forward:   # check if empty
            # line is finished

            # move to the next line
            y += 1

            # take one step back (don't move off the grid)
            x -= x_dir

            # turn around (step in the opposite direction)
            x_dir *= -1

            # swap stacks
            stack_forward, stack_backward = stack_backward, stack_forward

    # when the loop ends, we will have a relative position of every single node
    # check the alignment

    print(local_coords[2026])
    print(local_coords[1])
    print(local_coords[2])
    print(local_coords[3])

    # point 1 is at (47, 30)
    # point 2 is at (29, 59)
    # point 3 is at (56, 35)

    dif_12_x = 47 - 29  #  18
    dif_13_x = 47 - 56  #  -9
    dif_23_y = 59 - 35  #  24
    dif_12_y = 30 - 59  # -29

#    print(dif_12_x)

    # if x directions not aligned...
    if abs(local_coords[1][0] - local_coords[2][0]) != abs(dif_12_x):
        # if the absolute values do not match, then the dimensions are swapped
        # change x for y and vice versa
        local_coords = {key : (value[1], value[0]) for key, value in local_coords.items()}
        dif_12_x, dif_12_y = dif_12_y, dif_12_x

    print()
    print(local_coords[2026])
    print(local_coords[1])
    print(local_coords[2])
    print(local_coords[3])

    # now the absolute values should align
    # check if a flip is needed (signs should match)
    if local_coords[1][0] - local_coords[2][0] != dif_12_x:
        # signs do not match on the x axis
        local_coords = {key : (-value[0], value[1]) for key, value in local_coords.items()}

    # also need to check if we have to flip the other axis
    if local_coords[1][1] - local_coords[2][1] != dif_12_y:
        # signs do not match on the x axis
        local_coords = {key : (value[0], -value[1]) for key, value in local_coords.items()}

    # the answer will be the local coordinates of 2026 translated to match the other points
    x_translation = 47 - local_coords[1][0]
    y_translation = 30 - local_coords[1][1]
    return local_coords[2026][0] + x_translation, local_coords[2026][1] + y_translation 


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

