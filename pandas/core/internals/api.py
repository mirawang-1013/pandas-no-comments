



from __future__ import annotations



from typing import TYPE_CHECKING

import warnings



import numpy as np



from pandas._libs.internals import BlockPlacement

from pandas.errors import Pandas4Warning



from pandas.core.dtypes.common import pandas_dtype

from pandas.core.dtypes.dtypes import (

    DatetimeTZDtype,

    ExtensionDtype,

    PeriodDtype,

)



from pandas.core.arrays import (

    DatetimeArray,

    TimedeltaArray,

)

from pandas.core.construction import extract_array

from pandas.core.internals.blocks import (

    DatetimeLikeBlock,

    check_ndim,

    ensure_block_shape,

    extract_pandas_array,

    get_block_type,

    maybe_coerce_values,

)



if TYPE_CHECKING:

    from pandas._typing import (

        ArrayLike,

        Dtype,

    )



    from pandas.core.internals.blocks import Block





def _make_block(values: ArrayLike, placement: np.ndarray) -> Block:

    

    dtype = values.dtype

    klass = get_block_type(dtype)

    placement_obj = BlockPlacement(placement)



    if (isinstance(dtype, ExtensionDtype) and dtype._supports_2d) or isinstance(

        values, (DatetimeArray, TimedeltaArray)

    ):

        values = ensure_block_shape(values, ndim=2)



    values = maybe_coerce_values(values)

    return klass(values, ndim=2, placement=placement_obj)





class _DatetimeTZBlock(DatetimeLikeBlock):

    



    values: DatetimeArray



    __slots__ = ()





def make_block(

    values, placement, klass=None, ndim=None, dtype: Dtype | None = None

) -> Block:

    

    warnings.warn(

                  

        "make_block is deprecated and will be removed in a future version. "

        "Use pd.api.internals.create_dataframe_from_blocks or "

        "(recommended) higher-level public APIs instead.",

        Pandas4Warning,

        stacklevel=2,

    )



    if dtype is not None:

        dtype = pandas_dtype(dtype)



    values, dtype = extract_pandas_array(values, dtype, ndim)



    from pandas.core.internals.blocks import ExtensionBlock



    if klass is ExtensionBlock and isinstance(values.dtype, PeriodDtype):

                                                             

                                                               

                                                                                 

        klass = None



    if klass is None:

        dtype = dtype or values.dtype

        klass = get_block_type(dtype)



    elif klass is _DatetimeTZBlock and not isinstance(values.dtype, DatetimeTZDtype):

                                             

        values = DatetimeArray._simple_new(

                                                                             

                                                                          

                                                                  

            values,

            dtype=dtype,                          

        )



    if not isinstance(placement, BlockPlacement):

        placement = BlockPlacement(placement)



    ndim = _maybe_infer_ndim(values, placement, ndim)

    if isinstance(values.dtype, (PeriodDtype, DatetimeTZDtype)):

                                                      

                                                                     

        values = extract_array(values, extract_numpy=True)

        values = ensure_block_shape(values, ndim)



    check_ndim(values, placement, ndim)

    values = maybe_coerce_values(values)

    return klass(values, ndim=ndim, placement=placement)





def _maybe_infer_ndim(values, placement: BlockPlacement, ndim: int | None) -> int:

    

    if ndim is None:

                                                                 

        if not isinstance(values.dtype, np.dtype):

            if len(placement) != 1:

                ndim = 1

            else:

                ndim = 2

        else:

            ndim = values.ndim

    return ndim





def maybe_infer_ndim(values, placement: BlockPlacement, ndim: int | None) -> int:

    

    warnings.warn(

        "maybe_infer_ndim is deprecated and will be removed in a future version.",

        Pandas4Warning,

        stacklevel=2,

    )

    return _maybe_infer_ndim(values, placement, ndim)

