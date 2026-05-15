import sys
import math

# ============================================================
# Constants - Game Settings
# ============================================================
ROWS = 6
COLS = 7
EMPTY = 0
PLAYER = 1
AI = 2

# Terminal colors for display
RED = "\033[91m"
YELLOW = "\033[93m"
RESET = "\033[0m"
BOLD = "\033[1m"
DIM = "\033[2m"
CYAN = "\033[96m"


# ============================================================
# Class 1: Board
# Handles all operations related to the game board
# ============================================================
class Board:
    def __init__(self):
        """Initialize an empty 6x7 board."""
        self.grid = [[EMPTY] * COLS for _ in range(ROWS)]

    def drop_piece(self, row, col, piece):
        """Place a piece on the board at the given row and column."""
        self.grid[row][col] = piece

    def is_valid_location(self, col):
        """Check if a column is valid and not full."""
        return 0 <= col < COLS and self.grid[0][col] == EMPTY

    def get_next_open_row(self, col):
        """Return the lowest empty row in a given column."""
        for r in range(ROWS - 1, -1, -1):
            if self.grid[r][col] == EMPTY:
                return r
        return -1

    def get_valid_locations(self):
        """Return list of columns that are not full."""
        return [c for c in range(COLS) if self.is_valid_location(c)]

    def winning_move(self, piece):
        """Check if the given piece has 4 in a row (horizontal, vertical, diagonal)."""
        # Horizontal
        for r in range(ROWS):
            for c in range(COLS - 3):
                if all(self.grid[r][c + i] == piece for i in range(4)):
                    return True
        # Vertical
        for r in range(ROWS - 3):
            for c in range(COLS):
                if all(self.grid[r + i][c] == piece for i in range(4)):
                    return True
        # Diagonal /
        for r in range(3, ROWS):
            for c in range(COLS - 3):
                if all(self.grid[r - i][c + i] == piece for i in range(4)):
                    return True
        # Diagonal \
        for r in range(ROWS - 3):
            for c in range(COLS - 3):
                if all(self.grid[r + i][c + i] == piece for i in range(4)):
                    return True
        return False

    def copy(self):
        """Return a deep copy of the board."""
        new_board = Board()
        new_board.grid = [row[:] for row in self.grid]
        return new_board

    def print_board(self):
        """Display the board in the terminal with colors."""
        print()
        print(BOLD + CYAN + "  " + "   ".join(str(i + 1) for i in range(COLS)) + RESET)
        print(DIM + "  " + "---+" * (COLS - 1) + "---" + RESET)
        for r in range(ROWS):
            row_str = "  "
            for c in range(COLS):
                cell = self.grid[r][c]
                if cell == PLAYER:
                    row_str += RED + "●" + RESET
                elif cell == AI:
                    row_str += YELLOW + "●" + RESET
                else:
                    row_str += DIM + "·" + RESET
                if c < COLS - 1:
                    row_str += DIM + " │ " + RESET
            print(row_str)
        print(DIM + "  " + "---+" * (COLS - 1) + "---" + RESET)
        print()


