from pathlib import Path
from typing import Self

import tomli
from pydantic import BaseModel, model_validator


class LunaIcySaveParams(BaseModel):
    """Run parameters

    Probably not needed for the API since it's mostly for local development

    API runs with 1 profile for the machine. But, the output can be passed as a result

    Args:
        write: bool = True  # Allows saving output in a file [true]
        force_write: bool = False  # Forces overwrite if output name exists [false]
        show_pbar: bool = True  # Shows progress [true]
        debug: bool = False  # For debugging [false]
        filename: Path = Path("output")  # Name of the output file ["output"] + .h5
        outdir: Path = Path("../../data/")  # Path of the output directory ["../../data/"]
    """

    write: bool = True  # Allows saving output in a file [true]
    force_write: bool = False  # Forces overwrite if output name exists [false]
    show_pbar: bool = True  # Shows progress [true]
    debug: bool = False  # For debugging [false]
    filename: Path = Path("output")  # Name of the output file ["output"] + .h5
    outdir: Path = Path("../../data/")  # Path of the output directory ["../../data/"]


class LunaIcyTimeParams(BaseModel):
    """LunaIcy's time parameters

    Args:
        tf (float): Simulation time in years. Defaults to 1e2.
        step_per_day (float): Nbr of timesteps per day. Defaults to 60
        save_per (float): Saving period in in heliorb period units (see orbital params). Defaults to 1.1
    """

    tf: float = 1e2  # (years) Simulation time [1e2]
    step_per_day: float = 60  # Nbr of timesteps per day [60]
    save_per: float = 1.1  # (*heliorb_per) Saving period [1.1]

    @model_validator(mode="after")
    def convert_params(self) -> Self:
        # Convert to SI units
        self.tf = self.tf * 365.25636
        return self


class LunaIcyOrbitParams(BaseModel):
    r"""LanIcy's orbital parameters

    Note:
        The distance to the Sun might be redundant with the coord params

    Args:
        diurn_per (float): Diurnal period  in days. Defaults to 3.551181.
        heliorb_per (float): Heliocentric orbital period  in years. Defaults to 11.8618.
        distance (float): Distance to the Sun. Defaults to 780e9.
        bodyname (str): Wields the info of the body. Defaults to "Europa".
    """

    diurn_per: float = 3.551181  # (days)  Diurnal period [3.551181]
    heliorb_per: float = 11.8618  # (years) Heliocentric orbital period [11.8618]
    distance: float = 780e9  # (m) Distance to the Sun /!\ redundant with coord  [780e9]
    bodyname: str = "Europa"  # Not used anywhere, just for info ["Europa"]

    @model_validator(mode="after")
    def convert_params(self) -> Self:
        # Convert to SI units
        self.diurn_per = self.diurn_per * 23.934472
        self.heliorb_per = self.heliorb_per * 365.25636
        return self


class LunaIcyEquilibriumParams(BaseModel):
    """LunaIcy equilibrium params

    Args:
        skip_eq (bool): Skips equilibrium temp search. Defaults to False.
        temp_eq_skip (float): The equilibrium temperature in Kelvin, if `skip_eq` is enabled. Defaults to 100
        orbit2eq (float): Minimal number of orbits to reach equilibrium in heliorb period units (see orbital params). Defaults to 20
    """

    skip_eq: bool = False  # Skip equilibrium temp search [false]
    temp_eq_skip: float = 100  # (K) Eq. temp if {skipeq} is true [100]
    orbit2eq: float = 20  # (*heliorb_per) Min nbr of orbits to reach eq [20]


class LunaIcyEclipseParams(BaseModel):
    """LunaIcy's ecliptic parameters

    Args:
        eclipse_on (bool): Whether the eclipse simulation should be turned on or not. Defaults to False.
        ecli_span (float): The duration of the Europa eclipse in seconds, according to Y. Ashkenazy (2019). Defaults to 10125.1.
    """

    eclipse_on: bool = False  # Turn on eclipse simulation [false]
    ecli_span: float = 10125.1  # (s) Europa Eclipse duration Ashkenazy2019 [10125.1]
    ecli_center: float = 180  # (degrees) TOD of center eclipse for long 0 [180]


