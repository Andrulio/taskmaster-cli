"""
taskmaster - A blazing-fast CLI productivity tool
Track tasks, habits, and daily focus sessions from your terminal.
"""

import json
import os
from datetime import datetime, date
from pathlib import Path
from typing import Optional
import typer
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.progress import Progress, SpinnerColumn, TextColumn, BarColumn
from rich.text import Text
from rich.prompt import Confirm
from rich import box
from rich.columns import Columns
from rich.align import Align

app = typer.Typer(
    name="taskmaster",
    help="⚡ Terminal productivity tool — tasks, habits, focus.",
    rich_markup_mode="rich",
    no_args_is_help=True,
)

console = Console()

DATA_FILE = Path.home() / ".taskmaster" / "data.json"


# ─── Data helpers ────────────────────────────────────────────────────────────

def load_data() -> dict:
    DATA_FILE.parent.mkdir(parents=True, exist_ok=True)
    if not DATA_FILE.exists():
        return {"tasks": [], "habits": [], "sessions": [], "next_id": 1}
    with open(DATA_FILE) as f:
        return json.load(f)


def save_data(data: dict):
    DATA_FILE.parent.mkdir(parents=True, exist_ok=True)
    with open(DATA_FILE, "w") as f:
        json.dump(data, f, indent=2, default=str)


def today() -> str:
    return date.today().isoformat()


# ─── Task commands ────────────────────────────────────────────────────────────

task_app = typer.Typer(help="Manage your tasks.")
app.add_typer(task_app, name="task")


@task_app.command("add")
def task_add(
    title: str = typer.Argument(..., help="Task description"),
    priority: str = typer.Option("medium", "--priority", "-p", help="low | medium | high"),
    due: Optional[str] = typer.Option(None, "--due", "-d", help="Due date YYYY-MM-DD"),
):
    """Add a new task."""
    data = load_data()
    task = {
        "id": data["next_id"],
        "title": title,
        "priority": priority,
        "due": due,
        "done": False,
        "created": today(),
    }
    data["tasks"].append(task)
    data["next_id"] += 1
    save_data(data)
    console.print(
        Panel(
            f"[bold green]✓[/] [white]{title}[/]\n"
            f"  [dim]Priority:[/] {_priority_badge(priority)}  "
            + (f"[dim]Due:[/] [yellow]{due}[/]" if due else ""),
            title="[bold cyan]Task added[/]",
            border_style="cyan",
            expand=False,
        )
    )


@task_app.command("done")
def task_done(task_id: int = typer.Argument(..., help="Task ID to mark complete")):
    """Mark a task as done."""
    data = load_data()
    for t in data["tasks"]:
        if t["id"] == task_id:
            t["done"] = True
            save_data(data)
            console.print(f"[bold green]✓ Done:[/] [strike dim]{t['title']}[/]")
            return
    console.print(f"[red]Task #{task_id} not found.[/]")


@task_app.command("delete")
def task_delete(task_id: int = typer.Argument(..., help="Task ID to delete")):
    """Delete a task."""
    data = load_data()
    before = len(data["tasks"])
    data["tasks"] = [t for t in data["tasks"] if t["id"] != task_id]
    if len(data["tasks"]) < before:
        save_data(data)
        console.print(f"[red]🗑  Task #{task_id} deleted.[/]")
    else:
        console.print(f"[red]Task #{task_id} not found.[/]")


