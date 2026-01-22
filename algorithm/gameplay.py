from algorithm.the_mcst import MCTSNode, rollout
from algorithm.the_game import step_state
import algorithm.the_cfg as the_cfg
import copy
import random

dpth = the_cfg.DEPTH
em_rwrd = the_cfg.EMPTY_REWARD
the_c = the_cfg.C


def mcts_search(
    root_state,
    root_node=None,
    iterations=the_cfg.ITERS,
    depth=dpth,
    em_rw=em_rwrd,
    the_c=the_c
):

    if root_node is not None and root_node.state == root_state:
        root = root_node
    else:
        root = MCTSNode(root_state)

    for _ in range(iterations):
        node = root
        state = copy.deepcopy(root_state)

        while node.untried_moves == [] and node.children:
            node = node.ucb1_child(the_c)
            state, _, _ = step_state(state, node.move)

        if node.untried_moves:
            # pick untried move
            m = random.choice(node.untried_moves)
            node.untried_moves.remove(m)
            # save move to the board
            state, _, _ = step_state(state, m)
            # save the new state after m as a child
            child = MCTSNode(state, parent=node, move=m)
            node.children.append(child)
            # we rollout on this node
            node = child

        # runs the simulated actions
        reward = rollout(state, depth, em_rw)

        # backpropagation
        while node is not None:
            node.visits += 1
            node.total_reward += reward
            node = node.parent

    if not root.children:
        return None
    best_child = max(root.children, key=lambda c: c.visits)
    return best_child.move, root


def reuse_root(old_root, move_played, new_board):

    if old_root is None:
        return None

    for child in old_root.children:
        if child.move == move_played and child.state == new_board:
            child.parent = None
            return child

    return None
