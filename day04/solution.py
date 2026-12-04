from pathlib import Path
import sys

HERE = Path(__file__).parent 

def read_input(filename="input.txt"):
    """Return the puzzle input as a list of lines (trailing newline stripped)."""
    return (HERE/filename).read_text().strip().splitlines()


def part1(lines):
    
    instruction_count = 0

    # each line has a barcode
    for barcode in lines:
#        print(f"\n\tChecking barcode ({barcode})")
        # how to find minimum repetition? feels like there should be an algorithm for this

        # let me try empirically first

        # use two pointers, one of them keeps going until it finds a match for the first letter
        # and then both of them advance until the one ahead gets to the end. The gap between the
        # two is the minimum instruction count

        for gap in range(1, len(barcode)):    # we start at 1 because 0 will always work and is the worst case
            barcode_pointer = gap
            repeat_pointer = 0
                
#            print(f"  Checking with gap {gap}")

            # just checking with two indices is not enough, so also add a list/array of size 'gap'
            # that will log any non-placeholder values and check for conflicts
            # this way, one index will circularly move through the list while the other checks the entire barcode

            repeat = list(barcode[:gap])

            while barcode_pointer < len(barcode):

#                print(f"repeat array: {repeat}")
                # the only cases of interest are when the barcode_pointer is not pointing to a placeholder
                if barcode[barcode_pointer] != '?':

                    # if we only have a placeholder so far
                    if repeat[repeat_pointer] == '?':
                        # replace the placeholder in repeat array
                        repeat[repeat_pointer] = barcode[barcode_pointer]
                    # if we actually have a letter, check if it matches
                    elif barcode[barcode_pointer] != repeat[repeat_pointer]:
                        # letter didn't match, stop checking and  increase gap by 1
                        break

                barcode_pointer += 1
                repeat_pointer = (repeat_pointer + 1) % gap

            # finished checking barcode for this specific gap
            else:
                # all matched, gap is the minimum instruction count
                instruction_count += gap
#                print(f"barcode ({barcode}) needed {gap} instruction(s)")
                break

        # finished checking every possible gap
        else:
            # none of the possible shorter lists worked,
            # use full length instead
#            print(f"Couldn't simplify barcode ({barcode}), need {len(barcode)} instruction(s)")
            instruction_count += len(barcode)

    return instruction_count


def part2(lines):
    
    # apparently it is just one giant barcode, so join the lines first
    barcode = "".join(lines)

    instruction_count = 0

    # I wanna try the same approach firsrt and see if it is feasible
    
    for gap in range(1, len(barcode)):    # we start at 1 because 0 will always work and is the worst case
        barcode_pointer = gap
        repeat_pointer = 0
            
#        print(f"  Checking with gap {gap}")

        # just checking with two indices is not enough, so also add a list/array of size 'gap'
        # that will log any non-placeholder values and check for conflicts
        # this way, one index will circularly move through the list while the other checks the entire barcode

        repeat = list(barcode[:gap])

        while barcode_pointer < len(barcode):

#            print(f"repeat array: {repeat}")
            # the only cases of interest are when the barcode_pointer is not pointing to a placeholder
            if barcode[barcode_pointer] != '?':

                # if we only have a placeholder so far
                if repeat[repeat_pointer] == '?':
                    # replace the placeholder in repeat array
                    repeat[repeat_pointer] = barcode[barcode_pointer]
                # if we actually have a letter, check if it matches
                elif barcode[barcode_pointer] != repeat[repeat_pointer]:
                    # letter didn't match, stop checking and  increase gap by 1
                    break

            barcode_pointer += 1
            repeat_pointer = (repeat_pointer + 1) % gap

        # finished checking barcode for this specific gap
        else:
            # all matched, gap is the minimum instruction count
            instruction_count += gap
#            print(f"barcode ({barcode}) needed {gap} instruction(s)")
            break

    # finished checking every possible gap
    else:
        # none of the possible shorter lists worked,
        # use full length instead
#        print(f"Couldn't simplify barcode ({barcode}), need {len(barcode)} instruction(s)")
        instruction_count += len(barcode)

    return instruction_count


def main():
    filename = sys.argv[1] if len(sys.argv) > 1 else "input.txt"
    lines = read_input(filename)
    print("Part 1:", part1(lines))
    print("Part 2:", part2(lines))


if __name__ == "__main__":
    main()

