import sys
import math

# ── Constants ────────────────────────────────────────────────────────────────

ROWS = 6
COLS = 7
EMPTY = 0
PLAYER = 1
AI = 2
WINDOW_LENGTH = 4

# ANSI colour codes for terminal output
RED    = "\033[91m"
YELLOW = "\033[93m"
CYAN   = "\033[96m"
BOLD   = "\033[1m"
DIM    = "\033[2m"
RESET  = "\033[0m"


# ── Board class ───────────────────────────────────────────────────────────────

class Board:
    """Represents the Connect 4 grid and all operations on it."""

    def __init__(self):
        """Initialise a blank 6×7 grid filled with EMPTY cells."""
        self.grid = [[EMPTY] * COLS for _ in range(ROWS)]

    def drop_piece(self, row, col, piece):
        """Place a piece (PLAYER or AI) at the given row and column."""
        self.grid[row][col] = piece

    def is_valid_location(self, col):
        """Return True if a piece can still be dropped into the given column."""
        return 0 <= col < COLS and self.grid[0][col] == EMPTY

    def get_next_open_row(self, col):
        """
        Return the lowest empty row index in the given column.
        Pieces fall from the bottom, so we scan from row ROWS-1 upward.
        Returns -1 if the column is full (should not happen after
        is_valid_location check).
        """
        for r in range(ROWS - 1, -1, -1):
            if self.grid[r][col] == EMPTY:
                return r
        return -1

    def get_valid_locations(self):
        """Return a list of column indices that still have room for a piece."""
        return [c for c in range(COLS) if self.is_valid_location(c)]

    def winning_move(self, piece):
        """
        Return True if the given piece has four in a row anywhere on the board.
        Checks all four directions: horizontal, vertical, and both diagonals.
        """
        # Horizontal check
        for r in range(ROWS):
            for c in range(COLS - 3):
                if all(self.grid[r][c + i] == piece for i in range(4)):
                    return True

        # Vertical check
        for r in range(ROWS - 3):
            for c in range(COLS):
                if all(self.grid[r + i][c] == piece for i in range(4)):
                    return True

        # Diagonal check (rising: /)
        for r in range(3, ROWS):
            for c in range(COLS - 3):
                if all(self.grid[r - i][c + i] == piece for i in range(4)):
                    return True

        # Diagonal check (falling: \)
        for r in range(ROWS - 3):
            for c in range(COLS - 3):
                if all(self.grid[r + i][c + i] == piece for i in range(4)):
                    return True

        return False

    def is_terminal(self):
        """
        Return True if the game is over — either a player has won or
        the board is completely full (draw).
        """
        return (
            self.winning_move(PLAYER)
            or self.winning_move(AI)
            or not self.get_valid_locations()
        )

    def copy(self):
        """Return a deep copy of this Board for use in the search tree."""
        new_board = Board()
        new_board.grid = [row[:] for row in self.grid]
        return new_board

    def print(self):
        """
        Render the board to the terminal with column numbers, dividers,
        and coloured pieces (red = PLAYER, yellow = AI, dim dot = EMPTY).
        """
        print()
        # Column number header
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


# ── AIPlayer class ────────────────────────────────────────────────────────────

