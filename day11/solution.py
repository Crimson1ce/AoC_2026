from pathlib import Path
import time, sys

HERE = Path(__file__).parent 

def read_input(filename="input.txt"):
    """Return the puzzle input as a list of lines (trailing newline stripped)."""
    return (HERE/filename).read_text().strip().splitlines()


PI_ITEM_NUMBER = 2026


def run_logistics_software(acc: int, instructions: list[str]):
    """Executes each instruction on the accumulator and returns the location id."""
    
    for instruction in instructions:

        # get rid of 'acc = ' since it is superfluous
        instruction = instruction[6:]

        # check if it has a conditional
        instr = instruction.split(" if ")
        cond = None

        if len(instr) > 1:
            cond = instr[1]
        instr = instr[0]

        # if there is a condition, it has to be met
        if cond:

            less_than = True

            # check inequality type
            # cond will always be of the form:
            # 'acc > Y' or 'acc < Y'
            if cond[4] == '>':
                less_than = False

            threshold = int(cond[6:])   # Y

            condition_met = acc < threshold if less_than else acc > threshold

            if not condition_met:
                # do not carry out this instruction
                continue
        
        # already checked for the condition, not need to apply instruction

        # will be in one of two formats:
        # 'acc + number' or 'number - acc'
        if instr[4] == '+':
            number = int(instr[6:])
            acc += number
        else:
            number = int(instr[:-6])
            acc = number - acc

    return acc

def part1(lines):
    """Find the account number for Pi."""
    return run_logistics_software(PI_ITEM_NUMBER, lines)


def parse_instructions(instructions):
    """Parse in the instructions to not have to do it in
       real time later. Returns a list with the elements
       of the instructions."""
    
    # keep a list for the parsed instructions
    parsed = [None] * len(instructions)

    for i, instruction in enumerate(instructions):

        # get rid of 'acc = ' since it is superfluous
        instruction = instruction[6:]

        # check if it has a conditional
        instr = instruction.split(" if ")
        cond = None

        if len(instr) > 1:
            cond = instr[1]
        instr = instr[0]

        parsed_instruction = None
        parsed_condition = False

        # if there is a condition, it has to be met
        if cond:

            # check inequality type
            # cond will always be of the form:
            # 'acc > Y' or 'acc < Y'
            less_than = cond[4] == '<'

            threshold = int(cond[6:])   # Y

            # Since there is actually a condition,
            # replace value of parsed_condition
            parsed_condition = (less_than, threshold)

        
        # instruction will be in one of two formats:
        # 'acc + number' or 'number - acc'
        addition_flag = True
        if instr[4] == '+':
            number = int(instr[6:])
        else:
            number = int(instr[:-6])
            addition_flag = False

        parsed_instruction = (addition_flag, number)

        parsed[i] = (parsed_instruction, parsed_condition)

    return parsed


def simulate_ranges(instructions):
    """Goes over all instructions and simulates the ranges
       that are created. Returns a dictionary of each distinct
       range and their occurrences."""

    neg_inf = float("-inf")
    pos_inf = float("+inf")

    # ranges
    intervals = { (neg_inf, pos_inf) : 1 }  # only one iterval to start

    for instruction, condition in instructions:

        addition_flag, number = instruction

        if not condition:

            # just change all of the intervals
            keys = list(intervals.keys())
            for interval in keys:
                left, right = interval
                factor = 1 if addition_flag else -1
                new_l = number + (factor * left)
                new_r = number + (factor * right)

                # have to swap ends
                if not addition_flag:
                    new_l, new_r = new_r, new_l
                
                amount = intervals[interval]
                del intervals[interval]
                intervals[(new_l, new_r)] = amount

        else:

            # if there is indeed a condition
            less_than, threshold = condition

            upper, lower = None, None

            if less_than:
                upper = threshold - 1   # upper end of the lower intervals
                lower = threshold       # lower end of the upper intervals
            else:
                upper  = threshold
                lower = threshold + 1

            new_intervals = dict()

            # we have to split every interval the condition touches 
            for interval in intervals:

                left, right = interval
                amount = intervals[interval]

                # check if threshold is within these two
                if left <= upper and lower <= right:

                    # if it is, need to split into two
                    first  = (left,  upper)
                    second = (lower, right)

                    # the amount should be the same
                    # check if existing before adding
                    new_intervals[first]  = amount + new_intervals.get(first,  0)
                    new_intervals[second] = amount + new_intervals.get(second, 0)
    
                # if condition does not split them, just move them over
                else:

                    new_intervals[interval] = amount + new_intervals.get(interval, 0)

            # delete old intervals
            intervals, new_intervals = new_intervals, dict() 

            # now, move the appropriate ranges
            for interval in intervals:
                left, right = interval
                amount = intervals[interval]

                # check if in range of condition
                if ( less_than and right < threshold ) or \
                   ( not less_than and left > threshold ):

                    # in range, should move
                    factor = 1 if addition_flag else -1
                    new_l = number + (factor * left)
                    new_r = number + (factor * right)

                    # have to swap ends
                    if not addition_flag:
                        new_l, new_r = new_r, new_l

                    new_interval = (new_l, new_r)
                    new_intervals[new_interval] = amount + new_intervals.get(new_interval, 0)

                # not in range, just carry over
                else:

                    new_intervals[interval] = amount + new_intervals.get(interval, 0)

            # replace old intervals again
            intervals = new_intervals

    # return the ranges
    return intervals


def part2(lines):
    """Find how many location IDs produce item number for Pi."""
    
    # Thought process
    # The possible location IDs are unconstrained integers
    # meaning they can be any number (negative or positive) 
    # This means I shouldn't go over every possible input
    # to see which ones return the right value, but rather
    # I probably need to work backwards from the answer to
    # reason out what the possible inputs are

    instructions = parse_instructions(lines)

    intervals = simulate_ranges(instructions)
    
    total = 0
    for interval, amount in intervals.items():
        left, right = interval

        if left <= PI_ITEM_NUMBER <= right:
            total += amount

    return total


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