@task_app.command("list")
def task_list(
    show_done: bool = typer.Option(False, "--all", "-a", help="Show completed tasks too"),
):
    """List all tasks."""
    data = load_data()
    tasks = data["tasks"] if show_done else [t for t in data["tasks"] if not t["done"]]

    if not tasks:
        console.print("[dim]No tasks found. Add one with [bold]task add[/bold].[/]")
        return

    table = Table(
        box=box.ROUNDED,
        border_style="bright_black",
        header_style="bold cyan",
        show_lines=False,
        expand=False,
    )
    table.add_column("#", style="dim", width=4)
    table.add_column("Task", min_width=30)
    table.add_column("Priority", justify="center", width=10)
    table.add_column("Due", justify="center", width=12)
    table.add_column("Status", justify="center", width=8)

    for t in tasks:
        status = "[green]✓[/]" if t["done"] else "[yellow]○[/]"
        title_text = f"[dim strike]{t['title']}[/]" if t["done"] else t["title"]
        due_text = f"[yellow]{t['due']}[/]" if t.get("due") else "[dim]—[/]"
        table.add_row(
            str(t["id"]),
            title_text,
            _priority_badge(t["priority"]),
            due_text,
            status,
        )

    console.print()
    console.print(table)
    pending = sum(1 for t in data["tasks"] if not t["done"])
    console.print(f"\n[dim]  {pending} pending · {len(data['tasks']) - pending} done[/]")


# ─── Habit commands ───────────────────────────────────────────────────────────

habit_app = typer.Typer(help="Track daily habits.")
app.add_typer(habit_app, name="habit")


@habit_app.command("add")
def habit_add(name: str = typer.Argument(..., help="Habit name")):
    """Add a new habit to track."""
    data = load_data()
    habit = {"name": name, "logs": [], "created": today()}
    data["habits"].append(habit)
    save_data(data)
    console.print(f"[bold green]✓[/] Habit '[cyan]{name}[/]' added.")


@habit_app.command("log")
def habit_log(name: str = typer.Argument(..., help="Habit name to log today")):
    """Mark a habit as done for today."""
    data = load_data()
    for h in data["habits"]:
        if h["name"].lower() == name.lower():
            if today() in h["logs"]:
                console.print(f"[yellow]Already logged '[cyan]{name}[/]' today.[/]")
                return
            h["logs"].append(today())
            save_data(data)
            streak = _streak(h["logs"])
            console.print(
                Panel(
                    f"[bold green]✓[/] [white]{name}[/]\n"
                    f"  [dim]Current streak:[/] [bold yellow]🔥 {streak} day{'s' if streak != 1 else ''}[/]",
                    title="[bold cyan]Habit logged[/]",
                    border_style="cyan",
                    expand=False,
                )
            )
            return
    console.print(f"[red]Habit '{name}' not found.[/]")


@habit_app.command("list")
def habit_list():
    """Show all habits with streak info."""
    data = load_data()
    if not data["habits"]:
        console.print("[dim]No habits yet. Add one with [bold]habit add[/bold].[/]")
        return

    table = Table(box=box.ROUNDED, border_style="bright_black", header_style="bold cyan")
    table.add_column("Habit", min_width=20)
    table.add_column("Streak 🔥", justify="center", width=12)
    table.add_column("Total", justify="center", width=8)
    table.add_column("Today", justify="center", width=8)

    for h in data["habits"]:
        streak = _streak(h["logs"])
        done_today = "[green]✓[/]" if today() in h["logs"] else "[dim]○[/]"
        table.add_row(
            h["name"],
            f"[yellow]{streak}[/]" if streak > 0 else "[dim]0[/]",
            str(len(h["logs"])),
            done_today,
        )

    console.print()
    console.print(table)


# ─── Focus / Pomodoro ─────────────────────────────────────────────────────────

