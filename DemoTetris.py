import random
import tkinter as tk


CELL_SIZE = 30
BOARD_WIDTH = 10
BOARD_HEIGHT = 20
BOARD_PIXEL_WIDTH = CELL_SIZE * BOARD_WIDTH
BOARD_PIXEL_HEIGHT = CELL_SIZE * BOARD_HEIGHT
WINDOW_WIDTH = 500

SHAPES = {
    "I": ("....", "####", "....", "...."),
    "J": ("#...", "###.", "....", "...."),
    "L": ("..#.", "###.", "....", "...."),
    "O": (".##.", ".##.", "....", "...."),
    "S": (".##.", "##..", "....", "...."),
    "T": (".#..", "###.", "....", "...."),
    "Z": ("##..", ".##.", "....", "...."),
}

COLORS = {
    "I": "#42d9e8",
    "J": "#5278ed",
    "L": "#f39b45",
    "O": "#f2d34f",
    "S": "#62d47b",
    "T": "#b86be0",
    "Z": "#ed626b",
}


def rotate_clockwise(shape):
    return tuple(
        "".join(shape[3 - row][column] for row in range(4))
        for column in range(4)
    )


def rotate_counterclockwise(shape):
    return tuple(
        "".join(shape[row][3 - column] for row in range(4))
        for column in range(4)
    )


def occupied_cells(shape):
    return [
        (column, row)
        for row, line in enumerate(shape)
        for column, cell in enumerate(line)
        if cell == "#"
    ]


