from __future__ import annotations



from typing import ClassVar



import numpy as np



from pandas.core.dtypes.base import register_extension_dtype

from pandas.core.dtypes.common import is_float_dtype



from pandas.core.arrays.numeric import (

    NumericArray,

    NumericDtype,

)





class FloatingDtype(NumericDtype):

    



                                                       

    _internal_fill_value = np.nan

    _default_np_dtype = np.dtype(np.float64)

    _checker = is_float_dtype



    def construct_array_type(self) -> type[FloatingArray]:

        

        return FloatingArray



    @classmethod

    def _get_dtype_mapping(cls) -> dict[np.dtype, FloatingDtype]:

        return NUMPY_FLOAT_TO_DTYPE



    @classmethod

    def _safe_cast(cls, values: np.ndarray, dtype: np.dtype, copy: bool) -> np.ndarray:

        

                                                                      

                                           

        return values.astype(dtype, copy=copy)





class FloatingArray(NumericArray):

    



    _dtype_cls = FloatingDtype





_dtype_docstring = """
An ExtensionDtype for {dtype} data.

This dtype uses ``pd.NA`` as missing value indicator.

Attributes
----------
None

Methods
-------
None

See Also
--------
CategoricalDtype : Type for categorical data with the categories and orderedness.
IntegerDtype : An ExtensionDtype to hold a single size & kind of integer dtype.
StringDtype : An ExtensionDtype for string data.

Examples
--------
For Float32Dtype:

>>> ser = pd.Series([2.25, pd.NA], dtype=pd.Float32Dtype())
>>> ser.dtype
Float32Dtype()

For Float64Dtype:

>>> ser = pd.Series([2.25, pd.NA], dtype=pd.Float64Dtype())
>>> ser.dtype
Float64Dtype()
"""



                  





@register_extension_dtype

class Float32Dtype(FloatingDtype):

    type = np.float32

    name: ClassVar[str] = "Float32"

    __doc__ = _dtype_docstring.format(dtype="float32")





@register_extension_dtype

class Float64Dtype(FloatingDtype):

    type = np.float64

    name: ClassVar[str] = "Float64"

    __doc__ = _dtype_docstring.format(dtype="float64")





NUMPY_FLOAT_TO_DTYPE: dict[np.dtype, FloatingDtype] = {

    np.dtype(np.float32): Float32Dtype(),

    np.dtype(np.float64): Float64Dtype(),

}