@app.command()
def focus(
    minutes: int = typer.Option(25, "--minutes", "-m", help="Focus duration in minutes"),
    task: Optional[str] = typer.Option(None, "--task", "-t", help="What are you working on?"),
):
    """🎯 Start a focus session (Pomodoro-style)."""
    import time

    label = task or "Deep work"
    total_seconds = minutes * 60

    console.print()
    console.print(
        Panel(
            f"[bold white]{label}[/]\n[dim]Duration: {minutes} minutes[/]",
            title="[bold cyan]🎯 Focus session started[/]",
            border_style="cyan",
            expand=False,
        )
    )
    console.print()

    try:
        with Progress(
            SpinnerColumn(style="cyan"),
            TextColumn("[bold cyan]{task.description}"),
            BarColumn(bar_width=40, style="cyan", complete_style="green"),
            TextColumn("[dim]{task.percentage:>3.0f}%[/]"),
            console=console,
            transient=False,
        ) as progress:
            t = progress.add_task(f"[cyan]{label}", total=total_seconds)
            for _ in range(total_seconds):
                time.sleep(1)
                progress.advance(t)
    except KeyboardInterrupt:
        console.print("\n[yellow]⏸  Session interrupted.[/]")
        return

    # Log session
    data = load_data()
    data["sessions"].append({"task": label, "minutes": minutes, "date": today()})
    save_data(data)

    console.print()
    console.print(
        Panel(
            "[bold green]✓ Session complete![/]\n"
            f"[dim]Take a short break, then come back stronger.[/]",
            title="[bold green]🏆 Done[/]",
            border_style="green",
            expand=False,
        )
    )


# ─── Dashboard ────────────────────────────────────────────────────────────────

@app.command()
def dashboard():
    """📊 Show today's overview — tasks, habits, focus time."""
    data = load_data()

    console.print()
    console.print(
        Align.center(
            Text("⚡ TASKMASTER", style="bold cyan", justify="center")
        )
    )
    console.print(
        Align.center(Text(f"[ {today()} ]", style="dim", justify="center"))
    )
    console.print()

    # Tasks summary
    pending = [t for t in data["tasks"] if not t["done"]]
    high_prio = [t for t in pending if t["priority"] == "high"]

    tasks_text = (
        f"[bold white]{len(pending)}[/] pending tasks\n"
        + (f"[red]{len(high_prio)} high priority[/]" if high_prio else "[dim]No urgent tasks[/]")
    )

    # Habits today
    total_habits = len(data["habits"])
    done_today = sum(1 for h in data["habits"] if today() in h["logs"])
    habits_text = (
        f"[bold white]{done_today}/{total_habits}[/] habits done today\n"
        + ("[green]🔥 Perfect day![/]" if done_today == total_habits and total_habits > 0
           else f"[dim]{total_habits - done_today} remaining[/]")
    )

    # Focus today
    today_sessions = [s for s in data["sessions"] if s["date"] == today()]
    focus_minutes = sum(s["minutes"] for s in today_sessions)
    focus_text = (
        f"[bold white]{focus_minutes}[/] minutes focused\n"
        f"[dim]{len(today_sessions)} session{'s' if len(today_sessions) != 1 else ''}[/]"
    )

    panels = [
        Panel(tasks_text, title="[cyan]Tasks[/]", border_style="cyan", width=26),
        Panel(habits_text, title="[cyan]Habits[/]", border_style="cyan", width=26),
        Panel(focus_text, title="[cyan]Focus[/]", border_style="cyan", width=26),
    ]

    console.print(Columns(panels, equal=True, expand=False))

    # High priority tasks
    if high_prio:
        console.print()
        console.print("[bold red]⚠  High priority:[/]")
        for t in high_prio[:3]:
            console.print(f"  [red]•[/] {t['title']}" + (f" [dim](due {t['due']})[/]" if t.get("due") else ""))

    console.print()


# ─── Helpers ─────────────────────────────────────────────────────────────────

def _priority_badge(priority: str) -> str:
    return {
        "high": "[bold red]high[/]",
        "medium": "[yellow]medium[/]",
        "low": "[dim]low[/]",
    }.get(priority, priority)


def _streak(logs: list[str]) -> int:
    if not logs:
        return 0
    sorted_logs = sorted(logs, reverse=True)
    streak = 0
    check = date.today()
    for log in sorted_logs:
        if date.fromisoformat(log) == check:
            streak += 1
            check = date.fromordinal(check.toordinal() - 1)
        else:
            break
    return streak


if __name__ == "__main__":
    app()
