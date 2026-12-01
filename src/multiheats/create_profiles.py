import numpy as np

from multiheats.create_fluxs import guess_ini_temp
from multiheats.inputs import LunaIcyParams
from multiheats.profiles import Profile
from multiheats.thermprops import get_cond_bulk, ice_density_depth


def build_lunaicy_profile(params: LunaIcyParams) -> Profile:
    """Initializes a vertical heat profile of all Icy Moon properties passed in the parameter object.

    Args:
        params (LunaIcyParams): Thermal parameters for a model involving an icy moon

    Returns:
        Profile: The heat temperature profile
    """
    prof = Profile(
        params.init_space.nx,
        params.init_heat.eps,
        params.init_space.xmin,
        params.init_space.xmax,
        params.init_space.xpower,
    )

    # TEMPERATURE
    if params.dt is None:
        raise ValueError(
            f"`dt` must not be None. Something went wrong in {params.__class__.__name__}'s initialization:\n{params}"
        )

    temp_ini: float = guess_ini_temp(
        params.orbit.heliorb_per,
        params.dt,
        params.orbit.distance,
        params.orbit.diurn_per,
        params.explorable.alb,
        params.init_heat.eps,
    )
    prof.temp = np.full(params.init_space.nx, temp_ini, dtype=np.float64)
    print(f"Initial Temp = {round(temp_ini, 1)} K")

    # HEAT PARAMS
    prof.cp = np.full(
        params.init_space.nx, params.init_heat.cp, dtype=np.float64
    )  # Heat Capacity (SI)
    prof.rho = ice_density_depth(
        prof.spaces, params.explorable.phi0, params.init_heat.gravity
    )
    prof.phis = 1 - prof.rho / params.init_heat.rho_bulk  # Porosity profile
    prof.cond_bulk = get_cond_bulk(temp_ini)
    prof.cond = np.full(params.init_space.nx, params.init_heat.cond)
    prof.interf = 0

    return prof
