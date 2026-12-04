from pathlib import Path
import sys

HERE = Path(__file__).parent 

def read_input(filename="input.txt"):
    """Return the puzzle input as a list of lines (each line is a list of characters)."""
    return (HERE/filename).read_text().strip().splitlines()


def part1(lines):
    """Returns the number of occurring squares in the grid (marked by #)"""

    points = list(set() for _ in lines) # have a set for each line (row) in the forest
                                        # these are the possible corners for squares

    def count_squares_at(x_row, y_col):
        # check every entry in the same row

        square_count = 0    # more than one square may have these coords as the bottom right corner

        for point_column in points[x_row]:
            distance = y_col - point_column

            # check if there is a cell in the corresponding row "distance" away from current

            # corresponding point is not possible
            if x_row < distance: continue

            # corresponding point not found
            if y_col not in points[x_row - distance]: continue

            # finally, check for opposite corner
            if point_column not in points[x_row - distance]: continue

            square_count += 1

        # print(f"Found {square_count} squares when checking coordinates ({x_row}, {y_col})")
        return square_count


    n_rows = len(lines)
    n_cols = len(lines[0])

    total_squares = 0
    for row in range(n_rows):
        for col in range(n_cols):

            cell = lines[row][col]

            # skip if there is no tree in this cell
            if cell != '#': continue

            # there is a tree in this cell, 
            # so check for a square with these
            # coords as the bottom right corner
            total_squares += count_squares_at(row, col)

            # add the tree to the right set
            points[row].add(col)

    return total_squares


def part2(lines):
    """Returns the number of occurring squares (including rotated) in the grid (marked by #)"""

    # using ordered sets would probably make this easier
    points = list(dict() for _ in lines)    # have a dict for each line (row) in the forest
                                            # these are the possible corners for squares
                                            # and we use a dictionary to keep insertion order

    def count_squares_at(x_row, y_col):
        # check every entry to the left and above of these coordinates

#        print(f"\n\n\nNOW CHECKING COORDS {x_row},{y_col}\n\n\n")

        square_count = 0    # more than one square may have these coords as the bottom right corner

#        print("")
        for current_row in range(x_row + 1):
#            print(f"Checking row {current_row}")
#            print(points[x_row])
            for point_column in points[current_row].keys():
#                print(f"\tChecking point {current_row},{point_column}")
                if point_column >= y_col: 
#                    print("Surpassed y_col value")
                    break # this point would not be checked second



                # calculate the distance from the original point
                horizontal_distance = y_col - point_column
                vertical_distance = x_row - current_row

#                print(f"hd: {horizontal_distance}, vd: {vertical_distance}")

                # check for the corresponding points in top side

                # corners out of bounds
                if x_row < horizontal_distance or x_row < horizontal_distance + vertical_distance: continue

                # top right
                if (y_col + vertical_distance) not in points[x_row - horizontal_distance]: continue

                # top left
                if (y_col - horizontal_distance + vertical_distance) not in points[x_row - horizontal_distance - vertical_distance]:
                    continue

#                print(f"square found at: ({x_row}, {y_col}) - ({x_row - vertical_distance}, {y_col - horizontal_distance}) - ({x_row - horizontal_distance}, {y_col + vertical_distance}) -({x_row - horizontal_distance - vertical_distance}, {y_col - horizontal_distance + vertical_distance}) ")

                square_count += 1

        # print(f"Found {square_count} squares when checking coordinates ({x_row}, {y_col})")
        return square_count


    n_rows = len(lines)
    n_cols = len(lines[0])

    total_squares = 0
    for row in range(n_rows):
        for col in range(n_cols):

            cell = lines[row][col]

            # skip if there is no tree in this cell
            if cell != '#': continue

            # there is a tree in this cell, 
            # so check for a square with these
            # coords as the bottom right corner
            total_squares += count_squares_at(row, col)

            # add the tree to the right dictionary (None as placeholder value)
            points[row][col] = None

    return total_squares

def main():
    filename = sys.argv[1] if len(sys.argv) > 1 else "input.txt"
    lines = read_input(filename)
    print("Part 1:", part1(lines))
    print("Part 2:", part2(lines))


if __name__ == "__main__":
    main()

