import typer

app = typer.Typer(name="MultiHeaTS")


@app.callback()
def callback():
    """
    MultiHeaTS
    """


@app.command()
def solve():
    """
    Solve a simple example with parameters int
    """
    typer.echo("Solving heat equation")
