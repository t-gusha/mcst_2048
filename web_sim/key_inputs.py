from .driver_init import get_driver
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.common.action_chains import ActionChains
import time


def press_key(key, driver=get_driver()):
    ActionChains(driver).send_keys(key).perform()
    time.sleep(0.1)


def move_up():
    press_key(Keys.ARROW_UP)


def move_down():
    press_key(Keys.ARROW_DOWN)


def move_left():
    press_key(Keys.ARROW_LEFT)


def move_right():
    press_key(Keys.ARROW_RIGHT)
