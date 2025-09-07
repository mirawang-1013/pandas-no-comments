



from __future__ import annotations



import inspect

import types

from typing import TYPE_CHECKING



import numpy as np



from pandas.compat._optional import import_optional_dependency

from pandas.errors import NumbaUtilError



if TYPE_CHECKING:

    from collections.abc import Callable



GLOBAL_USE_NUMBA: bool = False





def maybe_use_numba(engine: str | None) -> bool:

    

    return engine == "numba" or (engine is None and GLOBAL_USE_NUMBA)





def set_use_numba(enable: bool = False) -> None:

    global GLOBAL_USE_NUMBA

    if enable:

        import_optional_dependency("numba")

    GLOBAL_USE_NUMBA = enable





def get_jit_arguments(engine_kwargs: dict[str, bool] | None = None) -> dict[str, bool]:

    

    if engine_kwargs is None:

        engine_kwargs = {}



    nopython = engine_kwargs.get("nopython", True)

    nogil = engine_kwargs.get("nogil", False)

    parallel = engine_kwargs.get("parallel", False)

    return {"nopython": nopython, "nogil": nogil, "parallel": parallel}





def jit_user_function(func: Callable) -> Callable:

    

    if TYPE_CHECKING:

        import numba

    else:

        numba = import_optional_dependency("numba")



    if numba.extending.is_jitted(func):

                                                 

        numba_func = func

    elif getattr(np, func.__name__, False) is func or isinstance(

        func, types.BuiltinFunctionType

    ):

                                                       

                                            

        numba_func = func

    else:

        numba_func = numba.extending.register_jitable(func)



    return numba_func





_sentinel = object()





def prepare_function_arguments(

    func: Callable, args: tuple, kwargs: dict, *, num_required_args: int

) -> tuple[tuple, dict]:

    

    if not kwargs:

        return args, kwargs



                                                                                     

    signature = inspect.signature(func)

    arguments = signature.bind(*[_sentinel] * num_required_args, *args, **kwargs)

    arguments.apply_defaults()

                                            

                                                                         

                                                                 

    args = arguments.args

    kwargs = arguments.kwargs



    if kwargs:

                                                                

                                                                 

                                        



        raise NumbaUtilError(

            "numba does not support keyword-only arguments"

            "https://github.com/numba/numba/issues/2916, "

            "https://github.com/numba/numba/issues/6846"

        )



    args = args[num_required_args:]

    return args, kwargs

