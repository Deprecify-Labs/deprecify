"""`python -m deprecify`: the same as the `deprecify` command, for when it isn't on PATH."""

from deprecify.cli import app

app(prog_name="deprecify")
