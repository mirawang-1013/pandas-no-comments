



from __future__ import annotations



import locale

from typing import TYPE_CHECKING



import pytest



if TYPE_CHECKING:

    from collections.abc import Callable

    from pandas._typing import F



from pandas.compat import (

    IS64,

    WASM,

    is_platform_windows,

)

from pandas.compat._optional import import_optional_dependency





def skip_if_installed(package: str) -> pytest.MarkDecorator:

    

    return pytest.mark.skipif(

        bool(import_optional_dependency(package, errors="ignore")),

        reason=f"Skipping because {package} is installed.",

    )





def skip_if_no(package: str, min_version: str | None = None) -> pytest.MarkDecorator:

    

    msg = f"Could not import '{package}'"

    if min_version:

        msg += f" satisfying a min_version of {min_version}"

    return pytest.mark.skipif(

        not bool(

            import_optional_dependency(

                package, errors="ignore", min_version=min_version

            )

        ),

        reason=msg,

    )





skip_if_32bit = pytest.mark.skipif(not IS64, reason="skipping for 32 bit")

skip_if_windows = pytest.mark.skipif(is_platform_windows(), reason="Running on Windows")

skip_if_not_us_locale = pytest.mark.skipif(

    locale.getlocale()[0] != "en_US",

    reason=f"Set local {locale.getlocale()[0]} is not en_US",

)

skip_if_wasm = pytest.mark.skipif(

    WASM,

    reason="does not support wasm",

)





def parametrize_fixture_doc(*args) -> Callable[[F], F]:

    



    def documented_fixture(fixture):

        fixture.__doc__ = fixture.__doc__.format(*args)

        return fixture



    return documented_fixture

