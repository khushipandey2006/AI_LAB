import math

ROWS = 6
COLS = 7
EMPTY = 0
HUMAN = 1
AI = 2


class Connect4:

    def __init__(self, search_depth=5):
        self.board = [[EMPTY for _ in range(COLS)] for _ in range(ROWS)]
        self.search_depth = search_depth

    def print_board(self):
        symbols = {EMPTY: ".", HUMAN: "O", AI: "X"}
        print("\n  0 1 2 3 4 5 6")
        print("  -------------")
        for row in self.board:
            print("| " + " ".join(symbols[cell] for cell in row) + " |")
        print("  -------------\n")

    def get_valid_columns(self):
        # Center-first ordering triggers alpha-beta cutoffs earlier
        order = [3, 2, 4, 1, 5, 0, 6]
        return [col for col in order if self.board[0][col] == EMPTY]

    def get_next_open_row(self, col):
        for r in range(ROWS - 1, -1, -1):
            if self.board[r][col] == EMPTY:
                return r
        return None

    def drop_piece(self, row, col, piece):
        self.board[row][col] = piece

    def undo_piece(self, row, col):
        self.board[row][col] = EMPTY

    def check_winner(self, piece):
        # Horizontal
        for r in range(ROWS):
            for c in range(COLS - 3):
                if all(self.board[r][c + i] == piece for i in range(4)):
                    return True
        # Vertical
        for r in range(ROWS - 3):
            for c in range(COLS):
                if all(self.board[r + i][c] == piece for i in range(4)):
                    return True
        # Positive diagonal
        for r in range(ROWS - 3):
            for c in range(COLS - 3):
                if all(self.board[r + i][c + i] == piece for i in range(4)):
                    return True
        # Negative diagonal
        for r in range(3, ROWS):
            for c in range(COLS - 3):
                if all(self.board[r - i][c + i] == piece for i in range(4)):
                    return True
        return False

    def evaluate_window(self, window, piece):
        score = 0
        opp_piece = HUMAN if piece == AI else AI

        if window.count(piece) == 4:
            score += 100
        elif window.count(piece) == 3 and window.count(EMPTY) == 1:
            score += 5
        elif window.count(piece) == 2 and window.count(EMPTY) == 2:
            score += 2

        if window.count(opp_piece) == 3 and window.count(EMPTY) == 1:
            score -= 4

        return score

    def score_position(self, piece):
        score = 0

        # Center column preference
        center_array = [self.board[r][COLS // 2] for r in range(ROWS)]
        score += center_array.count(piece) * 3

        # Horizontal
        for r in range(ROWS):
            for c in range(COLS - 3):
                window = [self.board[r][c + i] for i in range(4)]
                score += self.evaluate_window(window, piece)

        # Vertical
        for c in range(COLS):
            for r in range(ROWS - 3):
                window = [self.board[r + i][c] for i in range(4)]
                score += self.evaluate_window(window, piece)

        # Positive diagonal
        for r in range(ROWS - 3):
            for c in range(COLS - 3):
                window = [self.board[r + i][c + i] for i in range(4)]
                score += self.evaluate_window(window, piece)

        # Negative diagonal
        for r in range(3, ROWS):
            for c in range(COLS - 3):
                window = [self.board[r - i][c + i] for i in range(4)]
                score += self.evaluate_window(window, piece)

        return score

    def alphabeta(self, depth, alpha, beta, is_maximizing):
        valid_cols = self.get_valid_columns()
        is_terminal = (
            self.check_winner(AI)
            or self.check_winner(HUMAN)
            or len(valid_cols) == 0
        )

        if depth == 0 or is_terminal:
            if is_terminal:
                if self.check_winner(AI):
                    return None, 1_000_000 + depth
                elif self.check_winner(HUMAN):
                    return None, -1_000_000 - depth
                else:
                    return None, 0
            else:
                return None, self.score_position(AI)

        if is_maximizing:
            value = -math.inf
            best_col = valid_cols[0]
            for col in valid_cols:
                row = self.get_next_open_row(col)
                self.drop_piece(row, col, AI)
                _, new_score = self.alphabeta(depth - 1, alpha, beta, False)
                self.undo_piece(row, col)
                if new_score > value:
                    value = new_score
                    best_col = col
                alpha = max(alpha, value)
                if alpha >= beta:
                    break
            return best_col, value
        else:
            value = math.inf
            best_col = valid_cols[0]
            for col in valid_cols:
                row = self.get_next_open_row(col)
                self.drop_piece(row, col, HUMAN)
                _, new_score = self.alphabeta(depth - 1, alpha, beta, True)
                self.undo_piece(row, col)
                if new_score < value:
                    value = new_score
                    best_col = col
                beta = min(beta, value)
                if alpha >= beta:
                    break
            return best_col, value

    def get_human_move(self):
        valid = sorted(self.get_valid_columns())
        while True:
            try:
                col = int(input(f"Choose a column {valid}: "))
                if col in valid:
                    return col
                print("Column full or out of range. Pick another.")
            except ValueError:
                print("Please enter a valid integer (0-6).")

    def play(self):
        print("=== Connect 4 (You: O | AI: X) ===")
        first = (
            input("Do you want to go first? (y/n): ").strip().lower() == "y"
        )
        turn = "HUMAN" if first else "AI"

        self.print_board()

        while True:
            if turn == "HUMAN":
                col = self.get_human_move()
                row = self.get_next_open_row(col)
                self.drop_piece(row, col, HUMAN)
                self.print_board()
                if self.check_winner(HUMAN):
                    print("You win!")
                    break
                turn = "AI"
            else:
                print("AI is thinking...")
                col, score = self.alphabeta(
                    self.search_depth, -math.inf, math.inf, True
                )
                row = self.get_next_open_row(col)
                self.drop_piece(row, col, AI)
                print(f"AI dropped piece in column {col} (eval: {score}).")
                self.print_board()
                if self.check_winner(AI):
                    print("AI wins!")
                    break
                turn = "HUMAN"

            if len(self.get_valid_columns()) == 0:
                print("Board is full. It's a draw!")
                break


if __name__ == "__main__":
    # Increase search_depth to 6 for a stronger (slightly slower) AI
    game = Connect4(search_depth=5)
    game.play()