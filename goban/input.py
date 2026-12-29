from .board import SIZE


def move(key, cursor):

    x, y = cursor

    # Normal movement (1 space)
    if key in ("h", "KEY_LEFT"):
        x -= 1

    elif key in ("l", "KEY_RIGHT"):
        x += 1

    elif key in ("k", "KEY_UP"):
        y -= 1

    elif key in ("j", "KEY_DOWN"):
        y += 1

    # Jump movement (3 spaces) - Support Ctrl+hjkl and b/w
    # Ctrl-H is '\x08' (or '\x7f' / 'KEY_BACKSPACE' on modern terminal emulators).
    # Ctrl-K is '\x0b', Ctrl-L is '\x0c'
    # Note: Ctrl-J is '\x0a' (identical to Enter/Newline '\n').
    # We support Ctrl-J by configuring curses with nonl() in the main loop to prevent conflicts.
    elif key in ("\x08", "\x7f", "KEY_BACKSPACE", "b"):
        x -= 3

    elif key in ("\x0c", "w"):
        x += 3

    elif key == "\x0b":
        y -= 3

    elif key == "\x0a":
        y += 3

    elif key == "]":
        y += 3

    elif key == "[":
        y -= 3

    # Absolute positioning (Vim-style)
    elif key == "H":  # Shift+H: Top of the current column
        y = 0

    elif key == "L":  # Shift+L: Bottom of the current column
        y = SIZE - 1

    elif key == "M":  # Shift+M: Middle of the current column
        y = SIZE // 2

    elif key == "I":  # Shift+I: Far left of the row (Vim: insert before first char)
        x = 0

    elif key == "A":  # Shift+A: Far right of the row (Vim: append after last char)
        x = SIZE - 1

    x = max(0, min(SIZE - 1, x))
    y = max(0, min(SIZE - 1, y))

    return x, y
