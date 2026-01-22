from algorithm.the_game import new_game, step_state, can_move
from algorithm.gameplay import mcts_search, reuse_root
from algorithm.the_mcst import evaluate_state
from algorithm.the_cfg import ITERS as iters

numbering = 0


def print_board(board):
    for row in board:
        print("\t".join(str(v).rjust(4) for v in row))
    print()


if __name__ == "__main__":
    board = new_game()
    print("Initial board from new_game():")
    total_score = 0
    root = None

    while can_move(board):
        numbering += 1
        print("Number of moves:", numbering)
        print_board(board)
        move, root = mcts_search(
            root_state=board,
            root_node=root,
            iterations=iters
        )
        match move:
            case 0:
                print("Up")
            case 1:
                print("Right")
            case 2:
                print("Down")
            case 3:
                print("Left")

        if move is None:
            break

        board, gained, done = step_state(board, move)
        total_score += gained

        root = reuse_root(root, move, board)

        if gained == 2048:
            print("CONGRATULATIONS")
            break

        if done:
            print("Not great")
            break

    print("Final board:")
    print_board(board)
    _, max_t = evaluate_state(board)
    print("Total score:", total_score, "Max tile:", max_t)
