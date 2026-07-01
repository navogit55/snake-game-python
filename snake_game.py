import curses
import os
import random

HIGH_SCORE_FILE = "highscore.txt"

BOARD_HEIGHT = 22
BOARD_WIDTH = 62

DIFFICULTY_PRESETS = {
    "1": {"name": "Easy", "speed": 130, "obstacles": 4},
    "2": {"name": "Normal", "speed": 100, "obstacles": 6},
    "3": {"name": "Hard", "speed": 75, "obstacles": 9},
}


def load_high_score():
    if not os.path.exists(HIGH_SCORE_FILE):
        return 0
    try:
        with open(HIGH_SCORE_FILE, "r", encoding="utf-8") as file:
            return int(file.read().strip() or "0")
    except (OSError, ValueError):
        return 0


def save_high_score(score):
    with open(HIGH_SCORE_FILE, "w", encoding="utf-8") as file:
        file.write(str(score))


def random_free_cell(height, width, blocked):
    max_cells = (height - 2) * (width - 2)
    if len(blocked) >= max_cells:
        return None
    while True:
        cell = (random.randint(1, height - 2), random.randint(1, width - 2))
        if cell not in blocked:
            return cell


def draw_centered(win, y, text, color=None):
    _, width = win.getmaxyx()
    x = max(1, (width - len(text)) // 2)
    if color:
        win.attron(curses.color_pair(color))
    win.addstr(y, x, text[: max(1, width - 2)])
    if color:
        win.attroff(curses.color_pair(color))


def wait_for_fit(stdscr):
    while True:
        stdscr.clear()
        max_y, max_x = stdscr.getmaxyx()
        if max_y >= BOARD_HEIGHT and max_x >= BOARD_WIDTH:
            return
        needed = f"Resize terminal to at least {BOARD_WIDTH}x{BOARD_HEIGHT}"
        if max_x > 2 and max_y > 1:
            stdscr.addstr(1, 1, needed[: max_x - 2])
        if max_x > 2 and max_y > 3:
            stdscr.addstr(3, 1, ("Current size: " + f"{max_x}x{max_y}")[: max_x - 2])
        if max_x > 2 and max_y > 5:
            stdscr.addstr(5, 1, "Press Q to quit.")
        stdscr.refresh()
        stdscr.timeout(250)
        if stdscr.getch() in (ord("q"), ord("Q")):
            raise KeyboardInterrupt


def show_main_menu(stdscr, high_score):
    wrap_walls = False
    while True:
        stdscr.clear()
        stdscr.border(0)
        draw_centered(stdscr, 2, "S N A K E   G A M E", 4)
        draw_centered(stdscr, 4, f"High Score: {high_score}", 4)
        draw_centered(stdscr, 6, "Choose difficulty: 1 Easy | 2 Normal | 3 Hard")
        draw_centered(stdscr, 8, f"Wrap Walls: {'ON' if wrap_walls else 'OFF'} (press T)")
        draw_centered(stdscr, 11, "Move: Arrow Keys or WASD")
        draw_centered(stdscr, 12, "Pause: P   Quit round: Q")
        draw_centered(stdscr, 13, "Food: X (+1), Bonus: * (+3)")
        draw_centered(stdscr, 15, "Press Q to quit the game")
        stdscr.refresh()

        key = stdscr.getch()
        if key in (ord("q"), ord("Q")):
            return None
        if key in (ord("t"), ord("T")):
            wrap_walls = not wrap_walls
            continue

        key_str = chr(key) if 0 <= key <= 255 else ""
        if key_str in DIFFICULTY_PRESETS:
            config = DIFFICULTY_PRESETS[key_str].copy()
            config["wrap"] = wrap_walls
            return config


def play_round(stdscr, config, high_score):
    height, width = BOARD_HEIGHT, BOARD_WIDTH
    max_y, max_x = stdscr.getmaxyx()
    start_y = max(0, (max_y - height) // 2)
    start_x = max(0, (max_x - width) // 2)

    win = curses.newwin(height, width, start_y, start_x)
    win.keypad(True)
    win.nodelay(True)

    snake = [(height // 2, width // 2 + 1), (height // 2, width // 2), (height // 2, width // 2 - 1)]
    direction = curses.KEY_RIGHT
    score = 0
    level = 1
    speed = config["speed"]
    win.timeout(speed)

    obstacles = []
    for _ in range(config["obstacles"]):
        obstacle = random_free_cell(height, width, set(snake) | set(obstacles))
        if obstacle is not None:
            obstacles.append(obstacle)

    food = random_free_cell(height, width, set(snake) | set(obstacles))
    bonus_food = None
    bonus_timer = 0
    paused = False
    ticks = 0

    while True:
        win.clear()
        win.border(0)

        stats = (
            f" Score:{score}  High:{high_score}  Level:{level}  "
            f"Mode:{config['name']}  Wrap:{'ON' if config['wrap'] else 'OFF'} "
        )
        win.attron(curses.color_pair(4))
        win.addstr(0, 2, stats[: width - 4])
        win.attroff(curses.color_pair(4))

        win.attron(curses.color_pair(2))
        if food is not None:
            win.addch(food[0], food[1], "X")
        if bonus_food is not None:
            win.addch(bonus_food[0], bonus_food[1], "*")
        win.attroff(curses.color_pair(2))

        win.attron(curses.color_pair(3))
        for y, x in obstacles:
            win.addch(y, x, "#")
        win.attroff(curses.color_pair(3))

        win.attron(curses.color_pair(1))
        for index, (y, x) in enumerate(snake):
            win.addch(y, x, "@" if index == 0 else "O")
        win.attroff(curses.color_pair(1))

        if paused:
            draw_centered(win, height // 2, "PAUSED - Press P to Resume", 4)

        win.refresh()
        key = win.getch()

        if key in (ord("q"), ord("Q")):
            return score, "quit"
        if key in (ord("p"), ord("P")):
            paused = not paused
            continue

        if key in (curses.KEY_UP, ord("w"), ord("W")) and direction != curses.KEY_DOWN:
            direction = curses.KEY_UP
        elif key in (curses.KEY_DOWN, ord("s"), ord("S")) and direction != curses.KEY_UP:
            direction = curses.KEY_DOWN
        elif key in (curses.KEY_LEFT, ord("a"), ord("A")) and direction != curses.KEY_RIGHT:
            direction = curses.KEY_LEFT
        elif key in (curses.KEY_RIGHT, ord("d"), ord("D")) and direction != curses.KEY_LEFT:
            direction = curses.KEY_RIGHT

        if paused:
            continue

        ticks += 1
        if bonus_food is not None:
            bonus_timer -= 1
            if bonus_timer <= 0:
                bonus_food = None
        elif score >= 3 and ticks % 35 == 0:
            blocked = set(snake) | set(obstacles)
            if food is not None:
                blocked.add(food)
            bonus_food = random_free_cell(height, width, blocked)
            bonus_timer = 60

        head_y, head_x = snake[0]
        if direction == curses.KEY_UP:
            new_head = (head_y - 1, head_x)
        elif direction == curses.KEY_DOWN:
            new_head = (head_y + 1, head_x)
        elif direction == curses.KEY_LEFT:
            new_head = (head_y, head_x - 1)
        else:
            new_head = (head_y, head_x + 1)

        if config["wrap"]:
            y, x = new_head
            if y == 0:
                y = height - 2
            elif y == height - 1:
                y = 1
            if x == 0:
                x = width - 2
            elif x == width - 1:
                x = 1
            new_head = (y, x)
        elif new_head[0] in (0, height - 1) or new_head[1] in (0, width - 1):
            curses.beep()
            return score, "gameover"

        if new_head in snake or new_head in obstacles:
            curses.beep()
            return score, "gameover"

        snake.insert(0, new_head)

        if food is not None and new_head == food:
            score += 1
            curses.beep()
            blocked = set(snake) | set(obstacles)
            if bonus_food is not None:
                blocked.add(bonus_food)
            food = random_free_cell(height, width, blocked)

            if score % 4 == 0:
                level += 1
                speed = max(35, speed - 7)
                win.timeout(speed)
                obstacle = random_free_cell(height, width, set(snake) | set(obstacles))
                if obstacle is not None and obstacle != food and obstacle != bonus_food:
                    obstacles.append(obstacle)
        elif bonus_food is not None and new_head == bonus_food:
            score += 3
            curses.flash()
            bonus_food = None
            bonus_timer = 0
        else:
            snake.pop()


def show_game_over(win, score, high_score):
    height, width = BOARD_HEIGHT, BOARD_WIDTH
    while True:
        win.clear()
        win.border(0)
        draw_centered(win, height // 2 - 2, "GAME OVER", 4)
        draw_centered(win, height // 2 - 1, f"Final Score: {score}", 4)
        draw_centered(win, height // 2, f"High Score: {high_score}", 4)
        draw_centered(win, height // 2 + 2, "R: Restart   M: Menu   Q: Quit", 4)
        win.refresh()
        key = win.getch()
        if key in (ord("r"), ord("R")):
            return "restart"
        if key in (ord("m"), ord("M")):
            return "menu"
        if key in (ord("q"), ord("Q")):
            return "quit"


def run(stdscr):
    curses.curs_set(0)
    curses.start_color()
    curses.use_default_colors()

    curses.init_pair(1, curses.COLOR_GREEN, -1)   # Snake
    curses.init_pair(2, curses.COLOR_RED, -1)     # Food / bonus
    curses.init_pair(3, curses.COLOR_YELLOW, -1)  # Obstacles
    curses.init_pair(4, curses.COLOR_CYAN, -1)    # Text

    high_score = load_high_score()

    while True:
        wait_for_fit(stdscr)
        stdscr.nodelay(False)
        stdscr.timeout(-1)
        config = show_main_menu(stdscr, high_score)
        if config is None:
            break

        while True:
            wait_for_fit(stdscr)
            score, state = play_round(stdscr, config, high_score)
            if score > high_score:
                high_score = score
                save_high_score(high_score)

            if state == "quit":
                return

            max_y, max_x = stdscr.getmaxyx()
            win = curses.newwin(BOARD_HEIGHT, BOARD_WIDTH, max(0, (max_y - BOARD_HEIGHT) // 2), max(0, (max_x - BOARD_WIDTH) // 2))
            win.nodelay(False)
            win.timeout(-1)
            next_step = show_game_over(win, score, high_score)
            if next_step == "restart":
                continue
            if next_step == "menu":
                break
            return


if __name__ == "__main__":
    try:
        curses.wrapper(run)
    except KeyboardInterrupt:
        pass
