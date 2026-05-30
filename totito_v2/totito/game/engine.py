from structures.linear import LinkedList, Stack
from structures.game_tree import GameTree, _check_winner, _is_full, EMPTY, PLAYER_X, PLAYER_O
import random


class GameRecord:
    def __init__(self, game_id, winner, total_moves, final_board, move_count_to_win=0):
        self.game_id = game_id
        self.winner = winner
        self.total_moves = total_moves
        self.final_board = final_board
        self.move_count_to_win = move_count_to_win
        self.summary = self._build_summary()

    def _build_summary(self):
        if self.winner == 'draw':
            return f"Empate en {self.total_moves} movimientos"
        elif self.winner == PLAYER_X:
            return f"Humano (X) ganó en {self.total_moves} movimientos"
        else:
            return f"IA (O) ganó en {self.total_moves} movimientos"


class TotitoGame:
    def __init__(self, game_tree: GameTree):
        self.game_tree = game_tree
        self.board = [EMPTY] * 9
        self.current_player = PLAYER_X
        self.move_path = LinkedList()
        self.game_over = False
        self.winner = None
        self.move_count = 0
        self.game_id = None

    def reset(self, game_id):
        self.board = [EMPTY] * 9
        self.current_player = PLAYER_X
        self.move_path = LinkedList()
        self.game_over = False
        self.winner = None
        self.move_count = 0
        self.game_id = game_id

    def get_board_tuple(self):
        return tuple(self.board)

    def is_valid_move(self, pos):
        return 0 <= pos <= 8 and self.board[pos] == EMPTY and not self.game_over

    def make_move(self, pos):
        if not self.is_valid_move(pos):
            return False

        board_before = self.get_board_tuple()
        self.board[pos] = self.current_player
        self.move_count += 1
        self.move_path.append((board_before, pos, self.current_player))

        winner = _check_winner(self.get_board_tuple())
        if winner:
            self.game_over = True
            self.winner = winner
        elif _is_full(self.get_board_tuple()):
            self.game_over = True
            self.winner = 'draw'
        else:
            self.current_player = PLAYER_O if self.current_player == PLAYER_X else PLAYER_X

        return True

    def get_ai_move(self):
        board_tuple = self.get_board_tuple()

        for pos in range(9):
            if board_tuple[pos] == EMPTY:
                test = tuple(PLAYER_O if i == pos else board_tuple[i] for i in range(9))
                if _check_winner(test) == PLAYER_O:
                    return pos

        for pos in range(9):
            if board_tuple[pos] == EMPTY:
                test = tuple(PLAYER_X if i == pos else board_tuple[i] for i in range(9))
                if _check_winner(test) == PLAYER_X:
                    return pos

        best = self.game_tree.get_best_move(board_tuple, PLAYER_O)
        if best is not None:
            return best

        preferred = [4, 0, 2, 6, 8, 1, 3, 5, 7]
        for pos in preferred:
            if board_tuple[pos] == EMPTY:
                return pos
        return None

    def finalize(self):
        if self.winner:
            self.game_tree.update_weights(
                self.move_path.to_python_list(),
                self.winner,
                ai_player=PLAYER_O
            )
        record = GameRecord(
            game_id=self.game_id,
            winner=self.winner,
            total_moves=self.move_count,
            final_board=self.get_board_tuple(),
            move_count_to_win=self.move_count
        )
        return record

    def get_winning_cells(self):
        board = self.get_board_tuple()
        wins = [
            (0,1,2),(3,4,5),(6,7,8),
            (0,3,6),(1,4,7),(2,5,8),
            (0,4,8),(2,4,6)
        ]
        for combo in wins:
            a, b, c = combo
            if board[a] != EMPTY and board[a] == board[b] == board[c]:
                return combo
        return None


class AutoTrainer:
    def __init__(self, game_tree: GameTree):
        self.game_tree = game_tree
        self.iterations_to_win = 0

    def simulate_game(self, game_id, difficulty='smart'):
        board = [EMPTY] * 9
        current_player = PLAYER_X
        move_path = LinkedList()
        move_count = 0

        while True:
            board_tuple = tuple(board)
            winner = _check_winner(board_tuple)
            if winner or _is_full(board_tuple):
                break

            if difficulty == 'random' or current_player == PLAYER_X:
                available = [i for i in range(9) if board[i] == EMPTY]
                if not available:
                    break
                if random.random() < 0.4:
                    pos = self._smart_move(board_tuple, current_player)
                else:
                    pos = random.choice(available)
            else:
                pos = self.game_tree.get_best_move(board_tuple, PLAYER_O)
                if pos is None:
                    available = [i for i in range(9) if board[i] == EMPTY]
                    pos = random.choice(available) if available else None

            if pos is None:
                break

            move_path.append((board_tuple, pos, current_player))
            board[pos] = current_player
            move_count += 1
            current_player = PLAYER_O if current_player == PLAYER_X else PLAYER_X

        final_board = tuple(board)
        winner = _check_winner(final_board)
        result = winner if winner else 'draw'

        self.game_tree.update_weights(move_path.to_python_list(), result, ai_player=PLAYER_O)

        record = GameRecord(
            game_id=game_id,
            winner=result,
            total_moves=move_count,
            final_board=final_board
        )
        return record

    def _smart_move(self, board_tuple, player):
        opponent = PLAYER_O if player == PLAYER_X else PLAYER_X
        for pos in range(9):
            if board_tuple[pos] == EMPTY:
                test = tuple(player if i == pos else board_tuple[i] for i in range(9))
                if _check_winner(test) == player:
                    return pos
        for pos in range(9):
            if board_tuple[pos] == EMPTY:
                test = tuple(opponent if i == pos else board_tuple[i] for i in range(9))
                if _check_winner(test) == opponent:
                    return pos
        preferred = [4, 0, 2, 6, 8, 1, 3, 5, 7]
        for pos in preferred:
            if board_tuple[pos] == EMPTY:
                return pos
        return None

    def train(self, num_games, progress_callback=None):
        wins_x = 0
        wins_o = 0
        draws = 0
        first_win_iteration = None
        records = LinkedList()

        for i in range(num_games):
            game_id = f"AUTO-{i+1:04d}"
            record = self.simulate_game(game_id)
            records.append(record)

            if record.winner == PLAYER_X:
                wins_x += 1
            elif record.winner == PLAYER_O:
                wins_o += 1
                if first_win_iteration is None:
                    first_win_iteration = i + 1
            else:
                draws += 1

            if progress_callback and (i + 1) % max(1, num_games // 20) == 0:
                progress_callback(i + 1, num_games, wins_o, wins_x, draws)

        self.iterations_to_win = first_win_iteration or num_games

        stats = {
            'total': num_games,
            'wins_o': wins_o,
            'wins_x': wins_x,
            'draws': draws,
            'first_win_at': first_win_iteration,
            'win_rate': (wins_o / num_games * 100) if num_games > 0 else 0
        }
        return stats, records
