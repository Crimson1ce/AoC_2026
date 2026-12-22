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


def infer_location_ids(number_id, instructions):
    """Simulates the software logic in reverse to find possible
       location IDs that generate the given number ID."""
    
    acc = number_id

    # need to keep a track of the current successors
    # so we can determine the predecessors

    successors = [acc]
    print("Starting with:", successors, "Going backwards.")

    for i, instruction in enumerate(instructions[::-1]):
        
        # Check if there is a condition
        # If not, we can just simulate the instruction

        # get rid of 'acc = ' since it is not needed
        instruction = instruction[6:]

        # check if it has a conditional
        instr = instruction.split(" if ")
        cond = None

        if len(instr) > 1:
            cond = instr[1]
        instr = instr[0]
        

        # the instruction will be in one of two formats:
        # 'acc + number' or 'number - acc'
        number = 0
        addition_flag = True
        if instr[4] == '+':
            # acc' = acc  + number rewrites into:
            # acc  = acc' - number
            number = int(instr[6:])
        else:
            # acc' = number - acc  rewrites into:
            # acc  = number - acc'
            number = int(instr[:-6])
            addition_flag = False

        # in both cases, acc' represents the successor we already have
        # while acc represents the predecessors we're trying to get


        if not cond:        # if there is no condition
            
            # predecessors is successors after processing
            # successors = [ succ - number if addition_flag else number - succ for succ in successors ]

            # could also change the ternary expression to multiply by -1 or 1 lmao
            successors = [ (succ - number) * (1 if addition_flag else -1) for succ in successors ]

            print(f"After {i}-th to last instruction, candidate list is: {len(successors)}")

            continue


        predecessors = set()
        

        # we already know the condition exists
        less_than = True

        # check inequality type
        # cond will always be of the form:
        # 'acc > Y' or 'acc < Y'
        if cond[4] == '>':
            less_than = False

        threshold = int(cond[6:])   # Y

        # what we have to do might be different for each successor
        for succ in successors:

            succ_meet_cond = succ < threshold if less_than else succ > threshold

            # if the successor does NOT meet the condition
            if not succ_meet_cond: 
                
                # then successor is also a valid predecessor 
                predecessors.add(succ)

            # simulate the instruction to get predecessor
            pred = (succ - number) * (1 if addition_flag else -1)

            pred_meet_cond = pred < threshold if less_than else pred > threshold

            # if the predecessor DOES meet the condition
            if pred_meet_cond: 
                
                # then predecessor is valid
                predecessors.add(pred)

        # instruction has been simulated
        # replace successor list 
        successors = list(predecessors)
        print(f"After {i}-th to last instruction, candidate list length is: {len(successors)}")

    # all instructions have been accounted for
    # return the size of successor list
    return len(successors)



def part2(lines):
    """Find how many location IDs produce item number for Pi."""
    
    # Thought process
    # The possible location IDs are unconstrained integers
    # meaning they can be any number (negative or positive) 
    # This means I shouldn't go over every possible input
    # to see which ones return the right value, but rather
    # I probably need to work backwards from the answer to
    # reason out what the possible inputs are

    amount = infer_location_ids(PI_ITEM_NUMBER, lines)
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

