import typer

app = typer.Typer(
    name="taskmaster",
    help="⚡ Terminal productivity tool — tasks, habits, focus.",
    rich_markup_mode="rich",
    no_args_is_help=True,
)