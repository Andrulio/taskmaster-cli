# ⚡ taskmaster

> A blazing-fast CLI productivity tool for developers who live in the terminal.

Track tasks, build habits, and run Pomodoro focus sessions — all without leaving your shell.

---
![img.png](img.png)
-
![img_1.png](img_1.png)
-
![img_2.png](img_2.png)
## Features

- **Tasks** — add, complete, delete, and list with priority & due dates
- **Habits** — track daily habits with streak counters
- **Focus** — built-in Pomodoro timer with a rich progress bar
- **Dashboard** — one-glance overview of your day

## Install

```bash
pip install -e .
```

Or run directly:

```bash
python taskmaster.py --help
```

## Usage

```bash
# Add a task
taskmaster task add "Write unit tests" --priority high --due 2025-06-01

# Mark done
taskmaster task done 1

# List tasks
taskmaster task list

# Add & log a habit
taskmaster habit add "Read 30 min"
taskmaster habit log "Read 30 min"

# View habits with streaks
taskmaster habit list

# Start a 25-min focus session
taskmaster focus --task "Refactor auth module"

# Today's dashboard
taskmaster dashboard
```

## Demo

```
⚡ TASKMASTER
[ 2025-06-01 ]

╭──── Tasks ────╮  ╭──── Habits ───╮  ╭──── Focus ────╮
│ 3 pending     │  │ 2/3 done today│  │ 50 minutes    │
│ 1 high prio   │  │ 1 remaining   │  │ 2 sessions    │
╰───────────────╯  ╰───────────────╯  ╰───────────────╯
```

## Tech Stack

- [Typer](https://typer.tiangolo.com/) — CLI framework
- [Rich](https://rich.readthedocs.io/) — terminal UI
- JSON flat-file storage (`~/.taskmaster/data.json`)

## License

MIT
