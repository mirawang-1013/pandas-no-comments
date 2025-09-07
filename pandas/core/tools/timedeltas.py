



from __future__ import annotations



from typing import (

    TYPE_CHECKING,

    Any,

    overload,

)



import numpy as np



from pandas._libs import lib

from pandas._libs.tslibs import (

    NaT,

    NaTType,

)

from pandas._libs.tslibs.timedeltas import (

    Timedelta,

    disallow_ambiguous_unit,

    parse_timedelta_unit,

)



from pandas.core.dtypes.common import is_list_like

from pandas.core.dtypes.dtypes import ArrowDtype

from pandas.core.dtypes.generic import (

    ABCIndex,

    ABCSeries,

)



from pandas.core.arrays.timedeltas import sequence_to_td64ns



if TYPE_CHECKING:

    from collections.abc import Hashable

    from datetime import timedelta



    from pandas._libs.tslibs.timedeltas import UnitChoices

    from pandas._typing import (

        ArrayLike,

        DateTimeErrorChoices,

    )



    from pandas import (

        Index,

        Series,

        TimedeltaIndex,

    )





@overload

def to_timedelta(

    arg: str | float | timedelta,

    unit: UnitChoices | None = ...,

    errors: DateTimeErrorChoices = ...,

) -> Timedelta: ...





@overload

def to_timedelta(

    arg: Series,

    unit: UnitChoices | None = ...,

    errors: DateTimeErrorChoices = ...,

) -> Series: ...





@overload

def to_timedelta(

    arg: list | tuple | range | ArrayLike | Index,

    unit: UnitChoices | None = ...,

    errors: DateTimeErrorChoices = ...,

) -> TimedeltaIndex: ...





def to_timedelta(

    arg: str

    | int

    | float

    | timedelta

    | list

    | tuple

    | range

    | ArrayLike

    | Index

    | Series,

    unit: UnitChoices | None = None,

    errors: DateTimeErrorChoices = "raise",

) -> Timedelta | TimedeltaIndex | Series | NaTType | Any:

    

    if unit is not None:

        unit = parse_timedelta_unit(unit)

        disallow_ambiguous_unit(unit)



    if errors not in ("raise", "coerce"):

        raise ValueError("errors must be one of 'raise', or 'coerce'.")



    if arg is None:

        return arg

    elif isinstance(arg, ABCSeries):

        values = _convert_listlike(arg._values, unit=unit, errors=errors)

        return arg._constructor(values, index=arg.index, name=arg.name)

    elif isinstance(arg, ABCIndex):

        return _convert_listlike(arg, unit=unit, errors=errors, name=arg.name)

    elif isinstance(arg, np.ndarray) and arg.ndim == 0:

                                                

                                                                                

                                                                         

                                                                                 

                                  

        arg = lib.item_from_zerodim(arg)                            

    elif is_list_like(arg) and getattr(arg, "ndim", 1) == 1:

        return _convert_listlike(arg, unit=unit, errors=errors)

    elif getattr(arg, "ndim", 1) > 1:

        raise TypeError(

            "arg must be a string, timedelta, list, tuple, 1-d array, or Series"

        )



    if isinstance(arg, str) and unit is not None:

        raise ValueError("unit must not be specified if the input is/contains a str")



                                                     

    return _coerce_scalar_to_timedelta_type(arg, unit=unit, errors=errors)





def _coerce_scalar_to_timedelta_type(

    r, unit: UnitChoices | None = "ns", errors: DateTimeErrorChoices = "raise"

) -> Timedelta | NaTType:

    

    result: Timedelta | NaTType



    try:

        result = Timedelta(r, unit)

    except ValueError:

        if errors == "raise":

            raise

                

        result = NaT



    return result





def _convert_listlike(

    arg,

    unit: UnitChoices | None = None,

    errors: DateTimeErrorChoices = "raise",

    name: Hashable | None = None,

):

    

    arg_dtype = getattr(arg, "dtype", None)

    if isinstance(arg, (list, tuple)) or arg_dtype is None:

        arg = np.array(arg, dtype=object)

    elif isinstance(arg_dtype, ArrowDtype) and arg_dtype.kind == "m":

        return arg



    td64arr = sequence_to_td64ns(arg, unit=unit, errors=errors, copy=False)[0]



    from pandas import TimedeltaIndex



    value = TimedeltaIndex(td64arr, name=name)

    return value

