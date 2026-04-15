from copy import deepcopy
from collections import deque

# Global counters
backtrack_calls = 0
failures = 0

# Create variables
def create_variables():
    return [(r, c) for r in range(9) for c in range(9)]

# Get neighbors
def get_neighbors():
    neighbors = {}
    for r in range(9):
        for c in range(9):
            cell = (r, c)
            neighbors[cell] = set()

            # Row + Column
            for i in range(9):
                neighbors[cell].add((r, i))
                neighbors[cell].add((i, c))

            # Box
            br, bc = 3*(r//3), 3*(c//3)
            for i in range(br, br+3):
                for j in range(bc, bc+3):
                    neighbors[cell].add((i, j))

            neighbors[cell].remove(cell)
    return neighbors

# Read board
def read_board(filename):
    board = []
    with open(filename) as f:
        for line in f:
            board.append([int(x) for x in line.strip()])
    return board

# Initialize domains
def init_domains(board):
    domains = {}
    for r in range(9):
        for c in range(9):
            if board[r][c] == 0:
                domains[(r,c)] = set(range(1,10))
            else:
                domains[(r,c)] = {board[r][c]}
    return domains

# AC-3
def ac3(domains, neighbors):
    queue = deque([(Xi, Xj) for Xi in domains for Xj in neighbors[Xi]])

    while queue:
        Xi, Xj = queue.popleft()
        if revise(domains, Xi, Xj):
            if len(domains[Xi]) == 0:
                return False
            for Xk in neighbors[Xi]:
                if Xk != Xj:
                    queue.append((Xk, Xi))
    return True

def revise(domains, Xi, Xj):
    revised = False
    for x in set(domains[Xi]):
        if not any(x != y for y in domains[Xj]):
            domains[Xi].remove(x)
            revised = True
    return revised

# Check consistency
def is_consistent(var, value, assignment, neighbors):
    for n in neighbors[var]:
        if n in assignment and assignment[n] == value:
            return False
    return True

# MRV heuristic
def select_unassigned(domains, assignment):
    unassigned = [v for v in domains if v not in assignment]
    return min(unassigned, key=lambda var: len(domains[var]))

# Forward checking (FIXED)
def forward_check(domains, var, value, neighbors):
    new_domains = deepcopy(domains)

    for n in neighbors[var]:
        if value in new_domains[n] and len(new_domains[n]) > 1:
            new_domains[n].remove(value)
            if len(new_domains[n]) == 0:
                return None
    return new_domains

# Backtracking
def backtrack(assignment, domains, neighbors):
    global backtrack_calls, failures
    backtrack_calls += 1

    if len(assignment) == 81:
        return assignment

    var = select_unassigned(domains, assignment)

    for value in sorted(domains[var]):  # sorted for consistency
        if is_consistent(var, value, assignment, neighbors):
            new_assignment = assignment.copy()
            new_assignment[var] = value

            new_domains = forward_check(domains, var, value, neighbors)
            if new_domains is not None:
                if ac3(new_domains, neighbors):
                    result = backtrack(new_assignment, new_domains, neighbors)
                    if result is not None:
                        return result

    failures += 1
    return None

# Solve
def solve(board):
    global backtrack_calls, failures
    backtrack_calls = 0
    failures = 0

    neighbors = get_neighbors()
    domains = init_domains(board)

    # Initial AC-3
    if not ac3(domains, neighbors):
        return None, backtrack_calls, failures

    assignment = {}  # IMPORTANT FIX

    result = backtrack(assignment, domains, neighbors)
    return result, backtrack_calls, failures

# Convert solution to board
def solution_to_board(solution):
    board = [[0]*9 for _ in range(9)]
    for (r,c), val in solution.items():
        board[r][c] = val
    return board

# Print board
def print_board(solution):
    board = solution_to_board(solution)
    for row in board:
        print(" ".join(map(str,row)))

# Validation (VERY IMPORTANT FOR MARKS)
def is_valid(board):
    # Rows
    for row in board:
        if len(set(row)) != 9:
            return False

    # Columns
    for col in zip(*board):
        if len(set(col)) != 9:
            return False

    # Boxes
    for i in range(0,9,3):
        for j in range(0,9,3):
            box = []
            for r in range(i, i+3):
                for c in range(j, j+3):
                    box.append(board[r][c])
            if len(set(box)) != 9:
                return False

    return True

# MAIN
files = ["easy.txt", "medium.txt", "hard.txt", "veryhard.txt"]

for f in files:
    print("\n===== ", f, " =====")

    board = read_board(f)
    solution, calls, fails = solve(board)

    if solution is None:
        print("No solution found!")
    else:
        print_board(solution)
        board_out = solution_to_board(solution)
        print("Valid Solution:", is_valid(board_out))

    print("Backtrack calls:", calls)
    print("Failures:", fails)