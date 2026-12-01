import math


class TicTacToe:

    def __init__(self):
        self.board = [" " for _ in range(9)]
        self.human = "O"
        self.ai = "X"

    def print_board(self):
        print()
        for r in range(3):
            row = self.board[r * 3 : (r + 1) * 3]
            display = [
                cell if cell != " " else str(r * 3 + c)
                for c, cell in enumerate(row)
            ]
            print(" " + " | ".join(display))
            if r < 2:
                print("---+---+---")
        print()

    def available_moves(self):
        return [i for i, spot in enumerate(self.board) if spot == " "]

    def check_winner(self, player):
        win_conditions = [
            [0, 1, 2], [3, 4, 5], [6, 7, 8],  # Rows
            [0, 3, 6], [1, 4, 7], [2, 5, 8],  # Columns
            [0, 4, 8], [2, 4, 6],             # Diagonals
        ]
        return any(
            all(self.board[i] == player for i in cond) for cond in win_conditions
        )

    def is_full(self):
        return " " not in self.board

    def alphabeta(self, depth, alpha, beta, is_maximizing):
        if self.check_winner(self.ai):
            return 10 - depth
        if self.check_winner(self.human):
            return depth - 10
        if self.is_full():
            return 0

        if is_maximizing:
            max_eval = -math.inf
            for move in self.available_moves():
                self.board[move] = self.ai
                eval_score = self.alphabeta(depth + 1, alpha, beta, False)
                self.board[move] = " "
                max_eval = max(max_eval, eval_score)
                alpha = max(alpha, eval_score)
                if beta <= alpha:
                    break
            return max_eval
        else:
            min_eval = math.inf
            for move in self.available_moves():
                self.board[move] = self.human
                eval_score = self.alphabeta(depth + 1, alpha, beta, True)
                self.board[move] = " "
                min_eval = min(min_eval, eval_score)
                beta = min(beta, eval_score)
                if beta <= alpha:
                    break
            return min_eval

    def get_best_move(self):
        best_score = -math.inf
        best_move = None
        for move in self.available_moves():
            self.board[move] = self.ai
            score = self.alphabeta(0, -math.inf, math.inf, False)
            self.board[move] = " "
            if score > best_score:
                best_score = score
                best_move = move
        return best_move

    def get_human_move(self):
        valid = self.available_moves()
        while True:
            try:
                move = int(input(f"Enter your move {valid}: "))
                if move in valid:
                    return move
                print("Invalid square. Choose an available number.")
            except ValueError:
                print("Please enter a valid integer.")

    def play(self):
        print("=== Tic-Tac-Toe (You: O | AI: X) ===")
        first = input("Do you want to go first? (y/n): ").strip().lower() == "y"
        turn = "HUMAN" if first else "AI"

        self.print_board()

        while True:
            if turn == "HUMAN":
                move = self.get_human_move()
                self.board[move] = self.human
                self.print_board()
                if self.check_winner(self.human):
                    print("You win!")
                    break
                turn = "AI"
            else:
                print("AI is thinking...")
                move = self.get_best_move()
                self.board[move] = self.ai
                print(f"AI placed X at square {move}.")
                self.print_board()
                if self.check_winner(self.ai):
                    print("AI wins!")
                    break
                turn = "HUMAN"

            if self.is_full():
                print("It's a draw!")
                break


if __name__ == "__main__":
    game = TicTacToe()
    game.play()