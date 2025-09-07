from __future__ import annotations



from typing import TYPE_CHECKING



import numpy as np



from pandas.core.dtypes.missing import (

    isna,

    na_value_for_dtype,

)



if TYPE_CHECKING:

    from pandas._typing import (

        ArrayLike,

        Scalar,

        npt,

    )





def quantile_compat(

    values: ArrayLike, qs: npt.NDArray[np.float64], interpolation: str

) -> ArrayLike:

    

    if isinstance(values, np.ndarray):

        fill_value = na_value_for_dtype(values.dtype, compat=False)

        mask = isna(values)

        return quantile_with_mask(values, mask, fill_value, qs, interpolation)

    else:

        return values._quantile(qs, interpolation)





def quantile_with_mask(

    values: np.ndarray,

    mask: npt.NDArray[np.bool_],

    fill_value,

    qs: npt.NDArray[np.float64],

    interpolation: str,

) -> np.ndarray:

    

    assert values.shape == mask.shape

    if values.ndim == 1:

                                        

        values = np.atleast_2d(values)

        mask = np.atleast_2d(mask)

        res_values = quantile_with_mask(values, mask, fill_value, qs, interpolation)

        return res_values[0]



    assert values.ndim == 2



    is_empty = values.shape[1] == 0



    if is_empty:

                                       

                                  

        flat = np.full(len(qs), fill_value)

        result = np.repeat(flat, len(values)).reshape(len(values), len(qs))

    else:

        result = _nanquantile(

            values,

            qs,

            na_value=fill_value,

            mask=mask,

            interpolation=interpolation,

        )



        result = np.asarray(result)                            

        result = result.T



    return result





def _nanquantile_1d(

    values: np.ndarray,

    mask: npt.NDArray[np.bool_],

    qs: npt.NDArray[np.float64],

    na_value: Scalar,

    interpolation: str,

) -> Scalar | np.ndarray:

    

                                            

    values = values[~mask]



    if len(values) == 0:

                                                                             

                                                          

                                                                 

        return np.full(len(qs), na_value)



    return np.quantile(

        values,

        qs,

                                                                     

                                                                            

                                             

        method=interpolation,                               

    )





def _nanquantile(

    values: np.ndarray,

    qs: npt.NDArray[np.float64],

    *,

    na_value,

    mask: npt.NDArray[np.bool_],

    interpolation: str,

):

    



    if values.dtype.kind in "mM":

                                                                   

        result = _nanquantile(

            values.view("i8"),

            qs=qs,

            na_value=na_value.view("i8"),

            mask=mask,

            interpolation=interpolation,

        )



                                                                         

                                                  

        return result.astype(values.dtype)



    if mask.any():

                                                             

        assert mask.shape == values.shape

        result = [

            _nanquantile_1d(val, m, qs, na_value, interpolation=interpolation)                          

            for (val, m) in zip(list(values), list(mask))

        ]

        if values.dtype.kind == "f":

                               

            result = np.asarray(result, dtype=values.dtype).T

        else:

            result = np.asarray(result).T

            if (

                result.dtype != values.dtype

                and not mask.all()

                and (result == result.astype(values.dtype, copy=False)).all()

            ):

                                                            

                                                                            

                                                                                    

                result = result.astype(values.dtype, copy=False)

        return result

    else:

        return np.quantile(

            values,

            qs,

            axis=1,

                                                                               

                                                                           

                                                      

            method=interpolation,                               

        )

