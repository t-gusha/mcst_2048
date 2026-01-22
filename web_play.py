
import time
import algorithm.the_cfg as cfg
from web_sim.html_actions import play_one_game, restart, try_again
from web_sim.driver_init import get_driver

SZ = cfg.SZ
driver = get_driver()

if __name__ == "__main__":
    try:
        restart(driver)
        time.sleep(0.5)
    except Exception:
        pass
    try:
        the_tile = 0
        while the_tile < 2048:
            the_tile = play_one_game()
            print(f"Game ended with max tile: {the_tile}")

            if the_tile >= 2048:
                print("Reached 2048. Stopping loop.")
                break

            print("Starting next game in 2s…")
            time.sleep(2)
            try_again(driver)
        print("Finished!")
        print("GREAT JOB, FINALLY WON!")

    except KeyboardInterrupt:
        print("\nManual stop received. Ending program.")
