"""
Tic Tac Toe Player
"""

import math

X = "X"
O = "O"
EMPTY = None


def initial_state():
    """
    Returns starting state of the board.
    """
    return [[EMPTY, EMPTY, EMPTY],
            [EMPTY, EMPTY, EMPTY],
            [EMPTY, EMPTY, EMPTY]]



def player(board):
    """
    Returns player who has the next turn on a board.
    """
    x_count = sum(row.count(X) for row in board)
    o_count = sum(row.count(O) for row in board)
    return X if x_count <= o_count else O


def actions(board):
    """
    Returns set of all possible actions (i, j) available on the board.
    """

    possible_actions = set()
    for i in range(3):
        for j in range(3):
            if board[i][j] is EMPTY:
                possible_actions.add((i, j))
    return possible_actions


def result(board, action):
    """
    Returns the board that results from making move (i, j) on the board.
    """
    if action not in actions(board):
        raise NameError('not a valid action')
    i, j = action
    board_copy = [x[:] for x in board]
    board_copy[i][j] = player(board_copy)
    return board_copy


def winner(board):
    """
    Returns the winner of the game, if there is one.
    """
    potential_wins = [[]]

    for i in range(3):
        r_temp = []
        c_temp = []
        for j in range(3):
            if not board[i][j] is EMPTY:
                r_temp.append(board[i][j])
            if not board[j][i] is EMPTY:
                c_temp.append(board[j][i])
        if len(r_temp) == 3:
            potential_wins.append(r_temp)
        if len(c_temp) == 3:
            potential_wins.append(c_temp)
    r_l_diag = [board[i][i] for i in range(3) if board[i][i] != EMPTY]
    l_r_diag = [board[i][3-1-i] for i in range(3) if board[i][3-1-i] != EMPTY]

    if len(r_l_diag) == 3:
        potential_wins.append(r_l_diag)
    if len(l_r_diag) == 3:
        potential_wins.append(l_r_diag)

    wins = [p for p in potential_wins if len(set(p)) == 1]

    if len(wins) > 0:
        x_wins = [w for w in wins if X in w]
        o_wins = [o for o in wins if O in o]

        if x_wins > o_wins:
            return X
        elif o_wins > x_wins:
            return O

    return None

def terminal(board):
    """
    Returns True if game is over, False otherwise.
    """
    if winner(board) is not None:
        return True
    if len(actions(board)) < 1:
        return True
    return False


def utility(board):
    """
    Returns 1 if X has won the game, -1 if O has won, 0 otherwise.
    """
    game_won = winner(board)
    if game_won == X:
        return 1
    elif game_won == O:
        return -1
    else:
        return 0

def minimax(board):
    """
    Returns the optimal action for the current player on the board.
    """
    if terminal(board):
        return None
    is_maximising = (player(board) == X)
    best_val = -math.inf if is_maximising else +math.inf
    best_move = None

    for i, j in actions(board):
        value = play_to_end(result(board, (i,j)), not is_maximising, -math.inf, +math.inf, 1)
        if is_maximising and value > best_val:
            best_val, best_move = value, (i,j)
        elif not is_maximising and value < best_val:
            best_val, best_move = value, (i, j)

    return best_move


def play_to_end(board, is_maximising, alpha, beta, depth):
    """
    Recurse board to find best play.

    I kept the heuristic simple, but it works in my testing
    """
    if terminal(board):
        u = utility(board)
        if u > 0:
            return u * 10 - depth
        elif u < 0:
            return u * 10 + depth
        else:
            return 0
    if is_maximising:
        value = -math.inf
        for action in actions(board):
            value = max(value, play_to_end(result(board, action), False, alpha, beta, depth + 1))
            alpha = max(alpha, value)
            if alpha >= beta:
                break
        return value
    else:
        value = +math.inf
        for action in actions(board):
            value = min(value, play_to_end(result(board, action), True, alpha, beta, depth + 1))
            beta = min(beta, value)
            if alpha >= beta:
                break
        return value