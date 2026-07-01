# Terminal Snake Game in Python

A real-time Snake game for the terminal, built with Python's `curses` interface. It includes multiple difficulty levels, obstacles, bonus food, persistent high scores, and an optional wall-wrapping mode.

## Features

- Three difficulty presets with different speeds and obstacle counts
- Arrow-key and WASD controls
- Optional wall wrapping
- Regular and timed bonus food
- Increasing speed and obstacle count as the score rises
- Pause, restart, menu, and quit controls
- Persistent local high score
- Terminal-size validation before play

## Technologies Used

- Python 3
- Standard-library `curses`, `random`, and `os` modules

## How to Run

On macOS and Linux, no third-party package is required:

```bash
python3 snake_game.py
```

Use a terminal at least 62 columns wide and 22 rows tall. The game creates `highscore.txt` locally; the file is excluded from Git.

## Controls

```text
Move: Arrow keys or W/A/S/D
Pause or resume: P
Quit the current round: Q
Toggle wall wrapping in the menu: T
```

## Future Improvements

- Add automated tests for board and collision logic
- Add configurable board dimensions
- Add additional obstacle layouts and game modes
- Improve Windows setup and compatibility guidance

## Author

Navoneel Bhattacharya

## License

This project is licensed under the MIT License. See [LICENSE](LICENSE).
