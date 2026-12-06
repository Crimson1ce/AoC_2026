from pathlib import Path
from collections import deque
import time, sys

HERE = Path(__file__).parent 

def read_input(filename="input.txt"):
    """Return the puzzle input as a list of lines (trailing newline stripped)."""
    return (HERE/filename).read_text().strip().split(" ")


def press(button, current_value):

    n = len(button)

    # the digit is appended, not added
    if n == 1: return int(str(current_value) + button)

    if n == 2:
        if button[0] == '*': return current_value * int(button[1])
        # otherwise
        return current_value // int(button[1])

    # arrow case
    if button[1] == '-':
        # pass over every number and change if needed (or simply reconstruct)
        replaced = 0
        # format is A->B
        a, b = button[0], button[3]
        for digit in str(current_value):
            replaced *= 10
            replaced += int(b) if digit == a else int(digit)

        return replaced

    # octal
    if button == 'oct':
        return int(format(current_value, 'o'))

    # backspace
    return current_value // 10


def part1(buttons):

    # the objective is to find all possible buttons we can get to
    # it's just like a graph traversal

    # keep a set that represents numbers we already know are reachable
    # CORRECTION: make it a dictionary to know at what depth it was discovered
    visited = dict()

    # recursive traversal method, depth first, cap at 3
    def traverse(current_value, depth = 0):

        if depth > 3: return
        
        # in case we've already seen this value but we arrived with fewer presses this time
        if current_value in visited and not depth < visited[current_value]: return

        # new value (or earlier arrival)! add it to the set
        visited[current_value] = depth

        for button in buttons:
            next_value = press(button, current_value)
            traverse(next_value, depth + 1)

    # call the traversal method starting with 0 on the screen
    traverse(0)

    # after traversing, the set will have all reachable numbers
    reachable = sum(visited.keys())

    return reachable 


def part2(buttons):

    # to know at what depth a number was discovered
    visited = set()

    # exploration queue, start with 0 as the initial value
    dq = deque([0])

    # iterative traversal method
    # needs to be breadth-first since ther is no cap on button presses 
    while len(dq):

        current_value = dq.popleft()

        # new value! add it to the set
        visited.add(current_value)

        # try pressing every button
        for button in buttons:
            # get the result of pressing the button
            next_value = press(button, current_value)

            # check if possible or if already encountered
            if next_value > 9_999 or next_value in visited:
                continue    # try the next button
            
            # add to the end of the queue
            dq.append(next_value)

    # after traversing, the set will have all reachable numbers
    reachable = sum(visited)

    return reachable 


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
    buttons = read_input(filename)
    run_timed("Part 1", part1, buttons)
    run_timed("Part 2", part2, buttons)


if __name__ == "__main__":
    main()

