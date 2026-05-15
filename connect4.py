import sys
import math

ROWS = 6
COLS = 7
EMPTY = 0
PLAYER = 1
AI = 2
WINDOW_LENGTH = 4

RED = "\033[91m"
YELLOW = "\033[93m"
RESET = "\033[0m"
BOLD = "\033[1m"
DIM = "\033[2m"
CYAN = "\033[96m"


def create_board():
    return [[EMPTY] * COLS for _ in range(ROWS)]


def drop_piece(board, row, col, piece):
    board[row][col] = piece


def is_valid_location(board, col):
    return 0 <= col < COLS and board[0][col] == EMPTY


def get_next_open_row(board, col):
    for r in range(ROWS - 1, -1, -1):
        if board[r][col] == EMPTY:
            return r
    return -1


def get_valid_locations(board):
    return [c for c in range(COLS) if is_valid_location(board, c)]


def winning_move(board, piece):
    # Horizontal
    for r in range(ROWS):
        for c in range(COLS - 3):
            if all(board[r][c + i] == piece for i in range(4)):
                return True
    # Vertical
    for r in range(ROWS - 3):
        for c in range(COLS):
            if all(board[r + i][c] == piece for i in range(4)):
                return True
    # Diagonal /
    for r in range(3, ROWS):
        for c in range(COLS - 3):
            if all(board[r - i][c + i] == piece for i in range(4)):
                return True
    # Diagonal \
    for r in range(ROWS - 3):
        for c in range(COLS - 3):
            if all(board[r + i][c + i] == piece for i in range(4)):
                return True
    return False


def is_terminal_node(board):
    return (
        winning_move(board, PLAYER)
        or winning_move(board, AI)
        or not get_valid_locations(board)
    )


def score_window(window, piece):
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


def score_position(board, piece):
    score = 0
    # Centre column preference
    centre = [board[r][COLS // 2] for r in range(ROWS)]
    score += centre.count(piece) * 3

    # Horizontal
    for r in range(ROWS):
        for c in range(COLS - 3):
            window = [board[r][c + i] for i in range(4)]
            score += score_window(window, piece)
    # Vertical
    for r in range(ROWS - 3):
        for c in range(COLS):
            window = [board[r + i][c] for i in range(4)]
            score += score_window(window, piece)
    # Diagonal /
    for r in range(3, ROWS):
        for c in range(COLS - 3):
            window = [board[r - i][c + i] for i in range(4)]
            score += score_window(window, piece)
    # Diagonal \
    for r in range(ROWS - 3):
        for c in range(COLS - 3):
            window = [board[r + i][c + i] for i in range(4)]
            score += score_window(window, piece)
    return score


def minimax(board, depth, alpha, beta, maximising):
    valid_locations = get_valid_locations(board)
    terminal = is_terminal_node(board)

    if terminal:
        if winning_move(board, AI):
            return None, 10_000_000
        elif winning_move(board, PLAYER):
            return None, -10_000_000
        else:
            return None, 0

    if depth == 0:
        return None, score_position(board, AI)

    if maximising:
        value = -math.inf
        best_col = valid_locations[len(valid_locations) // 2]
        for col in valid_locations:
            row = get_next_open_row(board, col)
            b_copy = [r[:] for r in board]
            drop_piece(b_copy, row, col, AI)
            _, new_score = minimax(b_copy, depth - 1, alpha, beta, False)
            if new_score > value:
                value = new_score
                best_col = col
            alpha = max(alpha, value)
            if alpha >= beta:
                break
        return best_col, value
    else:
        value = math.inf
        best_col = valid_locations[len(valid_locations) // 2]
        for col in valid_locations:
            row = get_next_open_row(board, col)
            b_copy = [r[:] for r in board]
            drop_piece(b_copy, row, col, PLAYER)
            _, new_score = minimax(b_copy, depth - 1, alpha, beta, True)
            if new_score < value:
                value = new_score
                best_col = col
            beta = min(beta, value)
            if alpha >= beta:
                break
        return best_col, value


def print_board(board):
    print()
    print(BOLD + CYAN + "  " + "   ".join(str(i + 1) for i in range(COLS)) + RESET)
    print(DIM + "  " + "---+" * (COLS - 1) + "---" + RESET)
    for r in range(ROWS):
        row_str = "  "
        for c in range(COLS):
            cell = board[r][c]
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


def get_player_col(board):
    while True:
        try:
            col = int(input(BOLD + RED + "Your turn (1–7): " + RESET)) - 1
            if is_valid_location(board, col):
                return col
            else:
                print("  Column full or out of range. Try again.")
        except (ValueError, KeyboardInterrupt):
            print("  Please enter a number between 1 and 7.")


def main():
    print()
    print(BOLD + "╔══════════════════════════╗")
    print("║      CONNECT  FOUR       ║")
    print("╚══════════════════════════╝" + RESET)
    print()
    print(f"  You are {RED + BOLD}● Red{RESET}  |  AI is {YELLOW + BOLD}● Yellow{RESET}")
    print("  Drop a piece by entering a column number (1–7).")
    print("  First to connect four in a row wins!")
    print()

    difficulty_map = {"1": 3, "2": 5, "3": 7}
    print("  Difficulty:  1 = Easy   2 = Medium   3 = Hard")
    while True:
        choice = input(BOLD + "  Choose difficulty (1/2/3) [default 2]: " + RESET).strip() or "2"
        if choice in difficulty_map:
            depth = difficulty_map[choice]
            break
        print("  Please enter 1, 2, or 3.")

    board = create_board()
    game_over = False
    turn = PLAYER  # player goes first

    print_board(board)

    while not game_over:
        if turn == PLAYER:
            col = get_player_col(board)
            row = get_next_open_row(board, col)
            drop_piece(board, row, col, PLAYER)
            print_board(board)
            if winning_move(board, PLAYER):
                print(BOLD + RED + "  🎉 You win! Congratulations!" + RESET)
                game_over = True
            elif not get_valid_locations(board):
                print(BOLD + "  It's a draw!" + RESET)
                game_over = True
            turn = AI
        else:
            print(YELLOW + "  AI is thinking..." + RESET)
            col, _ = minimax(board, depth, -math.inf, math.inf, True)
            row = get_next_open_row(board, col)
            drop_piece(board, row, col, AI)
            print_board(board)
            if winning_move(board, AI):
                print(BOLD + YELLOW + "  AI wins! Better luck next time." + RESET)
                game_over = True
            elif not get_valid_locations(board):
                print(BOLD + "  It's a draw!" + RESET)
                game_over = True
            turn = PLAYER

    print()
    play_again = input("  Play again? (y/n): ").strip().lower()
    if play_again == "y":
        main()
    else:
        print("  Thanks for playing!\n")
        sys.exit(0)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n  Game exited. Goodbye!\n")
        sys.exit(0)