class Tetris:
    def __init__(self, root):
        self.root = root
        self.root.title("Tkinter Tetris")
        self.root.resizable(False, False)
        self.canvas = tk.Canvas(
            root,
            width=WINDOW_WIDTH,
            height=BOARD_PIXEL_HEIGHT,
            background="#101820",
            highlightthickness=0,
        )
        self.canvas.pack()
        self.root.bind("<KeyPress>", self.handle_key)
        self.restart()

    def restart(self):
        if getattr(self, "timer_id", None) is not None:
            self.root.after_cancel(self.timer_id)
        self.timer_id = None
        self.board = [[None for _ in range(BOARD_WIDTH)] for _ in range(BOARD_HEIGHT)]
        self.score = 0
        self.lines = 0
        self.level = 1
        self.paused = False
        self.game_over = False
        self.next_piece = random.choice(tuple(SHAPES))
        self.spawn_piece()
        self.draw()
        self.schedule_tick()

    def spawn_piece(self):
        self.piece_type = self.next_piece
        self.piece_shape = SHAPES[self.piece_type]
        self.piece_x = BOARD_WIDTH // 2 - 2
        self.piece_y = -1
        self.next_piece = random.choice(tuple(SHAPES))
        if not self.is_valid(self.piece_shape, self.piece_x, self.piece_y):
            self.game_over = True

    def is_valid(self, shape, offset_x, offset_y):
        for cell_x, cell_y in occupied_cells(shape):
            x = offset_x + cell_x
            y = offset_y + cell_y
            if x < 0 or x >= BOARD_WIDTH or y >= BOARD_HEIGHT:
                return False
            if y >= 0 and self.board[y][x] is not None:
                return False
        return True

    def move_piece(self, dx, dy):
        if self.is_valid(self.piece_shape, self.piece_x + dx, self.piece_y + dy):
            self.piece_x += dx
            self.piece_y += dy
            return True
        return False

    def rotate_piece(self, direction):
        if direction == "clockwise":
            rotated = rotate_clockwise(self.piece_shape)
        else:
            rotated = rotate_counterclockwise(self.piece_shape)
        for kick in (0, -1, 1, -2, 2):
            if self.is_valid(rotated, self.piece_x + kick, self.piece_y):
                self.piece_shape = rotated
                self.piece_x += kick
                break

    def lock_piece(self):
        for cell_x, cell_y in occupied_cells(self.piece_shape):
            x = self.piece_x + cell_x
            y = self.piece_y + cell_y
            if y < 0:
                self.game_over = True
                return
            self.board[y][x] = self.piece_type
        self.clear_lines()
        self.spawn_piece()

    def clear_lines(self):
        remaining = [
            row for row in self.board if any(cell is None for cell in row)
        ]
        cleared = BOARD_HEIGHT - len(remaining)
        if cleared:
            self.board = [
                [None for _ in range(BOARD_WIDTH)] for _ in range(cleared)
            ] + remaining
            self.score += (0, 100, 300, 500, 800)[cleared] * self.level
            self.lines += cleared
            self.level = self.lines // 10 + 1

    def hard_drop(self):
        distance = 0
        while self.move_piece(0, 1):
            distance += 1
        self.score += distance * 2
        self.lock_piece()

    def schedule_tick(self):
        if not self.paused and not self.game_over:
            delay = max(90, 650 - (self.level - 1) * 55)
            self.timer_id = self.root.after(delay, self.tick)

    def tick(self):
        self.timer_id = None
        if not self.move_piece(0, 1):
            self.lock_piece()
        self.draw()
        self.schedule_tick()

    def handle_key(self, event):
        key = event.keysym.lower()
        if key == "r":
            self.restart()
            return
        if key == "p" and not self.game_over:
            self.paused = not self.paused
            if self.paused:
                if self.timer_id is not None:
                    self.root.after_cancel(self.timer_id)
                    self.timer_id = None
            else:
                self.schedule_tick()
            self.draw()
            return
        if self.paused or self.game_over:
            return

        if key == "left":
            self.move_piece(-1, 0)
        elif key == "right":
            self.move_piece(1, 0)
        elif key == "down":
            if self.move_piece(0, 1):
                self.score += 1
            else:
                self.lock_piece()
        elif key in ("up", "x"):
            self.rotate_piece("clockwise")
        elif key == "z":
            self.rotate_piece("counterclockwise")
        elif key == "space":
            self.hard_drop()
        else:
            return
        self.draw()

    def draw_cell(self, x, y, color):
        x1 = x * CELL_SIZE
        y1 = y * CELL_SIZE
        self.canvas.create_rectangle(
            x1 + 1,
            y1 + 1,
            x1 + CELL_SIZE - 1,
            y1 + CELL_SIZE - 1,
            fill=color,
            outline="#263744",
        )

    def draw(self):
        self.canvas.delete("all")
        self.canvas.create_rectangle(
            0,
            0,
            BOARD_PIXEL_WIDTH,
            BOARD_PIXEL_HEIGHT,
            fill="#0b1118",
            outline="#344653",
        )
        for y, row in enumerate(self.board):
            for x, piece in enumerate(row):
                if piece is not None:
                    self.draw_cell(x, y, COLORS[piece])

        if not self.game_over:
            for cell_x, cell_y in occupied_cells(self.piece_shape):
                x = self.piece_x + cell_x
                y = self.piece_y + cell_y
                if y >= 0:
                    self.draw_cell(x, y, COLORS[self.piece_type])

        for x in range(BOARD_WIDTH + 1):
            pixel_x = x * CELL_SIZE
            self.canvas.create_line(
                pixel_x, 0, pixel_x, BOARD_PIXEL_HEIGHT, fill="#1c2a35"
            )
        for y in range(BOARD_HEIGHT + 1):
            pixel_y = y * CELL_SIZE
            self.canvas.create_line(
                0, pixel_y, BOARD_PIXEL_WIDTH, pixel_y, fill="#1c2a35"
            )

        panel_x = BOARD_PIXEL_WIDTH + 22
        self.canvas.create_text(
            panel_x,
            35,
            text="TETRIS",
            fill="#f3f6f8",
            font=("Segoe UI", 20, "bold"),
            anchor="w",
        )
        self.canvas.create_text(
            panel_x,
            100,
            text="SCORE",
            fill="#9aabb8",
            font=("Segoe UI", 10, "bold"),
            anchor="w",
        )
        self.canvas.create_text(
            panel_x,
            126,
            text=str(self.score),
            fill="#ffffff",
            font=("Segoe UI", 18, "bold"),
            anchor="w",
        )
        self.canvas.create_text(
            panel_x,
            170,
            text="LINES  {}".format(self.lines),
            fill="#dbe4ea",
            font=("Segoe UI", 11),
            anchor="w",
        )
        self.canvas.create_text(
            panel_x,
            198,
            text="LEVEL  {}".format(self.level),
            fill="#dbe4ea",
            font=("Segoe UI", 11),
            anchor="w",
        )
        self.canvas.create_text(
            panel_x,
            255,
            text="NEXT",
            fill="#9aabb8",
            font=("Segoe UI", 10, "bold"),
            anchor="w",
        )
        for cell_x, cell_y in occupied_cells(SHAPES[self.next_piece]):
            preview_x = panel_x + 12 + cell_x * 18
            preview_y = 275 + cell_y * 18
            self.canvas.create_rectangle(
                preview_x,
                preview_y,
                preview_x + 16,
                preview_y + 16,
                fill=COLORS[self.next_piece],
                outline="#263744",
            )

        instructions = (
            "← →  Move\n"
            "↓      Soft drop\n"
            "↑ / X  Rotate\n"
            "Z      Rotate back\n"
            "Space  Hard drop\n"
            "P      Pause\n"
            "R      Restart"
        )
        self.canvas.create_text(
            panel_x,
            410,
            text=instructions,
            fill="#b9c6cf",
            font=("Segoe UI", 9),
            anchor="nw",
            justify="left",
        )

        if self.paused or self.game_over:
            message = "PAUSED" if self.paused else "GAME OVER\nPress R to restart"
            self.canvas.create_rectangle(
                25,
                250,
                BOARD_PIXEL_WIDTH - 25,
                350,
                fill="#101820",
                outline="#718492",
            )
            self.canvas.create_text(
                BOARD_PIXEL_WIDTH // 2,
                300,
                text=message,
                fill="#ffffff",
                font=("Segoe UI", 17, "bold"),
                justify="center",
            )


if __name__ == "__main__":
    root = tk.Tk()
    game = Tetris(root)
    root.mainloop()
