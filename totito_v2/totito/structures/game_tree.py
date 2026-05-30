from structures.nodes import TreeNode
from structures.linear import Stack, Queue


EMPTY = ' '
PLAYER_X = 'X'
PLAYER_O = 'O'


def _check_winner(board):
    wins = [
        (0,1,2),(3,4,5),(6,7,8),
        (0,3,6),(1,4,7),(2,5,8),
        (0,4,8),(2,4,6)
    ]
    for a,b,c in wins:
        if board[a] != EMPTY and board[a] == board[b] == board[c]:
            return board[a]
    return None


def _is_full(board):
    for cell in board:
        if cell == EMPTY:
            return False
    return True


def _tuple_to_key(board):
    return ''.join(board)


class GameTree:
    def __init__(self):
        self.root = None
        self.node_count = 0
        self._node_map = {}

    def build(self):
        empty_board = tuple([EMPTY] * 9)
        self.root = TreeNode(empty_board, move=None, player=None)
        self.node_count = 1
        self._node_map[_tuple_to_key(empty_board)] = self.root

        q = Queue()
        q.enqueue((self.root, PLAYER_X))

        while not q.is_empty():
            node, current_player = q.dequeue()
            board = node.board_state

            if _check_winner(board) is not None or _is_full(board):
                continue

            for pos in range(9):
                if board[pos] == EMPTY:
                    new_board = tuple(
                        current_player if i == pos else board[i]
                        for i in range(9)
                    )
                    child = TreeNode(new_board, move=pos, player=current_player)
                    child.weight = 1.0
                    node.add_child(child)
                    self.node_count += 1
                    key = _tuple_to_key(new_board)
                    self._node_map[key] = child
                    next_player = PLAYER_O if current_player == PLAYER_X else PLAYER_X
                    q.enqueue((child, next_player))

    def get_node(self, board):
        key = _tuple_to_key(board)
        return self._node_map.get(key, None)

    def get_best_move(self, board, player):
        node = self.get_node(board)
        if node is None:
            return None

        best_move = None
        best_score = -1.0

        child = node.children
        while child is not None:
            if child.player == player:
                score = child.weight
                if child.visits > 0:
                    win_rate = (child.wins + 0.5) / (child.visits + 1)
                    score = child.weight * (1 + win_rate)

                if score > best_score:
                    best_score = score
                    best_move = child.move
            child = child.next_sibling

        if best_move is None:
            preferred = [4, 0, 2, 6, 8, 1, 3, 5, 7]
            for pos in preferred:
                if board[pos] == EMPTY:
                    return pos
        return best_move

    def update_weights(self, move_path, result, ai_player='O'):
        for board_state, move, player in move_path:
            node = self.get_node(board_state)
            if node is None:
                continue
            child = node.children
            while child is not None:
                if child.move == move and child.player == player:
                    child.visits += 1
                    if result == ai_player:
                        child.wins += 1
                        child.weight = min(child.weight * 1.15, 10.0)
                    elif result == 'draw':
                        child.draws += 1
                        child.weight = min(child.weight * 1.02, 10.0)
                    else:
                        child.losses += 1
                        child.weight = max(child.weight * 0.85, 0.01)
                    break
                child = child.next_sibling

    def reset_weights(self):
        q = Queue()
        q.enqueue(self.root)
        while not q.is_empty():
            node = q.dequeue()
            if node is None:
                continue
            node.weight = 1.0
            node.wins = 0
            node.losses = 0
            node.draws = 0
            node.visits = 0
            child = node.children
            while child is not None:
                q.enqueue(child)
                child = child.next_sibling

    def get_node_count(self):
        return self.node_count

    def get_subtree_nodes(self, board, max_depth=2):
        node = self.get_node(board)
        if node is None:
            return [], []

        nodes_info = []
        edges_info = []

        q = Queue()
        q.enqueue((node, 0, id(node)))

        while not q.is_empty():
            current, depth, nid = q.dequeue()
            board_str = _tuple_to_key(current.board_state)
            nodes_info.append((nid, board_str, current.move, current.player, current.weight))

            if depth < max_depth:
                child = current.children
                while child is not None:
                    cid = id(child)
                    edges_info.append((nid, cid))
                    q.enqueue((child, depth + 1, cid))
                    child = child.next_sibling

        return nodes_info, edges_info
