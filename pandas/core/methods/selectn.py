



from __future__ import annotations



from collections.abc import (

    Hashable,

    Sequence,

)

from typing import (

    TYPE_CHECKING,

    Generic,

    Literal,

    cast,

    final,

)



import numpy as np



from pandas._libs import algos as libalgos



from pandas.core.dtypes.common import (

    is_bool_dtype,

    is_complex_dtype,

    is_integer_dtype,

    is_list_like,

    is_numeric_dtype,

    needs_i8_conversion,

)

from pandas.core.dtypes.dtypes import BaseMaskedDtype



from pandas.core.indexes.api import default_index



if TYPE_CHECKING:

    from pandas._typing import (

        DtypeObj,

        IndexLabel,

        NDFrameT,

    )



    from pandas import (

        DataFrame,

        Index,

        Series,

    )

else:

                                                                         

                                       

    from pandas._typing import T



    NDFrameT = T

    DataFrame = T

    Series = T





class SelectN(Generic[NDFrameT]):

    def __init__(

        self, obj: NDFrameT, n: int, keep: Literal["first", "last", "all"]

    ) -> None:

        self.obj = obj

        self.n = n

        self.keep = keep



        if self.keep not in ("first", "last", "all"):

            raise ValueError('keep must be either "first", "last" or "all"')



    def compute(self, method: str) -> NDFrameT:

        raise NotImplementedError



    @final

    def nlargest(self) -> NDFrameT:

        return self.compute("nlargest")



    @final

    def nsmallest(self) -> NDFrameT:

        return self.compute("nsmallest")



    @final

    @staticmethod

    def is_valid_dtype_n_method(dtype: DtypeObj) -> bool:

        

        if is_numeric_dtype(dtype):

            return not is_complex_dtype(dtype)

        return needs_i8_conversion(dtype)





class SelectNSeries(SelectN[Series]):

    



    def compute(self, method: str) -> Series:

        from pandas.core.reshape.concat import concat



        n = self.n

        dtype = self.obj.dtype

        if not self.is_valid_dtype_n_method(dtype):

            raise TypeError(f"Cannot use method '{method}' with dtype {dtype}")



        if n <= 0:

            return self.obj[[]]



                                                                           

                                             

        original_index: Index = self.obj.index

        default_index = self.obj.reset_index(drop=True)



                                                                      

                                                   

        if n >= len(default_index):

            ascending = method == "nsmallest"

            result = default_index.sort_values(ascending=ascending, kind="stable").head(

                n

            )

            result.index = original_index.take(result.index)

            return result



                                              

        dropped = default_index.dropna()

        nan_index = default_index.drop(dropped.index)



        new_dtype = dropped.dtype



                                            

        arr = dropped._values

        if needs_i8_conversion(arr.dtype):

            arr = arr.view("i8")

        elif isinstance(arr.dtype, BaseMaskedDtype):

            arr = arr._data

        else:

            arr = np.asarray(arr)

        if arr.dtype.kind == "b":

            arr = arr.view(np.uint8)



        if method == "nlargest":

            arr = -arr

            if is_integer_dtype(new_dtype):

                                                                 

                arr -= 1



            elif is_bool_dtype(new_dtype):

                                                             

                arr = 1 - (-arr)



        if self.keep == "last":

            arr = arr[::-1]



        nbase = n

        narr = len(arr)

        n = min(n, narr)



                                                                  

                                                         

                                                          

        if len(arr) > 0:

            kth_val = libalgos.kth_smallest(arr.copy(order="C"), n - 1)

        else:

            kth_val = np.nan

        (ns,) = np.nonzero(arr <= kth_val)

        inds = ns[arr[ns].argsort(kind="stable")]



        if self.keep != "all":

            inds = inds[:n]

            findex = nbase

        else:

            if len(inds) < nbase <= len(nan_index) + len(inds):

                findex = len(nan_index) + len(inds)

            else:

                findex = len(inds)



        if self.keep == "last":

                             

            inds = narr - 1 - inds



        result = concat([dropped.iloc[inds], nan_index]).iloc[:findex]

        result.index = original_index.take(result.index)

        return result





class SelectNFrame(SelectN[DataFrame]):

    



    def __init__(

        self,

        obj: DataFrame,

        n: int,

        keep: Literal["first", "last", "all"],

        columns: IndexLabel,

    ) -> None:

        super().__init__(obj, n, keep)

        if not is_list_like(columns) or isinstance(columns, tuple):

            columns = [columns]



        columns = cast(Sequence[Hashable], columns)

        columns = list(columns)

        self.columns = columns



    def compute(self, method: str) -> DataFrame:

        n = self.n

        frame = self.obj

        columns = self.columns



        for column in columns:

            dtype = frame[column].dtype

            if not self.is_valid_dtype_n_method(dtype):

                raise TypeError(

                    f"Column {column!r} has dtype {dtype}, "

                    f"cannot use method {method!r} with this dtype"

                )



        def get_indexer(current_indexer: Index, other_indexer: Index) -> Index:

            

            if method == "nsmallest":

                return current_indexer.append(other_indexer)

            else:

                return other_indexer.append(current_indexer)



                                                                             

        original_index = frame.index

        cur_frame = frame = frame.reset_index(drop=True)

        cur_n = n

        indexer: Index = default_index(0)



        for i, column in enumerate(columns):

                                                                   

                                                                 

                                          

                                                                    

                                                                  

                                                                      

                                          

            series = cur_frame[column]

            is_last_column = len(columns) - 1 == i

            values = getattr(series, method)(

                cur_n, keep=self.keep if is_last_column else "all"

            )



            if is_last_column or len(values) <= cur_n:

                indexer = get_indexer(indexer, values.index)

                break



                                                    

                                                           

                              

            border_value = values == values[values.index[-1]]



                                                      

                          

            unsafe_values = values[border_value]



                                                         

            safe_values = values[~border_value]

            indexer = get_indexer(indexer, safe_values.index)



                                                                   

                      

            cur_frame = cur_frame.loc[unsafe_values.index]

            cur_n = n - len(indexer)



        frame = frame.take(indexer)



                                    

        frame.index = original_index.take(indexer)



                                                                   

        if len(columns) == 1:

            return frame



        ascending = method == "nsmallest"



        return frame.sort_values(columns, ascending=ascending, kind="stable")

