import time
import json
import csv

from algorithm.the_game import new_game, step_state, can_move
from algorithm.gameplay import mcts_search, reuse_root
from algorithm.the_mcst import evaluate_state

CFG_PATH = "cf_tests/cfg_c.json"
NUM_GAMES = 10
CSV_OUT = "r2_c.csv"


def print_board(board):
    for row in board:
        print("\t".join(str(v).rjust(4) for v in row))
    print()


def run_config(config_name, cfg):

    iters = cfg["iters"]
    depth = cfg["depth"]
    c = cfg["c"]
    em_rwrd = cfg["em_rwrd"]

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

    # Timing per whole game
    game_start_time = [time.perf_counter() for _ in range(NUM_GAMES)]
    game_total_time = [0.0 for _ in range(NUM_GAMES)]

    # Global timing list (for average across all moves, this config)
    all_move_times = []

    print(f"\n=== Running configuration: {config_name} ===")
    print(f"Params: iters={iters}, depth={depth}, c={c}, em_rwrd={em_rwrd}")
    print(f"Running {NUM_GAMES} simutaniously")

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
                game_total_time[i] = time.perf_counter() - game_start_time[i]
                print(f"Cfg {config_name} - Game {i}: no moves, game done.")
                continue

            board = boards[i]
            root = roots[i]

            # Time per move (MCTS + state step + bookkeeping)
            t_start = time.perf_counter()

            move, root = mcts_search(
                root_state=board,
                root_node=root,
                iterations=iters,
                depth=depth,
                the_c=c,
                em_rw=em_rwrd,
            )

            if move is None:
                done_flags[i] = True
                game_end_move[i] = move_counts[i]
                t_end = time.perf_counter()
                dt = t_end - t_start
                all_move_times.append(dt)
                move_times_per_game[i].append(dt)
                game_total_time[i] = time.perf_counter() - game_start_time[i]
                print(f"Cfg {config_name} - Game {i}: mcts_srch returned None")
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
                        f"Config {config_name} - Game {i}: "
                        f"new max tile {current_max} on move #{move_counts[i]}"
                    )
                max_tiles[i] = current_max

            # Check win condition (2048 tile reached on this move)
            if gained >= 2048 or current_max >= 2048:
                if not game_won[i]:
                    print(
                        f"Config {config_name} - Game {i}: "
                        f"CONGRATULATIONS (reached 2048 tile!)"
                    )
                game_won[i] = True

            if done:
                done_flags[i] = True
                game_end_move[i] = move_counts[i]
                game_total_time[i] = time.perf_counter() - game_start_time[i]
                print(
                    f"Config {config_name} - Game {i}: "
                    f"No more moves, simulation finished."
                )

    # Compute per-game stats rows
    rows = []

    for i in range(NUM_GAMES):
        # Total time for this game: if somehow not set, compute now
        if game_total_time[i] == 0.0:
            game_total_time[i] = time.perf_counter() - game_start_time[i]

        if move_times_per_game[i]:
            move_times = move_times_per_game[i]
            avg_move_time = sum(move_times) / len(move_times)
        else:
            avg_move_time = 0.0

        # Per-game row
        rows.append(
            {
                "row_type": "game",
                "config_name": config_name,
                "iters": iters,
                "depth": depth,
                "c": c,
                "em_rwrd": em_rwrd,
                "game_index": i,
                "score": total_scores[i],
                "max_tile": max_tiles[i],
                "moves": move_counts[i],
                "ended_on_move": game_end_move[i],
                "won": int(game_won[i]),
                "total_time_sec": game_total_time[i],
                "avg_move_time_sec": avg_move_time,
                # summary fields left blank for game rows
                "avg_score_config": "",
                "avg_moves_config": "",
                "avg_time_config_sec": "",
            }
        )

    # Config-level summary
    num_games_played = NUM_GAMES
    avg_score = (
        sum(total_scores) / num_games_played
        if num_games_played > 0
        else 0.0
    )
    avg_moves = (
        sum(move_counts) / num_games_played
        if num_games_played > 0
        else 0.0
    )
    avg_time = (
        sum(game_total_time) / num_games_played
        if num_games_played > 0
        else 0.0
    )

    summary_row = {
        "row_type": "config_summary",
        "config_name": config_name,
        "iters": iters,
        "depth": depth,
        "c": c,
        "em_rwrd": em_rwrd,
        "game_index": "",
        "score": "",
        "max_tile": "",
        "moves": "",
        "ended_on_move": "",
        "won": "",
        "total_time_sec": "",
        "avg_move_time_sec": "",
        "avg_score_config": avg_score,
        "avg_moves_config": avg_moves,
        "avg_time_config_sec": avg_time,
    }

    rows.append(summary_row)
    return rows


def main():
    # Load configuration dictionary
    with open(CFG_PATH, "r") as f:
        cfg_dict = json.load(f)

    all_rows = []

    for i in range(4):
        if i == 0:
            t = "def"
        else:
            t = f"sim{i}"

        if t not in cfg_dict:
            print(f"Warning: config '{t}' not found in cfg.json, skipping.")
            continue

        config_values = cfg_dict[t]
        rows_for_config = run_config(t, config_values)
        all_rows.extend(rows_for_config)

    # Write all results into one CSV
    fieldnames = [
        "row_type",           # "game" or "config_summary"
        "config_name",
        "iters",
        "depth",
        "c",
        "em_rwrd",
        "game_index",         # per-simulation index
        "score",              # per-game total score
        "max_tile",           # per-game max tile
        "moves",              # per-game moves played
        "ended_on_move",      # move index where game ended
        "won",                # 1 if 2048+ reached, else 0
        "total_time_sec",     # per-game total time
        "avg_move_time_sec",  # per-game avg time per move
        "avg_score_config",   # per-config avg score
        "avg_moves_config",   # per-config avg moves
        "avg_time_config_sec"  # per-config avg total time
    ]

    with open(CSV_OUT, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for row in all_rows:
            writer.writerow(row)

    print(f"\nAll results written to {CSV_OUT}")


if __name__ == "__main__":
    main()
