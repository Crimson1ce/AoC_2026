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


def part2(lines):
    """Find how many location IDs produce item number for Pi."""
    # test out the claim of part 2 for the test input
    claims = [
        412, 415, 416, 421, 422, 423, 424, 429, 430, 433, 438, 441, 442, 447,
        448, 449, 450, 455, 456, 459, 460, 463, 464, 469, 470, 471, 472, 477,
        478, 481, 486, 489, 490, 495, 496, 497, 498, 503, 504, 507
    ]
    
    for claim in claims:
        number_id = run_logistics_software(claim, lines)
        if number_id == PI_ITEM_NUMBER:
            print("Claim is true for location id:", claim)
        else:
            print("Claim is NOT true for this id:", claim)

    # Thought process
    # The possible location IDs are unconstrained integers
    # meaning they can be any number (negative or positive) 
    # This means I shouldn't go over every possible input
    # to see which ones return the right value, but rather
    # I probably need to work backwards from the answer to
    # reason out what the possible inputs are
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

