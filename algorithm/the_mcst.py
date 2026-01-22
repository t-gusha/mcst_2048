from algorithm.the_game import legal_moves, can_move, step_state
import algorithm.the_cfg as the_cfg
import math
import copy
import random

dpth = the_cfg.DEPTH
c_cf = the_cfg.C
empt_rwrd = the_cfg.EMPTY_REWARD
mx_pos_rwrd = the_cfg.MAX_POS_RWRD
size = the_cfg.SZ
mono_rwrd = the_cfg.MONO_RWRD


# how we remember what has been explored
class MCTSNode:
    def __init__(self, state, parent=None, move=None):
        self.state = copy.deepcopy(state)  # how the board looks like
        self.parent = parent  # pointer to node above
        self.move = move  # what moves were taken to get here
        self.children = []  # objects that have been expanded
        self.visits = 0  # how many times this node has been visited
        self.total_reward = 0.0  # sum of rewards that passed through this node
        self.untried_moves = legal_moves(state)  # possible legal moves
        # when move explored it gets removed
        # once its empty ndoe is fully explored

    def is_terminal(self):
        return not can_move(self.state)
        # is the game over?

    # which child is best to move to
    # Upper Confidence Bound - how we measure success
    # c - exploration constant - direct rel with explo
    '''
    ucb will be equal to exploration and exploitation scores combined
    as c increases the model explores more,
        takes more risks, tries newer combinations
    as c decreases the model doesn't risk,
        uses the paths that have been proven to be reliable
    '''
    def ucb1_child(self, c=c_cf):
        best = None  # initializes the best choice
        best_score = float("-inf")  # best score is negative infinity
        for child in self.children:
            if child.visits == 0:  # if node wasn't visited
                ucb = float("inf")  # make the reward infinite -> must explore
            else:
                # how good is this avg node
                exploit = child.total_reward / child.visits
                # c - should we explore more or less
                explore = c * math.sqrt(
                    math.log(max(1, self.visits)) / child.visits
                )
                # how good is it?
                ucb = exploit + explore
            # keep the best node/path
            if ucb > best_score:
                best_score = ucb
                best = child
        return best


'''
rollout is the simulation
tries one move, then tries the rest of the possibilities
'''


def evaluate_state(state,
                   em_rew=empt_rwrd,
                   mx_pos_rew=mx_pos_rwrd):
    max_tile = 0
    empty = 0
    sum_tiles = 0

    for row in state:
        for v in row:
            sum_tiles += v
            if v == 0:
                empty += 1
            if v > max_tile:
                max_tile = v

    # mx_pos = 1 if state[0][0] == max_tile else 0

    reward = (
        sum_tiles
        # empty * em_rew +
        # mx_pos * max_tile
    )
    return reward, max_tile


def rollout(state, max_depth=dpth, em_rwrd=empt_rwrd, mx_pos_rew=mx_pos_rwrd):
    depth = 0
    cur = copy.deepcopy(state)
    while can_move(cur) and depth < max_depth:
        moves = legal_moves(cur)  # find all legal moves
        if not moves:  # if there is none end rollout
            break
        # m = random.choice(moves)  # choose a random move
        # prefer down and left bcs of common strategy
        prefs = [2, 3, 1, 0]  # 2 is down & 3 is left
        good_ms = [m for m in prefs if m in moves]

        if good_ms and random.random() < 0.7:
            m = random.choice(good_ms[:2])
        else:
            m = random.choice(moves)

        # apply moves, add tile, check game over
        cur, _, done = step_state(cur, m)
        if done:
            break
        depth += 1

    reward, _ = evaluate_state(cur, em_rwrd, mx_pos_rew)
    return reward
