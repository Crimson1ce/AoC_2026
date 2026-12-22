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


def infer_location_ids(number_id, instructions, index = None):
    """Simulates the software logic in reverse to find possible
       location IDs that generate the given number ID.
       The instructions are not strings, but rather a list where
       each element represents a parsed instruction in the form:

           (instruction, condition)

       instruction is always of the form:
           (addition_flag, number)  -   addition_flag is a boolean
       conditions can be of two forms:
           False                    -   when there is no condition
           (less_than, threshold)   -   there is a conditions, less_than is a boolean
    """

    if index == -1:     # went over every single instruction
        return 1

    # if index == None, we start from the end
    if index is None:
        index = len(instructions) - 1
    
    # The current candidate to consider
    successor = number_id

    # The idea is: won't keep track of all successors at
    # the same time, but rather, use a recursive approach
    # to return the total number of possible top-level
    # predecessors

    # will not iterate over all instructions, but just
    # consider the instruction at the given index

    instruction, condition = instructions[index]    # instructions are already parsed

    addition_flag, number = instruction

    # Check if there is a condition
    # if not, the answer is straightforward
    # an optimization could include changing it to
    # an iteration while there are no conditions and
    # only making a recursive call when there is
    if not condition:
        # simulate the instruction and recur
        predecessor = (successor - number) * (1 if addition_flag else -1)

        return infer_location_ids(predecessor, instructions, index - 1)

    # there is a condition, so there may be at most two recursive calls
    less_than, threshold = condition

    predecessors = [] 

    succ_meet_cond = successor < threshold if less_than else successor > threshold

    # if the successor does NOT meet the condition
    if not succ_meet_cond: 
        
        # then successor is also a valid predecessor 
        predecessors.append(successor)

    # simulate the instruction to get predecessor
    predecessor = (successor - number) * (1 if addition_flag else -1)

    pred_meet_cond = predecessor < threshold if less_than else predecessor > threshold

    # if the predecessor DOES meet the condition
    if pred_meet_cond: 
        
        # then predecessor is valid
        # need to check it's not repeated
        predecessors.append(predecessor)

    total = 0

    # make a recursive call for each predecessor in the list, which is at most 2
    for pred in predecessors:
        total += infer_location_ids(pred, instructions, index-1)

    return total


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

    amount = infer_location_ids(PI_ITEM_NUMBER, instructions)
    return amount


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

