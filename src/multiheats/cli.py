from pathlib import Path
from typing import Annotated

import typer

from multiheats.create_profiles import build_lunaicy_profile
from multiheats.exporter import TempProfileExporter
from multiheats.inputs import LunaIcyParams, TempEvolParams
from multiheats.solvers import ImplicitSolver

app = typer.Typer(name="MultiHeaTS")
ice_sim_app = typer.Typer()
app.add_typer(ice_sim_app, name="lunaicy", help="Ice Simulations CLI")


@app.callback()
def callback():
    """
    MultiHeaTS
    """


@app.command()
def solve():
    """
    Solve a simple example with file parameters
    """
    typer.echo("Solving heat equation")


@ice_sim_app.command()
def profile_simulation(
    file_config: Annotated[
        Path,
        typer.Option(
            "--cfg",
            "-c",
            help="Config path",
            exists=True,
            file_okay=True,
            dir_okay=False,
            writable=False,
            readable=True,
            resolve_path=True,
        ),
    ],
    result_name: Annotated[
        str, typer.Option("--name", "-n", help="Name of the output")
    ],
    output_format: Annotated[
        str, typer.Option("--out-fmt", "-of", help="Output format")
    ],
    output_folder: Annotated[
        Path | None,
        typer.Option(
            "--output-folder",
            "-o",
            help="Output folder",
            exists=True,
            file_okay=False,
            dir_okay=True,
            writable=True,
            readable=True,
            resolve_path=True,
        ),
    ] = None,
    albedo: Annotated[float | None, typer.Option("--alb", "-a", help="Albedo")] = None,
    latitude: Annotated[
        float | None, typer.Option("--lat", "-l", help="Latitude")
    ] = None,
    longitude: Annotated[
        float | None, typer.Option("--long", "-L", help="Longitude")
    ] = None,
    porosity: Annotated[
        float | None, typer.Option("--phi0", "-p", help="Porosity")
    ] = None,
    grain_radius: Annotated[
        float | None, typer.Option("--rg", "-r", help="Grain radius")
    ] = None,
):
    """
    Solves a profile based on ice params
    """
    cfg = LunaIcyParams.from_toml_config(file_config)
    if cfg.nt is None or cfg.dt is None:
        raise ValueError(
            f"`dt` and `nt` must not be None. Something went wrong in {cfg.__class__.__name__}'s initialization:\n{cfg}"
        )

    # Change using the CLI args
    if albedo is not None:
        cfg.explorable.alb = albedo

    if latitude is not None:
        cfg.explorable.lat = latitude

    if longitude is not None:
        cfg.explorable.long = longitude

    if porosity is not None:
        cfg.explorable.phi0 = porosity

    if grain_radius is not None:
        cfg.explorable.rg = grain_radius

    prof = build_lunaicy_profile(cfg)
    typer.echo(prof)

    # Solving
    solver = ImplicitSolver(prof)
    exporter = TempProfileExporter(
        fmt=output_format, result_name=result_name, output_folder=output_folder
    )
    temps = solver.temp_evolution(
        prof,
        TempEvolParams(
            nt=cfg.nt,
            tf=cfg.time.tf,
            alb=cfg.explorable.alb,
            distance=cfg.orbit.distance,
            diurn_per=cfg.orbit.diurn_per,
            dt=cfg.dt,
        ),
    )
    exporter.export(temps, prof.spaces)
