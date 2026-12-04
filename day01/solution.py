from pathlib import Path
import time, sys

HERE = Path(__file__).parent 

def read_input(filename="input.txt"):
    """Return the puzzle input as a string."""
    return list(map(int, (HERE/filename).read_text().strip().splitlines()))


def part1(lines):
    
    ids = read_input()

    freqs = dict()

    # only 3 required, use 4th as placeholder
    top_ids   = list(0 for _ in range(4))

    def consider_id(id_to_consider):

        # quick check if it would even make top 3
        if freqs.get(id_to_consider, 0) <= freqs.get(top_ids[2], 0): return

        index = 3

        # check if this id is already in the top most frequent ids
        if id_to_consider in top_ids:
            index = top_ids.index(id_to_consider)

        # if not in top_ids, add it to placeholder spot
        else:
            top_ids[3] = id_to_consider

        # will do nothing if already in first place (index 0)
        while index > 0 and freqs.get(top_ids[index], 0) > freqs.get(top_ids[index - 1], 0):
            # swap the two
            top_ids[index], top_ids[index - 1] = top_ids[index - 1], top_ids[index]
            index -= 1

        return

    for i in ids:
        # add 1 to the frequency
        new_freq = freqs.get(i, 0) + 1
        freqs[i] = new_freq

        # quick check for if it would even make the top 3
        if new_freq > freqs.get(top_ids[2], 0):
            # if it would, then call the method
            consider_id(i)

    # the final result is the product of the top 3 ids
    result = 1
    for i in range(3):
        result *= top_ids[i]


    return result


def part2(lines):

    # for this part, instead of updating a list as we go along
    # I will use a max heap (only 3 spaces) on a single pass
    # to find the 3rd least frequent id (works if answer is
    # unique) and a second pass to find the corresponding ids

    ids = read_input()

    freqs = dict()

    for i in ids:
        # add 1 to the frequency
        freqs[i] = freqs.get(i, 0) + 1
    
    heap = list(-1 for _ in range(3))
    # add a frequency for the placeholder value -1
    freqs[-1] = float("inf")

    def push_pop(id_to_consider):
        """This method inserts one element if less than any already in heap."""
        freq_to_consider = freqs[id_to_consider]
        if freq_to_consider >= freqs[heap[0]]: return
        
        # if it's less than the root, already know we need to replace it
        heap[0] = id_to_consider

        # check if it's less than the greater of the two children
        # first check which one is the greater
        # assume it's the one in heap[1] and change it to heap[2] if necessary

        greater_id, which = (heap[1], 1) if freqs[heap[1]] > freqs[heap[2]] else (heap[2], 2)

        # compare to root
        if freqs[greater_id] > freq_to_consider:
            # if the child is greater, then swap
            heap[0], heap[which] = heap[which], heap[0]

    # iterate over the list and find 3rd least frequent id
    for i in freqs.keys():
        push_pop(i)

    # now that the heap's head has the third least frequent element,
    # iterate over the dictionary and multiply the right ids
    threshold = freqs[heap[0]]
    result = 1
    for i, f in freqs.items():
        if f <= threshold:
            result *= i

    return result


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

