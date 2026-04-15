import sys
import time
from collections import deque

# Build Neighbors
def build_neighbors():
    neighbors = {}

    for r in range(9):
        for c in range(9):
            nb = set()

            # Row
            for i in range(9):
                if i != c:
                    nb.add((r, i))

            # Column
            for i in range(9):
                if i != r:
                    nb.add((i, c))

            # Box
            br = (r // 3) * 3
            bc = (c // 3) * 3

            for i in range(br, br + 3):
                for j in range(bc, bc + 3):
                    if (i, j) != (r, c):
                        nb.add((i, j))

            neighbors[(r, c)] = nb

    return neighbors


NEIGHBORS = build_neighbors()

# Read Board
def read_board(filename):
    board = {}

    with open(filename, 'r') as file:
        for r, line in enumerate(file):
            line = line.strip()
            for c in range(9):
                board[(r, c)] = int(line[c])

    return board


# Print Board
def print_board(board):
    for r in range(9):
        for c in range(9):
            print(board[(r, c)], end=" ")
        print()


# Domains
def init_domains(board):
    domains = {}

    for var in board:
        if board[var] != 0:
            domains[var] = {board[var]}
        else:
            domains[var] = set(range(1, 10))

    return domains


def domains_to_board(domains):
    board = {}

    for var in domains:
        if len(domains[var]) == 1:
            board[var] = list(domains[var])[0]
        else:
            board[var] = 0

    return board


# AC-3
def revise(domains, xi, xj):
    revised = False

    if len(domains[xj]) == 1:
        val = list(domains[xj])[0]

        if val in domains[xi]:
            domains[xi].remove(val)
            revised = True

    return revised


def ac3(domains, queue=None):
    if queue is None:
        queue = deque()

        for xi in domains:
            for xj in NEIGHBORS[xi]:
                queue.append((xi, xj))
    else:
        queue = deque(queue)

    while queue:
        xi, xj = queue.popleft()

        if revise(domains, xi, xj):
            if len(domains[xi]) == 0:
                return False

            for xk in NEIGHBORS[xi]:
                if xk != xj:
                    queue.append((xk, xi))

    return True


# Backtracking
bt_calls = 0
bt_failures = 0


def select_variable(domains, assigned):
    best = None
    min_size = 10

    for var in domains:
        if var not in assigned:
            if len(domains[var]) < min_size:
                min_size = len(domains[var])
                best = var

    return best


def backtrack(assigned, domains):
    global bt_calls, bt_failures

    bt_calls += 1

    if len(assigned) == 81:
        return domains

    var = select_variable(domains, assigned)

    for value in sorted(domains[var]):

        # Check consistency
        ok = True
        for nb in NEIGHBORS[var]:
            if nb in assigned and assigned[nb] == value:
                ok = False
                break

        if not ok:
            continue

        # Copy domains
        new_domains = {}
        for v in domains:
            new_domains[v] = set(domains[v])

        new_domains[var] = {value}
        assigned[var] = value

        # Forward checking
        valid = True
        for nb in NEIGHBORS[var]:
            if nb not in assigned:
                if value in new_domains[nb]:
                    new_domains[nb].remove(value)

                    if len(new_domains[nb]) == 0:
                        valid = False
                        break

        if valid:
            queue = []

            for nb in NEIGHBORS[var]:
                if nb not in assigned:
                    queue.append((nb, var))

            if ac3(new_domains, queue):
                result = backtrack(assigned, new_domains)

                if result is not None:
                    return result

        del assigned[var]

    bt_failures += 1
    return None


# Solve Function
def solve(filename):
    global bt_calls, bt_failures

    bt_calls = 0
    bt_failures = 0

    print("File:", filename)

    board = read_board(filename)
    domains = init_domains(board)

    print("\nInput:")
    print_board(board)

    # Initial AC-3
    if not ac3(domains):
        print("No solution\n")
        return

    assigned = {}

    for var in domains:
        if len(domains[var]) == 1:
            assigned[var] = list(domains[var])[0]

    start = time.time()
    result = backtrack(assigned, domains)
    end = time.time()

    if result is None:
        print("\nNo solution found\n")
    else:
        solved_board = domains_to_board(result)

        print("\nOutput:")
        print_board(solved_board)

        print("\nCalls:", bt_calls)
        print("Fails:", bt_failures)
        print("Time:", round((end - start) * 1000, 2), "ms")

        
        if bt_calls <= 1:
            print("This is easy.")
        elif bt_calls < 100:
            print("Medium level puzzle.")
        elif bt_calls < 2000:
            print("Quite hard.")
        else:
            print("Very difficult.")

    print("\n----------------------------------\n")


if __name__ == "__main__":
    files = ["easy.txt", "medium.txt", "hard.txt", "veryhard.txt"]

    if len(sys.argv) > 1:
        files = sys.argv[1:]

    for f in files:
        solve(f)