# ============================================================
# Class 2: AIPlayer
# Contains the Minimax algorithm with Alpha-Beta Pruning
# ============================================================
class AIPlayer:
    def __init__(self, depth):
        """Initialize AI with a given search depth (difficulty level)."""
        self.depth = depth

    def _score_window(self, window, piece):
        """Score a window of 4 cells for the given piece."""
        opp = PLAYER if piece == AI else AI
        score = 0
        if window.count(piece) == 4:
            score += 100
        elif window.count(piece) == 3 and window.count(EMPTY) == 1:
            score += 5
        elif window.count(piece) == 2 and window.count(EMPTY) == 2:
            score += 2
        if window.count(opp) == 3 and window.count(EMPTY) == 1:
            score -= 4
        return score

    def _score_position(self, board, piece):
        """Evaluate the entire board and return a score for the given piece."""
        score = 0
        # Prefer centre column
        centre = [board.grid[r][COLS // 2] for r in range(ROWS)]
        score += centre.count(piece) * 3

        # Horizontal windows
        for r in range(ROWS):
            for c in range(COLS - 3):
                window = [board.grid[r][c + i] for i in range(4)]
                score += self._score_window(window, piece)
        # Vertical windows
        for r in range(ROWS - 3):
            for c in range(COLS):
                window = [board.grid[r + i][c] for i in range(4)]
                score += self._score_window(window, piece)
        # Diagonal / windows
        for r in range(3, ROWS):
            for c in range(COLS - 3):
                window = [board.grid[r - i][c + i] for i in range(4)]
                score += self._score_window(window, piece)
        # Diagonal \ windows
        for r in range(ROWS - 3):
            for c in range(COLS - 3):
                window = [board.grid[r + i][c + i] for i in range(4)]
                score += self._score_window(window, piece)
        return score

    def _is_terminal(self, board):
        """Check if the game has reached a terminal state (win or draw)."""
        return (
            board.winning_move(PLAYER)
            or board.winning_move(AI)
            or not board.get_valid_locations()
        )

    def _minimax(self, board, depth, alpha, beta, maximising):
        """
        Minimax algorithm with Alpha-Beta Pruning.
        - maximising=True  : AI is choosing the best move
        - maximising=False : simulating the player's best move
        Returns (best_column, score)
        """
        valid_locations = board.get_valid_locations()
        terminal = self._is_terminal(board)

        # Base cases
        if terminal:
            if board.winning_move(AI):
                return None, 10_000_000
            elif board.winning_move(PLAYER):
                return None, -10_000_000
            else:
                return None, 0
        if depth == 0:
            return None, self._score_position(board, AI)

        best_col = valid_locations[len(valid_locations) // 2]

        if maximising:
            value = -math.inf
            for col in valid_locations:
                row = board.get_next_open_row(col)
                b_copy = board.copy()
                b_copy.drop_piece(row, col, AI)
                _, new_score = self._minimax(b_copy, depth - 1, alpha, beta, False)
                if new_score > value:
                    value = new_score
                    best_col = col
                alpha = max(alpha, value)
                if alpha >= beta:
                    break
            return best_col, value
        else:
            value = math.inf
            for col in valid_locations:
                row = board.get_next_open_row(col)
                b_copy = board.copy()
                b_copy.drop_piece(row, col, PLAYER)
                _, new_score = self._minimax(b_copy, depth - 1, alpha, beta, True)
                if new_score < value:
                    value = new_score
                    best_col = col
                beta = min(beta, value)
                if alpha >= beta:
                    break
            return best_col, value

    def choose_move(self, board):
        """Public method - returns the best column for the AI to play."""
        col, _ = self._minimax(board, self.depth, -math.inf, math.inf, True)
        return col


# ============================================================
# Class 3: Game
# Controls the game flow and user interaction
# ============================================================
class Game:
    def __init__(self):
        """Initialize the game with a board and AI player."""
        self.board = Board()
        self.ai = None
        self.game_over = False
        self.turn = PLAYER

    def _show_banner(self):
        """Display the game title banner."""
        print()
        print(BOLD + "╔══════════════════════════╗")
        print("║      CONNECT  FOUR       ║")
        print("╚══════════════════════════╝" + RESET)
        print()
        print(
            f"  You are {RED + BOLD}● Red{RESET}  |  AI is {YELLOW + BOLD}● Yellow{RESET}"
        )
        print("  Drop a piece by entering a column number (1–7).")
        print("  First to connect four in a row wins!")
        print()

    def _choose_difficulty(self):
        """Ask the player to choose a difficulty level and set AI depth."""
        difficulty_map = {"1": 3, "2": 5, "3": 7}
        print("  Difficulty:  1 = Easy   2 = Medium   3 = Hard")
        while True:
            choice = (
                input(
                    BOLD + "  Choose difficulty (1/2/3) [default 2]: " + RESET
                ).strip()
                or "2"
            )
            if choice in difficulty_map:
                return difficulty_map[choice]
            print("  Please enter 1, 2, or 3.")

    def _get_player_col(self):
        """Ask the player to enter a valid column number."""
        while True:
            try:
                col = int(input(BOLD + RED + "Your turn (1–7): " + RESET)) - 1
                if self.board.is_valid_location(col):
                    return col
                else:
                    print("  Column full or out of range. Try again.")
            except (ValueError, KeyboardInterrupt):
                print("  Please enter a number between 1 and 7.")

    def run(self):
        """Main game loop - runs the full game from start to finish."""
        self._show_banner()
        depth = self._choose_difficulty()
        self.ai = AIPlayer(depth)
        self.board.print_board()

        while not self.game_over:
            if self.turn == PLAYER:
                col = self._get_player_col()
                row = self.board.get_next_open_row(col)
                self.board.drop_piece(row, col, PLAYER)
                self.board.print_board()
                if self.board.winning_move(PLAYER):
                    print(BOLD + RED + "  You win! Congratulations!" + RESET)
                    self.game_over = True
                elif not self.board.get_valid_locations():
                    print(BOLD + "  It's a draw!" + RESET)
                    self.game_over = True
                self.turn = AI
            else:
                print(YELLOW + "  AI is thinking..." + RESET)
                col = self.ai.choose_move(self.board)
                row = self.board.get_next_open_row(col)
                self.board.drop_piece(row, col, AI)
                self.board.print_board()
                if self.board.winning_move(AI):
                    print(BOLD + YELLOW + "  AI wins! Better luck next time." + RESET)
                    self.game_over = True
                elif not self.board.get_valid_locations():
                    print(BOLD + "  It's a draw!" + RESET)
                    self.game_over = True
                self.turn = PLAYER

        print()
        play_again = input("  Play again? (y/n): ").strip().lower()
        if play_again == "y":
            Game().run()
        else:
            print("  Thanks for playing!\n")
            sys.exit(0)


# ============================================================
# Entry Point
# ============================================================
if __name__ == "__main__":
    try:
        Game().run()
    except KeyboardInterrupt:
        print("\n\n  Game exited. Goodbye!\n")
        sys.exit(0)
