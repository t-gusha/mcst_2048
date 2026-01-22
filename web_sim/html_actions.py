from algorithm.the_game import can_move
from algorithm.gameplay import mcts_search, reuse_root
from algorithm.the_mcst import evaluate_state
import algorithm.the_cfg as cfg
from .key_inputs import move_down, move_left, move_right, move_up
from .driver_init import get_driver

from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.by import By


def restart(d):
    restart_button = WebDriverWait(d, 10).until(
        EC.element_to_be_clickable((By.CLASS_NAME, "restart-button"))
    )
    restart_button.click()


def try_again(d):
    try_again_btn = WebDriverWait(d, 10).until(
        EC.element_to_be_clickable((By.CLASS_NAME, "retry-button"))
    )
    try_again_btn.click()


def read_board(driver=get_driver()):
    board = [[0] * cfg.SZ for _ in range(cfg.SZ)]

    tiles = driver.find_elements(By.CSS_SELECTOR, ".tile-container .tile")
    for tile in tiles:
        classes = tile.get_attribute("class").split()

        value = None
        row = None
        col = None

        for cls in classes:
            if cls.startswith("tile-") and cls[5:].isdigit():
                value = int(cls[5:])

            if cls.startswith("tile-position-"):
                parts = cls.split("-")
                col = int(parts[2]) - 1
                row = int(parts[3]) - 1

        if value is not None and row is not None and col is not None:
            if value > board[row][col]:
                board[row][col] = value

    return board


def win_detected(driver=get_driver()):
    try:
        msg = driver.find_element(By.CLASS_NAME, "game-message")
        if "game-won" in msg.get_attribute("class"):
            return True
    except Exception:
        pass
    return False


def play_one_game():
    root = None
    move_count = 0
    driver = get_driver()

    while True:

        game_container = WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.CLASS_NAME, "game-container"))
        )
        game_container.click()
        board = read_board()

        if win_detected():
            print("WIN POPUP DETECTED!")
            keep_btn = driver.find_element(
                By.CLASS_NAME, "keep-playing-button"
                )
            keep_btn.click()
            break

        if not can_move(board):
            print("No more moves from logic.")
            break

        move, root = mcts_search(
            root_state=board,
            root_node=root,
            iterations=cfg.ITERS
        )

        if move is None:
            print("MCTS returned no move.")
            break

        # map move index to arrow key
        if move == 0:
            move_up()
        elif move == 1:
            move_right()
        elif move == 2:
            move_down()
        elif move == 3:
            move_left()
        else:
            print("Unknown move:", move)
            break

        move_count += 1

        new_board = read_board(driver)
        root = reuse_root(root, move, new_board)

        try:
            retry_btn = driver.find_element(By.CLASS_NAME, "retry-button")
            if retry_btn.is_displayed():
                print("Game over overlay detected.")
                break
        except Exception:
            pass

    print("Game finished after", move_count, "moves.")
    final_board = read_board(driver)
    _, max_tile = evaluate_state(final_board)
    print("Final max tile on screen:", max_tile)

    return max_tile
