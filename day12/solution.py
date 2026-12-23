from pathlib import Path
import time, sys

HERE = Path(__file__).parent 

def read_input(filename="input.txt"):
    """Return the puzzle input as a list of lines (trailing newline stripped)."""
    
    lines = (HERE/filename).read_text().strip().splitlines()
    
    name = "."
    recursive = None 
    mundane = None 
    schematic = {}

    name_flag = True
    recursive_flag = False
    mundane_flag = False

    for line in lines:
        

        if line == "":

            if name_flag:
                name_flag = False
                recursive_flag = True
                recursive = []
            elif recursive_flag:
                recursive_flag = False
                mundane_flag = True
                mundane = []
            elif mundane_flag:
                mundane_flag = False
                name_flag = True
                schematic[name] = (recursive, mundane)

            continue

        if line[:4] == 'Room':
            name = line[6]

        if recursive_flag:
            recursive.append(line)

        if mundane_flag:
            mundane.append(line)

    return schematic 


def part1(lines):

    # I think maybe I can do A* to solve this? idk...
    # Maybe I can do something with union finds taking
    # into account that each mundane square joins
    # on the four sides, and I would probably need to
    # precompute which mundane schematics join how, and
    # probably how many steps to go to which side

    return None


def part2(lines):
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
    lines = read_input(filename)
    run_timed("Part 1", part1, lines)
    run_timed("Part 2", part2, lines)


if __name__ == "__main__":
    main()

