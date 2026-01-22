from algorithm.the_cfg import SZ as size
import random
import copy

SZ = size


# creates a 4 x 4 board
def new_game():
    board = [[0] * SZ for _ in range(SZ)]
    _add_random_tile(board)
    _add_random_tile(board)
    return board


# picks a random tile to add 2 or 4
def _add_random_tile(board):
    empty = [(r, c) for r in range(SZ) for c in range(SZ) if board[r][c] == 0]
    if not empty:
        return
    r, c = random.choice(empty)
    board[r][c] = 4 if random.random() < 0.1 else 2  # 10% of 4


# checks if there are open moves
# if False then game over
def can_move(board):
    if any(0 in row for row in board):
        return True
    for r in range(SZ):
        for c in range(SZ):
            if r + 1 < SZ and board[r][c] == board[r+1][c]:
                return True
            if c + 1 < SZ and board[r][c] == board[r][c+1]:
                return True
    return False


# only option is to move left
# added 2 functions, to swith the board
# if move right: reverse the rows -> move left -> reverse back the rows
def _move_left(board):
    score = 0
    new = []
    for row in board:
        tiles = [v for v in row if v != 0]
        merged = []
        i = 0
        while i < len(tiles):
            if i + 1 < len(tiles) and tiles[i] == tiles[i+1]:
                val = tiles[i] * 2
                score += val
                merged.append(val)
                i += 2
            else:
                merged.append(tiles[i])
                i += 1
        merged += [0] * (SZ - len(merged))
        new.append(merged)
    return new, score


# transpose -> when move up or down
def _transpose(board):
    return [list(row) for row in zip(*board)]


def _reverse_rows(board):
    return [list(reversed(row)) for row in board]


def _move_board(board, direction):
    # 0: up, 1: right, 2: down, 3: left
    b = copy.deepcopy(board)

    if direction == 3:
        return _move_left(board)

    if direction == 2:
        b = _transpose(b)
        b = _reverse_rows(b)
        b2, score = _move_left(b)
        b2 = _reverse_rows(b2)
        b2 = _transpose(b2)
        return b2, score

    if direction == 1:
        b = _reverse_rows(board)
        b2, score = _move_left(b)
        b2 = _reverse_rows(b2)
        return b2, score

    if direction == 0:
        b = _transpose(b)
        b2, score = _move_left(b)
        b2 = _transpose(b2)
        return b2, score

    raise ValueError("Unknown direction")


def legal_moves(board):
    moves = []
    for d in range(4):
        b2, _ = _move_board(board, d)
        if b2 != board:
            moves.append(d)
    return moves


def step_state(state, move):
    new_board, gained = _move_board(state, move)
    if new_board == state:
        return state, 0, not can_move(state)

    _add_random_tile(new_board)
    done = not can_move(new_board)
    return new_board, gained, done
