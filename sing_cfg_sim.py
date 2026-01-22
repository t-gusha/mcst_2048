import time
from algorithm.the_game import new_game, step_state, can_move
from algorithm.gameplay import mcts_search, reuse_root
from algorithm.the_mcst import evaluate_state
from algorithm.the_cfg import ITERS as iters

NUM_GAMES = 20  # how many simultaneous simulations to run


def print_board(board):
    for row in board:
        print("\t".join(str(v).rjust(4) for v in row))
    print()


if __name__ == "__main__":
    # Initialize games
    boards = [new_game() for _ in range(NUM_GAMES)]
    roots = [None for _ in range(NUM_GAMES)]
    total_scores = [0 for _ in range(NUM_GAMES)]
    move_counts = [0 for _ in range(NUM_GAMES)]
    done_flags = [False for _ in range(NUM_GAMES)]

    # Per-game stats
    max_tiles = [evaluate_state(b)[1] for b in boards]
    game_won = [False for _ in range(NUM_GAMES)]
    game_end_move = [None for _ in range(NUM_GAMES)]
    move_times_per_game = [[] for _ in range(NUM_GAMES)]

    # Global timing list (for average across all moves)
    all_move_times = []

    print("Simulation started")

    while any(
        not done_flags[i] and can_move(boards[i])
        for i in range(NUM_GAMES)
    ):
        for i in range(NUM_GAMES):
            if done_flags[i]:
                continue

            if not can_move(boards[i]):
                done_flags[i] = True
                game_end_move[i] = move_counts[i]
                print(f"\nGame {i}: no more moves available, marking as done.")
                continue

            board = boards[i]
            root = roots[i]

            # Time per move (MCTS + state step + bookkeeping)
            t_start = time.perf_counter()

            # Run MCTS for this game
            move, root = mcts_search(
                root_state=board,
                root_node=root,
                iterations=iters,
            )

            if move is None:
                done_flags[i] = True
                game_end_move[i] = move_counts[i]
                print(f"\nGame {i}: mcts_search returned None.")
                t_end = time.perf_counter()
                dt = t_end - t_start
                all_move_times.append(dt)
                move_times_per_game[i].append(dt)
                continue

            move_counts[i] += 1

            # Apply move
            board, gained, done = step_state(board, move)
            boards[i] = board
            total_scores[i] += gained

            # Reuse the subtree corresponding to this move
            roots[i] = reuse_root(root, move, board)

            # Update timing
            t_end = time.perf_counter()
            dt = t_end - t_start
            all_move_times.append(dt)
            move_times_per_game[i].append(dt)

            # Check for new max tile
            _, current_max = evaluate_state(board)
            if current_max > max_tiles[i]:
                # Only report from 128 upwards
                if current_max >= 128:
                    print(
                        f"Game {i}: new high tile {current_max} "
                        f"on move #{move_counts[i]}"
                    )
                max_tiles[i] = current_max

            # Check win condition (2048 tile reached on this move)
            if gained >= 2048 or current_max >= 2048:
                if not game_won[i]:
                    print(f"Game {i}: CONGRATULATIONS (reached 2048 tile!)")
                game_won[i] = True

            if done:
                done_flags[i] = True
                game_end_move[i] = move_counts[i]
                print(f"Game {i}: No more moves, simulation finished.")

    # Final summary
    print("\n=== Final results ===")
    for i, board in enumerate(boards):
        print(f"\nGame {i} final board:")
        print_board(board)
        print(
            f"Total score: {total_scores[i]}  "
            f"Max tile: {max_tiles[i]}  "
            f"Moves: {move_counts[i]}  "
            f"Ended on move: {game_end_move[i]}  "
            f"Won: {'YES' if game_won[i] else 'NO'}"
        )

    # Aggregate stats
    num_games_played = NUM_GAMES
    avg_score = (
        sum(total_scores) / num_games_played
        if num_games_played > 0 else 0.0
    )
    avg_move_time = (
        sum(all_move_times) / len(all_move_times) if all_move_times else 0.0
    )
    any_won = any(game_won)

    print("\n=== Aggregate statistics ===")
    print(f"Scores per game: {total_scores}")
    print(f"Max tiles per game: {max_tiles}")
    print(f"Game end moves: {game_end_move}")
    print(f"Any game won: {'YES' if any_won else 'NO'}")
    print(f"Average score across games: {avg_score:.2f}")
    print(f"Average time per move (all games): {avg_move_time:.6f} seconds")

    # If you ever want per-game timing stats:
    for i in range(NUM_GAMES):
        if move_times_per_game[i]:
            avg_t = sum(move_times_per_game[i]) / len(move_times_per_game[i])
        else:
            avg_t = 0.0
        print(f"Game {i}: average time per move = {avg_t:.6f} seconds")
