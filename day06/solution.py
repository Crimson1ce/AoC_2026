from pathlib import Path
import time, sys

HERE = Path(__file__).parent 

def read_input(filename="input.txt"):
    """Return the puzzle input as a list of lines (trailing newline stripped)."""
    lines = (HERE/filename).read_text().strip().splitlines()
    connections = (line.split('-') for line in lines)
    return [(int(connection[0]), list(map(int, connection[1].split(',')))) for connection in connections]


def part1(lines):
    # treat it like a graph
    edges = dict()

    # before solving I just wanna count the edges
    for line in lines:
        first = line[0]

        # initialize edge list
        if first not in edges: edges[first] = list()

        edges[first].extend(line[1])
        
        for second in line[1]:
            # might also need to initialize
            if second not in edges: edges[second] = list()
   
            edges[second].append(first)
    
    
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

    steps = 0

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
        steps += 1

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
    steps += 1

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
    ........................................
    ........................................
    .................2......................
    ........................................
    ........................................
    ........................................
    ................................3.......
    ........................................
    ........................1...............
    ........................................
    ........................................
    ........................................
    ........................................
    ........................................
    ........................................  -> x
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