class LunaIcyExplorableParams(BaseModel):
    """LunaIcy's explorable params

    Args:
        alb (float): Bond albedo. Defaults to 0.6
        lat (float): Latitude. Defaults to 0.
        long (float): Longitude. Defaults to 180.
        phi0 (float): Porosity. Defaults to 0.5
    """

    alb: float = 0.6  # Bond albedo [0.6]
    lat: float = 0  # Latitude [0]
    long: float = 180  # Longitude [180]
    phi0: float = 0.5  # Porosity [0.5]
    # Not listed in config
    rg: float = 1e-2  # Radius grain


class LunaIcyInitSpaceParams(BaseModel):
    """LunaIcy spatial params for the initialization

    Args:
        nx (int): Nbr of points on the spatial grid. Defaults to 50.
        xmin (int): Top surface in meters. Defaults to 0.
        xmax (int): Max depth in meters. Defailts to 50.
        xpower (int): Power for uneven spacing of the grid. Defaults to 5.
    """

    nx: int = 50  # Nbr of points on the spatial grid [50]
    xmin: float = 0  # (m) Top surface [0]
    xmax: float = 50  # (m) Max depth [50]
    xpower: int = 5  # Power for uneven spacing of the grid [5]


class LunaIcyInitHeatParams(BaseModel):
    """LunaIcy heat params for the initialization, for thermodynamics, density and compaction by gravity

    Args:
        eps (float): Emissivity, staying close to typical icy moons. Defaults to 0.9.
        cp (float): Heat capacity, for water ice, in SI. Defaults to 839
        cond (float): The heat conductivity in SI. This parameter is ignored if meta is on. Defaults to 0.0234.
            Inertia is reached at 95 SI.
        rho_bulk (float): Density of the bulk material in kg.m-3, close to water ice's. Defaults to 934.
        gravity (float): Surface gravity in m.s-2. Defaults to 0  (no compaction).
    """

    eps: float = 0.9  # Emissivity [0.9] -> typical icy moons
    cp: float = 839  # (SI) Heat Capacity [839] -> water ice
    cond: float = 0.0234  # (SI) Heat conductivity. IGNORED if meta ON. Else [0.0234] -> inertia 95 SI.
    # Density
    rho_bulk: float = 934  # (kg.m-3) Density of the bulk material [917] -> water ice
    # Compaction by gravity
    gravity: float = 0  # (m.s-2) Surface gravity (0 = no compaction) [0]


class LunaIcyParams(BaseModel):
    """Params for LunaIcy runs to estimate the temperature profile"""

    save: LunaIcySaveParams
    time: LunaIcyTimeParams
    orbit: LunaIcyOrbitParams
    equilibrium: LunaIcyEquilibriumParams
    eclipse: LunaIcyEclipseParams
    explorable: LunaIcyExplorableParams
    init_space: LunaIcyInitSpaceParams
    init_heat: LunaIcyInitHeatParams
    # Only computed post-processing
    dt: float | None = None
    nt: int | None = None

    @model_validator(mode="after")
    def convert_params(self) -> Self:
        # Convert to SI units
        self.time.save_per = self.time.save_per * self.orbit.heliorb_per
        self.equilibrium.orbit2eq = self.equilibrium.orbit2eq * self.orbit.heliorb_per
        self.dt = self.orbit.diurn_per / self.time.step_per_day
        self.nt = int(self.time.tf / self.dt)
        return self

    @classmethod
    def from_toml_config(cls, toml_file: Path) -> "LunaIcyParams":
        toml_file = tomli.loads(toml_file.read_text())["parameters"]
        return cls.model_validate(toml_file)


class TempEvolParams(BaseModel):
    """Parameters necessary for the solver to compute its temperature evolution.

    Args:
        BaseModel (_type_): _description_
    """

    nt: int
    tf: float
    alb: float
    distance: float
    diurn_per: float
    dt: float
