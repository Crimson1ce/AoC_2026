from collections import deque
from pathlib import Path
import time, sys

HERE = Path(__file__).parent 

def read_input(filename="input.txt"):
    """Return the puzzle input as a list of lines (trailing newline stripped)."""
    lines = (HERE/filename).read_text().strip().splitlines()
    lines = [line.split(':') for line in lines]
    return {line[0].strip().lower() : ( line[1].strip() if not line[1].strip().isdigit() else int(line[1]) ) for line in lines}


def part1(values):
    """
    values = {
        'seed' : ...,               (type: str)
        'password start' : ...,     (type: int)
        'password length' : ...     (type: int)
    }
    """

    # iteratively add more letters to the password
    # keep track of the step and the total length

    seed   = values['seed']
    start  = values['password start']
    length = values['password length']

    current_step = 1
    current_size = len(seed)

    required_size = start + length - 1

    string = [seed]

    step_end = 1

    stack = deque()

    cell_ind_fixed  = 0
    sub_ind_fixed   = 0

    cell_ind_moving  = 0
    sub_ind_moving   = 0

    while current_size < required_size:

        # pattern I noticed: the last index for each step
        # (the first letter added) increases by 2 each step
        # don't really think I need to use it

        cell_ind_moving  =  cell_ind_fixed
        sub_ind_moving   =   sub_ind_fixed

        for _ in range(current_step):

            # add each character to the stack
            stack.append(string[cell_ind_moving][sub_ind_moving])

            sub_ind_moving += 1

            # check if already need to go to next cell
            if sub_ind_moving == len(string[cell_ind_moving]):
                sub_ind_moving   = 0
                cell_ind_moving += 1

        # update the fixed indices
        sub_ind_fixed += 1      # advance the starting point by 1
        if sub_ind_fixed == len(string[cell_ind_fixed]):
            sub_ind_fixed   = 0
            cell_ind_fixed += 1

        
        # empty the stack and add the characters to a new cell in the string
        char_list = []
        while stack:
            char_list.append(stack.pop())
        step_result = "".join(char_list)

        string.append(step_result)

        current_size += current_step
        current_step += 1

    string = "".join(string)

    # subtract 1 to convert from 1 to  0-indexing
    return string[start - 1 : start + length - 1]


def part2(values):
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
    values = read_input(filename)
    run_timed("Part 1", part1, values)
    run_timed("Part 2", part2, values)


if __name__ == "__main__":
    main()

