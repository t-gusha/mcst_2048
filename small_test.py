from the_game import _move_left

board = [
    [2, 2, 0, 0],
    [2, 2, 2, 0],
    [4, 0, 4, 4],
    [0, 0, 0, 0],
]

b2, score = _move_left(board)
print("Score:", score)
for row in b2:
    print(row)
