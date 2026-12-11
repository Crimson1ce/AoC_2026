from collections import deque
from pathlib import Path
from math import sqrt, ceil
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
    # bro wth is this problem TToTT

    # are we deadass
    # 100 trillion wtfffff
    add_to_start = 100_000_000_000_000

    # I think that pretty obviously I should
    # NOT simulate every step of the final
    # string like I did on part 1 (I tried and
    # it didn't stop lol)

    # Okay, I'm pretty sure I got this now
    # solve it formulaically
    # Go over every index of the password (1-based)
    # and check where it came from, and repeat
    # until it is trivially easy to answer
    # (i.e. until the index is less than
    # the original string's length)

    
    seed   = values['seed']
    start  = values['password start'] + add_to_start
    length = values['password length']

    # this function will determine on which step a character
    # with the given index was added to the string
    def determine_step(index):

        seed_len = len(seed)

        # use the quadratic formula
        step = ceil( (-1 + sqrt(1 + 8 * (index - seed_len))) / 2 )

        return step


    # calculate the length of the string after the given steps
    def determine_length(step):
        seed_len = len(seed)

        total_len = seed_len + ( (step * (step + 1)) // 2 )

        return total_len


    password = []

    for i in range(start, start + length):

        # Will repeat this for each of the password's characters
        index = i

        # will stop when we find a viable index
        while index > len(seed):

            # find out on which step this character was added
            step = determine_step(index)

            print("step:", step)

            # find out the total length of the string after this step
            length_after_step = determine_length(step)

            print("length of:", length_after_step)

            # use the total length and the index to get the inner index
            # the # of the character within the ones that were appended
            inner = length_after_step - index
    
            # use the inner index to find the overall index
            index = step + inner

        # the index can be found in the seed
        print("The letter is:", seed[index - 1]) # remember to make it 0-indexed

        password.append(seed[index - 1])

    return "".join(password)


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

