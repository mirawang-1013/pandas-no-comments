



from __future__ import annotations



import os

import platform

import sys

from typing import TYPE_CHECKING



from pandas.compat._constants import (

    IS64,

    ISMUSL,

    PY312,

    PYPY,

    WASM,

)

from pandas.compat.numpy import is_numpy_dev

from pandas.compat.pyarrow import (

    HAS_PYARROW,

    pa_version_under12p1,

    pa_version_under13p0,

    pa_version_under14p0,

    pa_version_under14p1,

    pa_version_under16p0,

    pa_version_under17p0,

    pa_version_under18p0,

    pa_version_under19p0,

    pa_version_under20p0,

    pa_version_under21p0,

)



if TYPE_CHECKING:

    from pandas._typing import F





def set_function_name(f: F, name: str, cls: type) -> F:

    

    f.__name__ = name

    f.__qualname__ = f"{cls.__name__}.{name}"

    f.__module__ = cls.__module__

    return f





def is_platform_little_endian() -> bool:

    

    return sys.byteorder == "little"





def is_platform_windows() -> bool:

    

    return sys.platform in ["win32", "cygwin"]





def is_platform_linux() -> bool:

    

    return sys.platform == "linux"





def is_platform_mac() -> bool:

    

    return sys.platform == "darwin"





def is_platform_arm() -> bool:

    

    return platform.machine() in ("arm64", "aarch64") or platform.machine().startswith(

        "armv"

    )





def is_platform_power() -> bool:

    

    return platform.machine() in ("ppc64", "ppc64le")





def is_platform_riscv64() -> bool:

    

    return platform.machine() == "riscv64"





def is_ci_environment() -> bool:

    

    return os.environ.get("PANDAS_CI", "0") == "1"





__all__ = [

    "HAS_PYARROW",

    "IS64",

    "ISMUSL",

    "PY312",

    "PYPY",

    "WASM",

    "is_numpy_dev",

    "pa_version_under12p1",

    "pa_version_under13p0",

    "pa_version_under14p0",

    "pa_version_under14p1",

    "pa_version_under16p0",

    "pa_version_under17p0",

    "pa_version_under18p0",

    "pa_version_under19p0",

    "pa_version_under20p0",

    "pa_version_under21p0",

]