class AIPlayer:
    """
    Minimax AI with alpha-beta pruning.
    The depth parameter controls how many moves ahead the AI looks;
    higher depth = stronger play but slower response.
    """

    def __init__(self, depth):
        """Store the search depth (difficulty level) for this AI instance."""
        self.depth = depth

    def _score_window(self, window, piece):
        """
        Score a list of four cells (a 'window') from the AI's perspective.

        Positive scores reward the AI's own threats; negative scores penalise
        the opponent's threats so the AI is motivated to block them.
        """
        opp = PLAYER if piece == AI else AI
        score = 0

        if window.count(piece) == 4:
            score += 100                              # four in a row — win
        elif window.count(piece) == 3 and window.count(EMPTY) == 1:
            score += 5                                # three with open space
        elif window.count(piece) == 2 and window.count(EMPTY) == 2:
            score += 2                                # two with open space

        if window.count(opp) == 3 and window.count(EMPTY) == 1:
            score -= 4                                # block opponent's three

        return score

    def _score_position(self, board):
        """
        Evaluate the full board and return a heuristic score for the AI.

        A higher score means the position is better for the AI.
        Scans every possible four-cell window (horizontal, vertical, diagonal)
        and adds a centre-column bonus because centre control is strategically
        valuable in Connect 4.
        """
        score = 0

        # Bonus for occupying the centre column
        centre_col = [board.grid[r][COLS // 2] for r in range(ROWS)]
        score += centre_col.count(AI) * 3

        # Score every horizontal window
        for r in range(ROWS):
            for c in range(COLS - 3):
                window = [board.grid[r][c + i] for i in range(4)]
                score += self._score_window(window, AI)

        # Score every vertical window
        for r in range(ROWS - 3):
            for c in range(COLS):
                window = [board.grid[r + i][c] for i in range(4)]
                score += self._score_window(window, AI)

        # Score every rising diagonal window (/)
        for r in range(3, ROWS):
            for c in range(COLS - 3):
                window = [board.grid[r - i][c + i] for i in range(4)]
                score += self._score_window(window, AI)

        # Score every falling diagonal window (\)
        for r in range(ROWS - 3):
            for c in range(COLS - 3):
                window = [board.grid[r + i][c + i] for i in range(4)]
                score += self._score_window(window, AI)

        return score

    def _minimax(self, board, depth, alpha, beta, maximising):
        """
        Recursively search the game tree using Minimax with alpha-beta pruning.

        Parameters
        ----------
        board      : Board — the current game state to evaluate
        depth      : int   — remaining search depth (0 = evaluate statically)
        alpha      : float — best score the maximising player can guarantee
        beta       : float — best score the minimising player can guarantee
        maximising : bool  — True when it is the AI's turn to move

        Returns (best_col, best_score) where best_col is the recommended move.

        Alpha-beta pruning skips branches that cannot affect the final decision,
        dramatically reducing the number of nodes evaluated.
        """
        valid_locations = board.get_valid_locations()
        terminal = board.is_terminal()

        # Base cases: terminal position or search depth reached
        if terminal:
            if board.winning_move(AI):
                return None, 10_000_000       # AI wins
            elif board.winning_move(PLAYER):
                return None, -10_000_000      # player wins
            else:
                return None, 0               # draw

        if depth == 0:
            # Leaf node — return static evaluation without a move
            return None, self._score_position(board)

        # Default best column is the centre to break ties sensibly
        best_col = valid_locations[len(valid_locations) // 2]

        if maximising:
            # AI's turn: look for the highest-scoring move
            value = -math.inf
            for col in valid_locations:
                row = board.get_next_open_row(col)
                child = board.copy()
                child.drop_piece(row, col, AI)
                _, new_score = self._minimax(child, depth - 1, alpha, beta, False)
                if new_score > value:
                    value = new_score
                    best_col = col
                alpha = max(alpha, value)
                if alpha >= beta:
                    break                     # beta cut-off
            return best_col, value
        else:
            # Player's turn: look for the lowest-scoring move (worst for AI)
            value = math.inf
            for col in valid_locations:
                row = board.get_next_open_row(col)
                child = board.copy()
                child.drop_piece(row, col, PLAYER)
                _, new_score = self._minimax(child, depth - 1, alpha, beta, True)
                if new_score < value:
                    value = new_score
                    best_col = col
                beta = min(beta, value)
                if alpha >= beta:
                    break                     # alpha cut-off
            return best_col, value

    def choose_move(self, board):
        """
        Public interface: return the column the AI has decided to play.
        Delegates to the internal minimax search starting at full depth.
        """
        col, _ = self._minimax(board, self.depth, -math.inf, math.inf, True)
        return col


# ── Game class ────────────────────────────────────────────────────────────────

class Game:
    """
    Manages the overall game loop: setup, turn alternation, win/draw detection,
    and the play-again prompt.
    """

    # Map difficulty choice string → minimax search depth
    DIFFICULTY_MAP = {"1": 3, "2": 5, "3": 7}

    def __init__(self):
        """Print the welcome banner and let the player pick a difficulty."""
        self._print_banner()
        depth = self._choose_difficulty()
        self.board = Board()
        self.ai = AIPlayer(depth)
        # Human always goes first
        self.turn = PLAYER

    def _print_banner(self):
        """Display the title screen with piece-colour legend and instructions."""
        print()
        print(BOLD + "╔══════════════════════════╗")
        print("║      CONNECT  FOUR       ║")
        print("╚══════════════════════════╝" + RESET)
        print()
        print(f"  You are {RED + BOLD}● Red{RESET}  |  AI is {YELLOW + BOLD}● Yellow{RESET}")
        print("  Drop a piece by entering a column number (1–7).")
        print("  First to connect four in a row wins!")
        print()

    def _choose_difficulty(self):
        """
        Prompt the player to choose a difficulty level and return the
        corresponding minimax search depth.
        Keeps asking until a valid choice (1, 2, or 3) is entered.
        """
        print("  Difficulty:  1 = Easy   2 = Medium   3 = Hard")
        while True:
            choice = input(BOLD + "  Choose difficulty (1/2/3) [default 2]: " + RESET).strip() or "2"
            if choice in self.DIFFICULTY_MAP:
                return self.DIFFICULTY_MAP[choice]
            print("  Please enter 1, 2, or 3.")

    def _get_player_col(self):
        """
        Repeatedly prompt the human player for a column choice until they
        enter a valid number for a column that still has space.
        Returns the zero-indexed column integer.
        """
        while True:
            try:
                col = int(input(BOLD + RED + "Your turn (1–7): " + RESET)) - 1
                if self.board.is_valid_location(col):
                    return col
                print("  Column full or out of range. Try again.")
            except (ValueError, KeyboardInterrupt):
                print("  Please enter a number between 1 and 7.")

    def _do_player_turn(self):
        """
        Execute the human player's turn:
        1. Ask for a column.
        2. Drop the piece in the lowest open row.
        3. Render the updated board.
        4. Return True if the game is now over (win or draw).
        """
        col = self._get_player_col()
        row = self.board.get_next_open_row(col)
        self.board.drop_piece(row, col, PLAYER)
        self.board.print()

        if self.board.winning_move(PLAYER):
            print(BOLD + RED + "  🎉 You win! Congratulations!" + RESET)
            return True
        if not self.board.get_valid_locations():
            print(BOLD + "  It's a draw!" + RESET)
            return True
        return False

    def _do_ai_turn(self):
        """
        Execute the AI's turn:
        1. Show a 'thinking' message.
        2. Ask the AIPlayer to choose a column via minimax search.
        3. Drop the piece and render the updated board.
        4. Return True if the game is now over (win or draw).
        """
        print(YELLOW + "  AI is thinking..." + RESET)
        col = self.ai.choose_move(self.board)
        row = self.board.get_next_open_row(col)
        self.board.drop_piece(row, col, AI)
        self.board.print()

        if self.board.winning_move(AI):
            print(BOLD + YELLOW + "  AI wins! Better luck next time." + RESET)
            return True
        if not self.board.get_valid_locations():
            print(BOLD + "  It's a draw!" + RESET)
            return True
        return False

    def run(self):
        """
        Main game loop: alternate turns between the human and the AI until
        someone wins or the board is full, then offer a rematch.
        """
        self.board.print()
        game_over = False

        while not game_over:
            if self.turn == PLAYER:
                game_over = self._do_player_turn()
                self.turn = AI
            else:
                game_over = self._do_ai_turn()
                self.turn = PLAYER

        self._offer_rematch()

    def _offer_rematch(self):
        """
        Ask the player if they want to play again.
        If yes, start a fresh Game instance; if no, exit cleanly.
        """
        print()
        choice = input("  Play again? (y/n): ").strip().lower()
        if choice == "y":
            Game().run()
        else:
            print("  Thanks for playing!\n")
            sys.exit(0)


# ── Entry point ───────────────────────────────────────────────────────────────

if __name__ == "__main__":
    try:
        Game().run()
    except KeyboardInterrupt:
        print("\n\n  Game exited. Goodbye!\n")
        sys.exit(0)
