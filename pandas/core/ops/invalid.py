



from __future__ import annotations



import operator

from typing import (

    TYPE_CHECKING,

    Any,

    NoReturn,

)



import numpy as np



if TYPE_CHECKING:

    from collections.abc import Callable



    from pandas._typing import (

        ArrayLike,

        Scalar,

        npt,

    )





def invalid_comparison(

    left: ArrayLike,

    right: ArrayLike | list | Scalar,

    op: Callable[[Any, Any], bool],

) -> npt.NDArray[np.bool_]:

    

    if op is operator.eq:

        res_values = np.zeros(left.shape, dtype=bool)

    elif op is operator.ne:

        res_values = np.ones(left.shape, dtype=bool)

    else:

        typ = type(right).__name__

        raise TypeError(f"Invalid comparison between dtype={left.dtype} and {typ}")

    return res_values





def make_invalid_op(name: str) -> Callable[..., NoReturn]:

    



    def invalid_op(self: object, other: object = None) -> NoReturn:

        typ = type(self).__name__

        raise TypeError(f"cannot perform {name} with this index type: {typ}")



    invalid_op.__name__ = name

    return invalid_op

