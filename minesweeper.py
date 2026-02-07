import random
from collections import deque


class Minesweeper:
    def __init__(self, rows: int, cols: int, mines: int) -> None:
        if rows <= 0 or cols <= 0:
            raise ValueError("Board size must be positive.")
        if mines <= 0 or mines >= rows * cols:
            raise ValueError("Mines must be between 1 and rows*cols-1.")
        self.rows = rows
        self.cols = cols
        self.mines = mines
        self._mine_positions: set[tuple[int, int]] = set()
        self._revealed = [[False for _ in range(cols)] for _ in range(rows)]
        self._flagged = [[False for _ in range(cols)] for _ in range(rows)]
        self._numbers = [[0 for _ in range(cols)] for _ in range(rows)]
        self._mines_placed = False

    def in_bounds(self, row: int, col: int) -> bool:
        return 0 <= row < self.rows and 0 <= col < self.cols

    def neighbors(self, row: int, col: int) -> list[tuple[int, int]]:
        coords = []
        for dr in (-1, 0, 1):
            for dc in (-1, 0, 1):
                if dr == 0 and dc == 0:
                    continue
                nr, nc = row + dr, col + dc
                if self.in_bounds(nr, nc):
                    coords.append((nr, nc))
        return coords

    def place_mines(self, safe_row: int, safe_col: int) -> None:
        safe_cells = {(safe_row, safe_col)}
        candidates = [
            (r, c)
            for r in range(self.rows)
            for c in range(self.cols)
            if (r, c) not in safe_cells
        ]
        self._mine_positions = set(random.sample(candidates, self.mines))
        for r in range(self.rows):
            for c in range(self.cols):
                if (r, c) in self._mine_positions:
                    self._numbers[r][c] = -1
                else:
                    self._numbers[r][c] = sum(
                        (nr, nc) in self._mine_positions for nr, nc in self.neighbors(r, c)
                    )
        self._mines_placed = True

    def toggle_flag(self, row: int, col: int) -> None:
        if not self.in_bounds(row, col) or self._revealed[row][col]:
            return
        self._flagged[row][col] = not self._flagged[row][col]

    def reveal(self, row: int, col: int) -> bool:
        if not self.in_bounds(row, col) or self._flagged[row][col]:
            return True
        if not self._mines_placed:
            self.place_mines(row, col)
        if (row, col) in self._mine_positions:
            self._revealed[row][col] = True
            return False
        self._flood_reveal(row, col)
        return True

    def _flood_reveal(self, row: int, col: int) -> None:
        queue = deque([(row, col)])
        while queue:
            r, c = queue.popleft()
            if self._revealed[r][c] or self._flagged[r][c]:
                continue
            self._revealed[r][c] = True
            if self._numbers[r][c] == 0:
                for nr, nc in self.neighbors(r, c):
                    if not self._revealed[nr][nc]:
                        queue.append((nr, nc))

    def is_won(self) -> bool:
        for r in range(self.rows):
            for c in range(self.cols):
                if (r, c) in self._mine_positions:
                    continue
                if not self._revealed[r][c]:
                    return False
        return True

    def render(self, reveal_mines: bool = False) -> str:
        header = "   " + " ".join(f"{c:2}" for c in range(self.cols))
        lines = [header, "   " + "--" * self.cols]
        for r in range(self.rows):
            row_cells = []
            for c in range(self.cols):
                if reveal_mines and (r, c) in self._mine_positions:
                    row_cells.append("* ")
                elif self._revealed[r][c]:
                    value = self._numbers[r][c]
                    row_cells.append(". " if value == 0 else f"{value} ")
                elif self._flagged[r][c]:
                    row_cells.append("F ")
                else:
                    row_cells.append("# ")
            lines.append(f"{r:2} " + "".join(row_cells))
        return "\n".join(lines)


def read_int(prompt: str, minimum: int, maximum: int) -> int:
    while True:
        raw = input(prompt).strip()
        try:
            value = int(raw)
        except ValueError:
            print("Please enter a number.")
            continue
        if value < minimum or value > maximum:
            print(f"Enter a number between {minimum} and {maximum}.")
            continue
        return value


def parse_move(raw: str) -> tuple[str, int, int] | None:
    parts = raw.strip().split()
    if len(parts) != 3:
        return None
    action = parts[0].lower()
    if action not in {"r", "f"}:
        return None
    try:
        row = int(parts[1])
        col = int(parts[2])
    except ValueError:
        return None
    return action, row, col


def main() -> None:
    print("Minesweeper")
    rows = read_int("Rows (5-20): ", 5, 20)
    cols = read_int("Cols (5-30): ", 5, 30)
    max_mines = rows * cols - 1
    mines = read_int(f"Mines (1-{max_mines}): ", 1, max_mines)
    game = Minesweeper(rows, cols, mines)

    print("\nCommands: r <row> <col> to reveal, f <row> <col> to flag.")
    while True:
        print()
        print(game.render())
        move = input("Your move: ").strip()
        parsed = parse_move(move)
        if not parsed:
            print("Invalid move. Example: r 2 3 or f 2 3")
            continue
        action, row, col = parsed
        if not game.in_bounds(row, col):
            print("That position is out of bounds.")
            continue
        if action == "f":
            game.toggle_flag(row, col)
            continue
        if not game.reveal(row, col):
            print()
            print(game.render(reveal_mines=True))
            print("Boom! Game over.")
            break
        if game.is_won():
            print()
            print(game.render(reveal_mines=True))
            print("You cleared the board! 🎉")
            break


if __name__ == "__main__":
    main()
