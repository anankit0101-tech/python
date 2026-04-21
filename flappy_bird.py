import random
import tkinter as tk


WINDOW_WIDTH = 400
WINDOW_HEIGHT = 600
GROUND_HEIGHT = 80
BIRD_X = 100
BIRD_SIZE = 26
GRAVITY = 0.6
FLAP_STRENGTH = -9
PIPE_WIDTH = 60
PIPE_GAP = 170
PIPE_SPEED = 3
PIPE_SPAWN_MS = 1700
FRAME_MS = 16


class FlappyBirdGame:
    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title("Flappy Bird - Basic")
        self.root.resizable(False, False)

        self.canvas = tk.Canvas(
            root,
            width=WINDOW_WIDTH,
            height=WINDOW_HEIGHT,
            bg="#7fd7ff",
            highlightthickness=0,
        )
        self.canvas.pack()

        self.canvas.create_rectangle(
            0,
            WINDOW_HEIGHT - GROUND_HEIGHT,
            WINDOW_WIDTH,
            WINDOW_HEIGHT,
            fill="#8fce00",
            outline="",
        )

        self.bird_y = WINDOW_HEIGHT // 2
        self.bird_velocity = 0.0
        self.bird = self.canvas.create_oval(
            BIRD_X - BIRD_SIZE // 2,
            self.bird_y - BIRD_SIZE // 2,
            BIRD_X + BIRD_SIZE // 2,
            self.bird_y + BIRD_SIZE // 2,
            fill="yellow",
            outline="orange",
            width=2,
        )

        self.score = 0
        self.score_text = self.canvas.create_text(
            WINDOW_WIDTH // 2,
            50,
            text="Score: 0",
            fill="white",
            font=("Arial", 22, "bold"),
        )
        self.info_text = self.canvas.create_text(
            WINDOW_WIDTH // 2,
            WINDOW_HEIGHT // 2 - 40,
            text="Press SPACE to start",
            fill="white",
            font=("Arial", 18, "bold"),
        )

        self.pipes = []
        self.game_started = False
        self.game_over = False

        self.root.bind("<space>", self.on_space)
        self.root.bind("<Key-r>", self.on_restart)

        self.update()

    def spawn_pipe(self) -> None:
        top_limit = 80
        bottom_limit = WINDOW_HEIGHT - GROUND_HEIGHT - 80 - PIPE_GAP
        gap_y = random.randint(top_limit, bottom_limit)

        top_pipe = self.canvas.create_rectangle(
            WINDOW_WIDTH,
            0,
            WINDOW_WIDTH + PIPE_WIDTH,
            gap_y,
            fill="#1fab54",
            outline="#0a7f3a",
            width=2,
        )
        bottom_pipe = self.canvas.create_rectangle(
            WINDOW_WIDTH,
            gap_y + PIPE_GAP,
            WINDOW_WIDTH + PIPE_WIDTH,
            WINDOW_HEIGHT - GROUND_HEIGHT,
            fill="#1fab54",
            outline="#0a7f3a",
            width=2,
        )

        self.pipes.append({"top": top_pipe, "bottom": bottom_pipe, "scored": False})

    def on_space(self, _event=None) -> None:
        if self.game_over:
            return
        if not self.game_started:
            self.game_started = True
            self.canvas.itemconfig(self.info_text, text="")
            self.spawn_pipe_loop()
        self.bird_velocity = FLAP_STRENGTH

    def on_restart(self, _event=None) -> None:
        if not self.game_over:
            return

        for pipe in self.pipes:
            self.canvas.delete(pipe["top"])
            self.canvas.delete(pipe["bottom"])
        self.pipes.clear()

        self.bird_y = WINDOW_HEIGHT // 2
        self.bird_velocity = 0.0
        self.score = 0
        self.game_started = False
        self.game_over = False

        self.canvas.coords(
            self.bird,
            BIRD_X - BIRD_SIZE // 2,
            self.bird_y - BIRD_SIZE // 2,
            BIRD_X + BIRD_SIZE // 2,
            self.bird_y + BIRD_SIZE // 2,
        )
        self.canvas.itemconfig(self.score_text, text="Score: 0")
        self.canvas.itemconfig(self.info_text, text="Press SPACE to start")

    def spawn_pipe_loop(self) -> None:
        if self.game_started and not self.game_over:
            self.spawn_pipe()
            self.root.after(PIPE_SPAWN_MS, self.spawn_pipe_loop)

    def check_collision(self) -> bool:
        bird_left = BIRD_X - BIRD_SIZE // 2
        bird_right = BIRD_X + BIRD_SIZE // 2
        bird_top = self.bird_y - BIRD_SIZE // 2
        bird_bottom = self.bird_y + BIRD_SIZE // 2

        if bird_top <= 0 or bird_bottom >= WINDOW_HEIGHT - GROUND_HEIGHT:
            return True

        for pipe in self.pipes:
            top_coords = self.canvas.coords(pipe["top"])
            bottom_coords = self.canvas.coords(pipe["bottom"])

            top_left, _, top_right, top_bottom = top_coords
            bottom_left, bottom_top, bottom_right, _ = bottom_coords

            in_x_range = bird_right > top_left and bird_left < top_right
            hit_top = bird_top < top_bottom
            hit_bottom = bird_bottom > bottom_top

            if in_x_range and (hit_top or hit_bottom):
                return True

        return False

    def update_score(self) -> None:
        for pipe in self.pipes:
            pipe_x_right = self.canvas.coords(pipe["top"])[2]
            if not pipe["scored"] and pipe_x_right < BIRD_X:
                pipe["scored"] = True
                self.score += 1
                self.canvas.itemconfig(self.score_text, text=f"Score: {self.score}")

    def end_game(self) -> None:
        self.game_over = True
        self.canvas.itemconfig(
            self.info_text,
            text=f"Game Over\nScore: {self.score}\nPress R to restart",
        )

    def update(self) -> None:
        if self.game_started and not self.game_over:
            self.bird_velocity += GRAVITY
            self.bird_y += self.bird_velocity

            self.canvas.coords(
                self.bird,
                BIRD_X - BIRD_SIZE // 2,
                self.bird_y - BIRD_SIZE // 2,
                BIRD_X + BIRD_SIZE // 2,
                self.bird_y + BIRD_SIZE // 2,
            )

            for pipe in self.pipes:
                self.canvas.move(pipe["top"], -PIPE_SPEED, 0)
                self.canvas.move(pipe["bottom"], -PIPE_SPEED, 0)

            self.pipes = [
                pipe
                for pipe in self.pipes
                if self.canvas.coords(pipe["top"])[2] > 0
            ]

            self.update_score()

            if self.check_collision():
                self.end_game()

        self.root.after(FRAME_MS, self.update)


def main() -> None:
    root = tk.Tk()
    FlappyBirdGame(root)
    root.mainloop()


if __name__ == "__main__":
    main()