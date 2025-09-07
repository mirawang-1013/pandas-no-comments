from __future__ import annotations



from collections import abc

from datetime import datetime

import functools

from itertools import zip_longest

import operator

from typing import (

    TYPE_CHECKING,

    Any,

    ClassVar,

    Literal,

    NoReturn,

    Self,

    cast,

    final,

    overload,

)

import warnings



import numpy as np



from pandas._config import (

    get_option,

    using_string_dtype,

)



from pandas._libs import (

    NaT,

    algos as libalgos,

    index as libindex,

    lib,

    writers,

)

from pandas._libs.internals import BlockValuesRefs

import pandas._libs.join as libjoin

from pandas._libs.lib import (

    is_datetime_array,

    no_default,

)

from pandas._libs.tslibs import (

    OutOfBoundsDatetime,

    Timestamp,

    tz_compare,

)

from pandas._typing import (

    AnyAll,

    ArrayLike,

    Axes,

    Axis,

    AxisInt,

    DropKeep,

    Dtype,

    DtypeObj,

    F,

    IgnoreRaise,

    IndexLabel,

    IndexT,

    JoinHow,

    Level,

    NaPosition,

    ReindexMethod,

    Shape,

    SliceType,

    npt,

)

from pandas.compat.numpy import function as nv

from pandas.errors import (

    DuplicateLabelError,

    InvalidIndexError,

)

from pandas.util._decorators import (

    Appender,

    cache_readonly,

    doc,

    set_module,

)

from pandas.util._exceptions import (

    find_stack_level,

    rewrite_exception,

)



from pandas.core.dtypes.astype import (

    astype_array,

    astype_is_view,

)

from pandas.core.dtypes.cast import (

    LossySetitemError,

    can_hold_element,

    common_dtype_categorical_compat,

    find_result_type,

    infer_dtype_from,

    np_can_hold_element,

)

from pandas.core.dtypes.common import (

    ensure_int64,

    ensure_object,

    ensure_platform_int,

    is_any_real_numeric_dtype,

    is_bool_dtype,

    is_ea_or_datetimelike_dtype,

    is_float,

    is_hashable,

    is_integer,

    is_iterator,

    is_list_like,

    is_numeric_dtype,

    is_object_dtype,

    is_scalar,

    is_signed_integer_dtype,

    is_string_dtype,

    needs_i8_conversion,

    pandas_dtype,

    validate_all_hashable,

)

from pandas.core.dtypes.concat import concat_compat

from pandas.core.dtypes.dtypes import (

    ArrowDtype,

    CategoricalDtype,

    DatetimeTZDtype,

    ExtensionDtype,

    IntervalDtype,

    PeriodDtype,

    SparseDtype,

)

from pandas.core.dtypes.generic import (

    ABCCategoricalIndex,

    ABCDataFrame,

    ABCDatetimeIndex,

    ABCIntervalIndex,

    ABCMultiIndex,

    ABCPeriodIndex,

    ABCRangeIndex,

    ABCSeries,

    ABCTimedeltaIndex,

)

from pandas.core.dtypes.inference import is_dict_like

from pandas.core.dtypes.missing import (

    array_equivalent,

    is_valid_na_for_dtype,

    isna,

)



from pandas.core import (

    arraylike,

    nanops,

    ops,

)

from pandas.core.accessor import Accessor

import pandas.core.algorithms as algos

from pandas.core.array_algos.putmask import (

    setitem_datetimelike_compat,

    validate_putmask,

)

from pandas.core.arrays import (

    ArrowExtensionArray,

    BaseMaskedArray,

    Categorical,

    DatetimeArray,

    ExtensionArray,

    TimedeltaArray,

)

from pandas.core.arrays.string_ import (

    StringArray,

    StringDtype,

)

from pandas.core.base import (

    IndexOpsMixin,

    PandasObject,

)

import pandas.core.common as com

from pandas.core.construction import (

    ensure_wrapped_if_datetimelike,

    extract_array,

    sanitize_array,

)

from pandas.core.indexers import (

    disallow_ndim_indexing,

    is_valid_positional_slice,

)

from pandas.core.indexes.frozen import FrozenList

from pandas.core.missing import clean_reindex_fill_method

from pandas.core.ops import get_op_result_name

from pandas.core.sorting import (

    ensure_key_mapped,

    get_group_index_sorter,

    nargsort,

)

from pandas.core.strings.accessor import StringMethods



from pandas.io.formats.printing import (

    PrettyDict,

    default_pprint,

    format_object_summary,

    pprint_thing,

)



if TYPE_CHECKING:

    from collections.abc import (

        Callable,

        Hashable,

        Iterable,

        Sequence,

    )



    from pandas import (

        CategoricalIndex,

        DataFrame,

        MultiIndex,

        Series,

    )

    from pandas.core.arrays import (

        IntervalArray,

        PeriodArray,

    )



__all__ = ["Index"]



_unsortable_types = frozenset(("mixed", "mixed-integer"))



_index_doc_kwargs: dict[str, str] = {

    "klass": "Index",

    "inplace": "",

    "target_klass": "Index",

    "raises_section": "",

    "unique": "Index",

    "duplicated": "np.ndarray",

}

_index_shared_docs: dict[str, str] = {}

str_t = str



_dtype_obj = np.dtype("object")



_masked_engines = {

    "Complex128": libindex.MaskedComplex128Engine,

    "Complex64": libindex.MaskedComplex64Engine,

    "Float64": libindex.MaskedFloat64Engine,

    "Float32": libindex.MaskedFloat32Engine,

    "UInt64": libindex.MaskedUInt64Engine,

    "UInt32": libindex.MaskedUInt32Engine,

    "UInt16": libindex.MaskedUInt16Engine,

    "UInt8": libindex.MaskedUInt8Engine,

    "Int64": libindex.MaskedInt64Engine,

    "Int32": libindex.MaskedInt32Engine,

    "Int16": libindex.MaskedInt16Engine,

    "Int8": libindex.MaskedInt8Engine,

    "boolean": libindex.MaskedBoolEngine,

    "double[pyarrow]": libindex.MaskedFloat64Engine,

    "float64[pyarrow]": libindex.MaskedFloat64Engine,

    "float32[pyarrow]": libindex.MaskedFloat32Engine,

    "float[pyarrow]": libindex.MaskedFloat32Engine,

    "uint64[pyarrow]": libindex.MaskedUInt64Engine,

    "uint32[pyarrow]": libindex.MaskedUInt32Engine,

    "uint16[pyarrow]": libindex.MaskedUInt16Engine,

    "uint8[pyarrow]": libindex.MaskedUInt8Engine,

    "int64[pyarrow]": libindex.MaskedInt64Engine,

    "int32[pyarrow]": libindex.MaskedInt32Engine,

    "int16[pyarrow]": libindex.MaskedInt16Engine,

    "int8[pyarrow]": libindex.MaskedInt8Engine,

    "bool[pyarrow]": libindex.MaskedBoolEngine,

}





def _maybe_return_indexers(meth: F) -> F:

    



    @functools.wraps(meth)

    def join(

        self,

        other: Index,

        *,

        how: JoinHow = "left",

        level=None,

        return_indexers: bool = False,

        sort: bool = False,

    ):

        join_index, lidx, ridx = meth(self, other, how=how, level=level, sort=sort)

        if not return_indexers:

            return join_index



        if lidx is not None:

            lidx = ensure_platform_int(lidx)

        if ridx is not None:

            ridx = ensure_platform_int(ridx)

        return join_index, lidx, ridx



    return cast(F, join)





def _new_Index(cls, d):

    

                                                                         

                                        

    if issubclass(cls, ABCPeriodIndex):

        from pandas.core.indexes.period import _new_PeriodIndex



        return _new_PeriodIndex(cls, **d)



    if issubclass(cls, ABCMultiIndex):

        if "labels" in d and "codes" not in d:

                                                                    

            d["codes"] = d.pop("labels")



                                                                            

                                           

        d["verify_integrity"] = False



    elif "dtype" not in d and "data" in d:

                                                          

                                       

        d["dtype"] = d["data"].dtype

    return cls.__new__(cls, **d)





@set_module("pandas")

class Index(IndexOpsMixin, PandasObject):

    



                                                                               

                                                                          

    __pandas_priority__ = 2000



                                                              

                                                                            

                                                                      

                                               



    @final

    def _left_indexer_unique(self, other: Self) -> npt.NDArray[np.intp]:

                                                                      

        sv = self._get_join_target()

        ov = other._get_join_target()

                                                          

        return libjoin.left_join_indexer_unique(sv, ov)



    @final

    def _left_indexer(

        self, other: Self

    ) -> tuple[ArrayLike, npt.NDArray[np.intp], npt.NDArray[np.intp]]:

                                                                      

        sv = self._get_join_target()

        ov = other._get_join_target()

        joined_ndarray, lidx, ridx = libjoin.left_join_indexer(sv, ov)

        joined = self._from_join_target(joined_ndarray)

        return joined, lidx, ridx



    @final

    def _inner_indexer(

        self, other: Self

    ) -> tuple[ArrayLike, npt.NDArray[np.intp], npt.NDArray[np.intp]]:

                                                                      

        sv = self._get_join_target()

        ov = other._get_join_target()

        joined_ndarray, lidx, ridx = libjoin.inner_join_indexer(sv, ov)

        joined = self._from_join_target(joined_ndarray)

        return joined, lidx, ridx



    @final

    def _outer_indexer(

        self, other: Self

    ) -> tuple[ArrayLike, npt.NDArray[np.intp], npt.NDArray[np.intp]]:

                                                                      

        sv = self._get_join_target()

        ov = other._get_join_target()

        joined_ndarray, lidx, ridx = libjoin.outer_join_indexer(sv, ov)

        joined = self._from_join_target(joined_ndarray)

        return joined, lidx, ridx



    _typ: str = "index"

    _data: ExtensionArray | np.ndarray

    _data_cls: type[ExtensionArray] | tuple[type[np.ndarray], type[ExtensionArray]] = (

        np.ndarray,

        ExtensionArray,

    )

    _id: object | None = None

    _name: Hashable = None

                                                                     

                                                                   

                       

    _no_setting_name: bool = False

    _comparables: list[str] = ["name"]

    _attributes: list[str] = ["name"]



    @cache_readonly

    def _can_hold_strings(self) -> bool:

        return not is_numeric_dtype(self.dtype)



    _engine_types: dict[np.dtype | ExtensionDtype, type[libindex.IndexEngine]] = {

        np.dtype(np.int8): libindex.Int8Engine,

        np.dtype(np.int16): libindex.Int16Engine,

        np.dtype(np.int32): libindex.Int32Engine,

        np.dtype(np.int64): libindex.Int64Engine,

        np.dtype(np.uint8): libindex.UInt8Engine,

        np.dtype(np.uint16): libindex.UInt16Engine,

        np.dtype(np.uint32): libindex.UInt32Engine,

        np.dtype(np.uint64): libindex.UInt64Engine,

        np.dtype(np.float32): libindex.Float32Engine,

        np.dtype(np.float64): libindex.Float64Engine,

        np.dtype(np.complex64): libindex.Complex64Engine,

        np.dtype(np.complex128): libindex.Complex128Engine,

    }



    @property

    def _engine_type(

        self,

    ) -> type[libindex.IndexEngine | libindex.ExtensionEngine]:

        return self._engine_types.get(self.dtype, libindex.ObjectEngine)



                                                            

                                      

    _supports_partial_string_indexing = False



    _accessors = {"str"}



    str = Accessor("str", StringMethods)



    _references = None



                                                                          

                  



    def __new__(

        cls,

        data=None,

        dtype=None,

        copy: bool = False,

        name=None,

        tupleize_cols: bool = True,

    ) -> Self:

        from pandas.core.indexes.range import RangeIndex



        name = maybe_extract_name(name, data, cls)



        if dtype is not None:

            dtype = pandas_dtype(dtype)



        data_dtype = getattr(data, "dtype", None)



        refs = None

        if not copy and isinstance(data, (ABCSeries, Index)):

            refs = data._references



               

        if isinstance(data, (range, RangeIndex)):

            result = RangeIndex(start=data, copy=copy, name=name)

            if dtype is not None:

                return result.astype(dtype, copy=False)

                                                                      

                              

            return result                              



        elif is_ea_or_datetimelike_dtype(dtype):

                                                                              

            if isinstance(data, (set, frozenset)):

                data = list(data)



        elif is_ea_or_datetimelike_dtype(data_dtype):

            pass



        elif isinstance(data, (np.ndarray, ABCMultiIndex)):

            if isinstance(data, ABCMultiIndex):

                data = data._values



            if data.dtype.kind not in "iufcbmM":

                                                               

                                                                  

                                                          

                                       

                data = com.asarray_tuplesafe(data, dtype=_dtype_obj)

        elif isinstance(data, (ABCSeries, Index)):

                                                                 

            pass

        elif is_scalar(data):

            raise cls._raise_scalar_data_error(data)

        elif hasattr(data, "__array__"):

            return cls(np.asarray(data), dtype=dtype, copy=copy, name=name)

        elif not is_list_like(data) and not isinstance(data, memoryview):

                                                                          

                                    

            raise cls._raise_scalar_data_error(data)



        else:

            if tupleize_cols:

                                                                               

                if is_iterator(data):

                    data = list(data)



                if data and all(isinstance(e, tuple) for e in data):

                                                                      

                           

                    from pandas.core.indexes.multi import MultiIndex



                                                                              

                                      

                    return MultiIndex.from_tuples(                              

                        data, names=name

                    )

                                         



            if not isinstance(data, (list, tuple)):

                                                                                  

                                    

                data = list(data)

            if len(data) == 0:

                                                            

                data = np.array(data, dtype=object)



            if len(data) and isinstance(data[0], tuple):

                                                                        

                data = com.asarray_tuplesafe(data, dtype=_dtype_obj)



        try:

            arr = sanitize_array(data, None, dtype=dtype, copy=copy)

        except ValueError as err:

            if "index must be specified when data is not list-like" in str(err):

                raise cls._raise_scalar_data_error(data) from err

            if "Data must be 1-dimensional" in str(err):

                raise ValueError("Index data must be 1-dimensional") from err

            raise

        arr = ensure_wrapped_if_datetimelike(arr)



        klass = cls._dtype_to_subclass(arr.dtype)



        arr = klass._ensure_array(arr, arr.dtype, copy=False)

        return klass._simple_new(arr, name, refs=refs)



    @classmethod

    def _ensure_array(cls, data, dtype, copy: bool):

        

        if data.ndim > 1:

                                          

            raise ValueError("Index data must be 1-dimensional")

        elif dtype == np.float16:

                                                        

            raise NotImplementedError("float16 indexes are not supported")



        if copy:

                                                                     

                                                     

            data = data.copy()

        return data



    @final

    @classmethod

    def _dtype_to_subclass(cls, dtype: DtypeObj):

                                                                                



        if isinstance(dtype, ExtensionDtype):

            return dtype.index_class



        if dtype.kind == "M":

            from pandas import DatetimeIndex



            return DatetimeIndex



        elif dtype.kind == "m":

            from pandas import TimedeltaIndex



            return TimedeltaIndex



        elif dtype.kind == "O":

                                          

            return Index



        elif issubclass(dtype.type, str) or is_numeric_dtype(dtype):

            return Index



        raise NotImplementedError(dtype)



                                  



                                                                           

                                                                                

                                                                          

                            



                                                                     

                                                                             

                                                     



                                  



    @classmethod

    def _simple_new(

        cls, values: ArrayLike, name: Hashable | None = None, refs=None

    ) -> Self:

        

        assert isinstance(values, cls._data_cls), type(values)



        result = object.__new__(cls)

        result._data = values

        result._name = name

        result._cache = {}

        result._reset_identity()

        if refs is not None:

            result._references = refs

        else:

            result._references = BlockValuesRefs()

        result._references.add_index_reference(result)



        return result



    @classmethod

    def _with_infer(cls, *args, **kwargs):

        

        result = cls(*args, **kwargs)



        if result.dtype == _dtype_obj and not result._is_multi:

                                                                                

                                                                  

                                 

            values = lib.maybe_convert_objects(result._values)                          

            if values.dtype.kind in "iufb":

                return Index(values, name=result.name)



        return result



    @cache_readonly

    def _constructor(self) -> type[Self]:

        return type(self)



    @final

    def _maybe_check_unique(self) -> None:

        

        if not self.is_unique:

            msg = """Index has duplicates."""

            duplicates = self._format_duplicate_message()

            msg += f"\n{duplicates}"



            raise DuplicateLabelError(msg)



    @final

    def _format_duplicate_message(self) -> DataFrame:

        

        from pandas import Series



        duplicates = self[self.duplicated(keep="first")].unique()

        assert len(duplicates)



        out = (

            Series(np.arange(len(self)), copy=False)

            .groupby(self, observed=False)

            .agg(list)[duplicates]

        )

        if self._is_multi:

                                                        

                                                                                 

            out.index = type(self).from_tuples(out.index)                              



        if self.nlevels == 1:

            out = out.rename_axis("label")

        return out.to_frame(name="positions")



                                                                          

                             



    def _shallow_copy(self, values, name: Hashable = no_default) -> Self:

        

        name = self._name if name is no_default else name



        return self._simple_new(values, name=name, refs=self._references)



    def _view(self) -> Self:

        

        result = self._simple_new(self._values, name=self._name, refs=self._references)



        result._cache = self._cache

        return result



    @final

    def _rename(self, name: Hashable) -> Self:

        

        result = self._view()

        result._name = name

        return result



    @final

    def is_(self, other) -> bool:

        

        if self is other:

            return True

        elif not hasattr(other, "_id"):

            return False

        elif self._id is None or other._id is None:

            return False

        else:

            return self._id is other._id



    @final

    def _reset_identity(self) -> None:

        

        self._id = object()



    @final

    def _cleanup(self) -> None:

        if "_engine" in self._cache:

            self._engine.clear_mapping()



    @cache_readonly

    def _engine(

        self,

    ) -> libindex.IndexEngine | libindex.ExtensionEngine | libindex.MaskedIndexEngine:

                                                           

        target_values = self._get_engine_target()



        if isinstance(self._values, ArrowExtensionArray) and self.dtype.kind in "Mm":

            import pyarrow as pa



            pa_type = self._values._pa_array.type

            if pa.types.is_timestamp(pa_type):

                target_values = self._values._to_datetimearray()

                return libindex.DatetimeEngine(target_values._ndarray)

            elif pa.types.is_duration(pa_type):

                target_values = self._values._to_timedeltaarray()

                return libindex.TimedeltaEngine(target_values._ndarray)



        if isinstance(target_values, ExtensionArray):

            if isinstance(target_values, (BaseMaskedArray, ArrowExtensionArray)):

                try:

                    return _masked_engines[target_values.dtype.name](target_values)

                except KeyError:

                                                    

                    pass

            elif self._engine_type is libindex.ObjectEngine:

                return libindex.ExtensionEngine(target_values)



        target_values = cast(np.ndarray, target_values)

                                                                                  

                                               

        if target_values.dtype == bool:

            return libindex.BoolEngine(target_values)

        elif target_values.dtype == np.complex64:

            return libindex.Complex64Engine(target_values)

        elif target_values.dtype == np.complex128:

            return libindex.Complex128Engine(target_values)

        elif needs_i8_conversion(self.dtype):

                                                                       

                                                                        

                        

                                                                    

                                                                           

            target_values = self._data._ndarray                            

        elif is_string_dtype(self.dtype) and not is_object_dtype(self.dtype):

            return libindex.StringObjectEngine(target_values, self.dtype.na_value)                            



                                                                      

                                                        

        return self._engine_type(target_values)                          



    @final

    @cache_readonly

    def _dir_additions_for_owner(self) -> set[str_t]:

        

        return {

            c

            for c in self.unique(level=0)[: get_option("display.max_dir_items")]

            if isinstance(c, str) and c.isidentifier()

        }



                                                                          

                        



                    

    def __len__(self) -> int:

        

        return len(self._data)



    def __array__(self, dtype=None, copy=None) -> np.ndarray:

        

        if copy is None:

                                                                   

            return np.asarray(self._data, dtype=dtype)



        return np.array(self._data, dtype=dtype, copy=copy)



    def __array_ufunc__(self, ufunc: np.ufunc, method: str_t, *inputs, **kwargs):

        if any(isinstance(other, (ABCSeries, ABCDataFrame)) for other in inputs):

            return NotImplemented



        result = arraylike.maybe_dispatch_ufunc_to_dunder_op(

            self, ufunc, method, *inputs, **kwargs

        )

        if result is not NotImplemented:

            return result



        if "out" in kwargs:

                                    

            return arraylike.dispatch_ufunc_with_out(

                self, ufunc, method, *inputs, **kwargs

            )



        if method == "reduce":

            result = arraylike.dispatch_reduction_ufunc(

                self, ufunc, method, *inputs, **kwargs

            )

            if result is not NotImplemented:

                return result



        new_inputs = [x if x is not self else x._values for x in inputs]

        result = getattr(ufunc, method)(*new_inputs, **kwargs)

        if ufunc.nout == 2:

                                               

            return tuple(self.__array_wrap__(x) for x in result)

        elif method == "reduce":

            result = lib.item_from_zerodim(result)

            return result

        elif is_scalar(result):

                         

            return result



        if result.dtype == np.float16:

            result = result.astype(np.float32)



        return self.__array_wrap__(result)



    @final

    def __array_wrap__(self, result, context=None, return_scalar=False):

        

        result = lib.item_from_zerodim(result)

        if np.ndim(result) > 1:

                                                                   

            return result



        return Index(result, name=self.name)



    @cache_readonly

    def dtype(self) -> DtypeObj:

        

        return self._data.dtype



    @final

    def ravel(self, order: str_t = "C") -> Self:

        

        return self[:]



    def view(self, cls=None):

        

                                                 

                         

        if cls is not None:

            dtype = cls

            if isinstance(cls, str):

                dtype = pandas_dtype(cls)



            if needs_i8_conversion(dtype):

                idx_cls = self._dtype_to_subclass(dtype)

                arr = self.array.view(dtype)

                if isinstance(arr, ExtensionArray):

                                                                    

                    return idx_cls._simple_new(

                        arr, name=self.name, refs=self._references

                    )

                return arr



            result = self._data.view(cls)

        else:

            result = self._view()

        if isinstance(result, Index):

            result._id = self._id

        return result



    def astype(self, dtype: Dtype, copy: bool = True):

        

        if dtype is not None:

            dtype = pandas_dtype(dtype)



        if self.dtype == dtype:

                                                         

            return self.copy() if copy else self



        values = self._data

        if isinstance(values, ExtensionArray):

            with rewrite_exception(type(values).__name__, type(self).__name__):

                new_values = values.astype(dtype, copy=copy)



        elif isinstance(dtype, ExtensionDtype):

            cls = dtype.construct_array_type()

                                                                            

                                        

            new_values = cls._from_sequence(self, dtype=dtype, copy=copy)



        else:

                                                                      

            new_values = astype_array(values, dtype=dtype, copy=copy)



                                                                              

        result = Index(new_values, name=self.name, dtype=new_values.dtype, copy=False)

        if (

            not copy

            and self._references is not None

            and astype_is_view(self.dtype, dtype)

        ):

            result._references = self._references

            result._references.add_index_reference(result)

        return result



    _index_shared_docs["take"] = """
        Return a new %(klass)s of the values selected by the indices.

        For internal compatibility with numpy arrays.

        Parameters
        ----------
        indices : array-like
            Indices to be taken.
        axis : int, optional
            The axis over which to select values, always 0.
        allow_fill : bool, default True
            How to handle negative values in `indices`.

            * False: negative values in `indices` indicate positional indices
              from the right (the default). This is similar to
              :func:`numpy.take`.

            * True: negative values in `indices` indicate
              missing values. These values are set to `fill_value`. Any other
              other negative values raise a ``ValueError``.

        fill_value : scalar, default None
            If allow_fill=True and fill_value is not None, indices specified by
            -1 are regarded as NA. If Index doesn't hold NA, raise ValueError.
        **kwargs
            Required for compatibility with numpy.

        Returns
        -------
        Index
            An index formed of elements at the given indices. Will be the same
            type as self, except for RangeIndex.

        See Also
        --------
        numpy.ndarray.take: Return an array formed from the
            elements of a at the given indices.

        Examples
        --------
        >>> idx = pd.Index(['a', 'b', 'c'])
        >>> idx.take([2, 2, 1, 2])
        Index(['c', 'c', 'b', 'c'], dtype='str')
        """



    @Appender(_index_shared_docs["take"] % _index_doc_kwargs)

    def take(

        self,

        indices,

        axis: Axis = 0,

        allow_fill: bool = True,

        fill_value=None,

        **kwargs,

    ) -> Self:

        if kwargs:

            nv.validate_take((), kwargs)

        if is_scalar(indices):

            raise TypeError("Expected indices to be array-like")

        indices = ensure_platform_int(indices)

        allow_fill = self._maybe_disallow_fill(allow_fill, fill_value, indices)



        if indices.ndim == 1 and lib.is_range_indexer(indices, len(self)):

            return self.copy()



                                                                           

                                                                          

        values = self._values

        if isinstance(values, np.ndarray):

            taken = algos.take(

                values, indices, allow_fill=allow_fill, fill_value=self._na_value

            )

        else:

                                                                       

            taken = values.take(

                indices, allow_fill=allow_fill, fill_value=self._na_value

            )

        return self._constructor._simple_new(taken, name=self.name)



    @final

    def _maybe_disallow_fill(self, allow_fill: bool, fill_value, indices) -> bool:

        

        if allow_fill and fill_value is not None:

                                                               

            if self._can_hold_na:

                if (indices < -1).any():

                    raise ValueError(

                        "When allow_fill=True and fill_value is not None, "

                        "all indices must be >= -1"

                    )

            else:

                cls_name = type(self).__name__

                raise ValueError(

                    f"Unable to fill values because {cls_name} cannot contain NA"

                )

        else:

            allow_fill = False

        return allow_fill



    _index_shared_docs["repeat"] = """
        Repeat elements of a %(klass)s.

        Returns a new %(klass)s where each element of the current %(klass)s
        is repeated consecutively a given number of times.

        Parameters
        ----------
        repeats : int or array of ints
            The number of repetitions for each element. This should be a
            non-negative integer. Repeating 0 times will return an empty
            %(klass)s.
        axis : None
            Must be ``None``. Has no effect but is accepted for compatibility
            with numpy.

        Returns
        -------
        %(klass)s
            Newly created %(klass)s with repeated elements.

        See Also
        --------
        Series.repeat : Equivalent function for Series.
        numpy.repeat : Similar method for :class:`numpy.ndarray`.

        Examples
        --------
        >>> idx = pd.Index(['a', 'b', 'c'])
        >>> idx
        Index(['a', 'b', 'c'], dtype='object')
        >>> idx.repeat(2)
        Index(['a', 'a', 'b', 'b', 'c', 'c'], dtype='object')
        >>> idx.repeat([1, 2, 3])
        Index(['a', 'b', 'b', 'c', 'c', 'c'], dtype='object')
        """



    @Appender(_index_shared_docs["repeat"] % _index_doc_kwargs)

    def repeat(self, repeats, axis: None = None) -> Self:

        repeats = ensure_platform_int(repeats)

        nv.validate_repeat((), {"axis": axis})

        res_values = self._values.repeat(repeats)



                                                                

        return self._constructor._simple_new(res_values, name=self.name)



                                                                          

                     



    def copy(

        self,

        name: Hashable | None = None,

        deep: bool = False,

    ) -> Self:

        



        name = self._validate_names(name=name, deep=deep)[0]

        if deep:

            new_data = self._data.copy()

            new_index = type(self)._simple_new(new_data, name=name)

        else:

            new_index = self._rename(name=name)

        return new_index



    @final

    def __copy__(self, **kwargs) -> Self:

        return self.copy(**kwargs)



    @final

    def __deepcopy__(self, memo=None) -> Self:

        

        return self.copy(deep=True)



                                                                          

                       



    @final

    def __repr__(self) -> str_t:

        

        klass_name = type(self).__name__

        data = self._format_data()

        attrs = self._format_attrs()

        attrs_str = [f"{k}={v}" for k, v in attrs]

        prepr = ", ".join(attrs_str)



        return f"{klass_name}({data}{prepr})"



    @property

    def _formatter_func(self):

        

        return default_pprint



    @final

    def _format_data(self, name=None) -> str_t:

        

                                                            

        is_justify = True



        if self.inferred_type == "string":

            is_justify = False

        elif isinstance(self.dtype, CategoricalDtype):

            self = cast("CategoricalIndex", self)

            if is_string_dtype(self.categories.dtype):

                is_justify = False

        elif isinstance(self, ABCRangeIndex):

                                                          

            return ""



        return format_object_summary(

            self,

            self._formatter_func,

            is_justify=is_justify,

            name=name,

            line_break_each_value=self._is_multi,

        )



    def _format_attrs(self) -> list[tuple[str_t, str_t | int | bool | None]]:

        

        attrs: list[tuple[str_t, str_t | int | bool | None]] = []



        if not self._is_multi:

            attrs.append(("dtype", f"'{self.dtype}'"))



        if self.name is not None:

            attrs.append(("name", default_pprint(self.name)))

        elif self._is_multi and any(x is not None for x in self.names):

            attrs.append(("names", default_pprint(self.names)))



        max_seq_items = get_option("display.max_seq_items") or len(self)

        if len(self) > max_seq_items:

            attrs.append(("length", len(self)))

        return attrs



    @final

    def _get_level_names(self) -> range | Sequence[Hashable]:

        

        if self._is_multi:

            return maybe_sequence_to_range(

                [

                    level if name is None else name

                    for level, name in enumerate(self.names)

                ]

            )

        else:

            return range(1) if self.name is None else [self.name]



    @final

    def _mpl_repr(self) -> np.ndarray:

                                                  

        if isinstance(self.dtype, np.dtype) and self.dtype.kind != "M":

            return cast(np.ndarray, self.values)

        return self.astype(object, copy=False)._values



    _default_na_rep = "NaN"



    @final

    def _format_flat(

        self,

        *,

        include_name: bool,

        formatter: Callable | None = None,

    ) -> list[str_t]:

        

        header = []

        if include_name:

            header.append(

                pprint_thing(self.name, escape_chars=("\t", "\r", "\n"))

                if self.name is not None

                else ""

            )



        if formatter is not None:

            return header + list(self.map(formatter))



        return self._format_with_header(header=header, na_rep=self._default_na_rep)



    def _format_with_header(self, *, header: list[str_t], na_rep: str_t) -> list[str_t]:

        from pandas.io.formats.format import format_array



        values = self._values



        if (

            is_object_dtype(values.dtype)

            or is_string_dtype(values.dtype)

            or isinstance(self.dtype, (IntervalDtype, CategoricalDtype))

        ):

                                                                     

            justify = "all"

        else:

            justify = "left"

                                                                 

                                                                      

                                 

        formatted = format_array(values, None, justify=justify)

        result = trim_front(formatted)

        return header + result



    def _get_values_for_csv(

        self,

        *,

        na_rep: str_t = "",

        decimal: str_t = ".",

        float_format=None,

        date_format=None,

        quoting=None,

    ) -> npt.NDArray[np.object_]:

        return get_values_for_csv(

            self._values,

            na_rep=na_rep,

            decimal=decimal,

            float_format=float_format,

            date_format=date_format,

            quoting=quoting,

        )



    def _summary(self, name=None) -> str_t:

        

        if len(self) > 0:

            head = self[0]

            if hasattr(head, "format") and not isinstance(head, str):

                head = head.format()

            elif needs_i8_conversion(self.dtype):

                                                               

                head = self._formatter_func(head).replace("'", "")

            tail = self[-1]

            if hasattr(tail, "format") and not isinstance(tail, str):

                tail = tail.format()

            elif needs_i8_conversion(self.dtype):

                                                               

                tail = self._formatter_func(tail).replace("'", "")



            index_summary = f", {head} to {tail}"

        else:

            index_summary = ""



        if name is None:

            name = type(self).__name__

        return f"{name}: {len(self)} entries{index_summary}"



                                                                          

                        



    def to_flat_index(self) -> Self:

        

        return self



    @final

    def to_series(self, index=None, name: Hashable | None = None) -> Series:

        

        from pandas import Series



        if index is None:

            index = self._view()

        if name is None:

            name = self.name



        return Series(self._values.copy(), index=index, name=name)



    def to_frame(

        self, index: bool = True, name: Hashable = lib.no_default

    ) -> DataFrame:

        

        from pandas import DataFrame



        if name is lib.no_default:

            result_name = self._get_level_names()

        else:

            result_name = Index([name])                            

        result = DataFrame(self, copy=False)

        result.columns = result_name



        if index:

            result.index = self

        return result



                                                                          

                          



    @property

    def name(self) -> Hashable:

        

        return self._name



    @name.setter

    def name(self, value: Hashable) -> None:

        if self._no_setting_name:

                                                                                

            raise RuntimeError(

                "Cannot set name on a level of a MultiIndex. Use "

                "'MultiIndex.set_names' instead."

            )

        maybe_extract_name(value, None, type(self))

        self._name = value



    @final

    def _validate_names(

        self, name=None, names=None, deep: bool = False

    ) -> list[Hashable]:

        

        from copy import deepcopy



        if names is not None and name is not None:

            raise TypeError("Can only provide one of `names` and `name`")

        if names is None and name is None:

            new_names = deepcopy(self.names) if deep else self.names

        elif names is not None:

            if not is_list_like(names):

                raise TypeError("Must pass list-like as `names`.")

            new_names = names

        elif not is_list_like(name):

            new_names = [name]

        else:

            new_names = name



        if len(new_names) != len(self.names):

            raise ValueError(

                f"Length of new names must be {len(self.names)}, got {len(new_names)}"

            )



                                                      

        validate_all_hashable(*new_names, error_name=f"{type(self).__name__}.name")



        return new_names



    def _get_default_index_names(

        self, names: Hashable | Sequence[Hashable] | None = None, default=None

    ) -> list[Hashable]:

        

        from pandas.core.indexes.multi import MultiIndex



        if names is not None:

            if isinstance(names, (int, str)):

                names = [names]



        if not isinstance(names, list) and names is not None:

            raise ValueError("Index names must be str or 1-dimensional list")



        if not names:

            if isinstance(self, MultiIndex):

                names = com.fill_missing_names(self.names)

            else:

                names = [default] if self.name is None else [self.name]



        return names



    def _get_names(self) -> FrozenList:

        

        return FrozenList((self.name,))



    def _set_names(self, values, *, level=None) -> None:

        

        if not is_list_like(values):

            raise ValueError("Names must be a list-like")

        if len(values) != 1:

            raise ValueError(f"Length of new names must be 1, got {len(values)}")



                  

                                                  

        validate_all_hashable(*values, error_name=f"{type(self).__name__}.name")



        self._name = values[0]



    names = property(fset=_set_names, fget=_get_names)



    @overload

    def set_names(self, names, *, level=..., inplace: Literal[False] = ...) -> Self: ...



    @overload

    def set_names(self, names, *, level=..., inplace: Literal[True]) -> None: ...



    @overload

    def set_names(self, names, *, level=..., inplace: bool = ...) -> Self | None: ...



    def set_names(self, names, *, level=None, inplace: bool = False) -> Self | None:

        

        if level is not None and not isinstance(self, ABCMultiIndex):

            raise ValueError("Level must be None for non-MultiIndex")



        if level is not None and not is_list_like(level) and is_list_like(names):

            raise TypeError("Names must be a string when a single level is provided.")



        if not is_list_like(names) and level is None and self.nlevels > 1:

            raise TypeError("Must pass list-like as `names`.")



        if is_dict_like(names) and not isinstance(self, ABCMultiIndex):

            raise TypeError("Can only pass dict-like as `names` for MultiIndex.")



        if is_dict_like(names) and level is not None:

            raise TypeError("Can not pass level for dictlike `names`.")



        if isinstance(self, ABCMultiIndex) and is_dict_like(names) and level is None:

                                                                          

            level, names_adjusted = [], []

            for i, name in enumerate(self.names):

                if name in names.keys():

                    level.append(i)

                    names_adjusted.append(names[name])

            names = names_adjusted



        if not is_list_like(names):

            names = [names]

        if level is not None and not is_list_like(level):

            level = [level]



        if inplace:

            idx = self

        else:

            idx = self._view()



        idx._set_names(names, level=level)

        if not inplace:

            return idx

        return None



    @overload

    def rename(self, name, *, inplace: Literal[False] = ...) -> Self: ...



    @overload

    def rename(self, name, *, inplace: Literal[True]) -> None: ...



    def rename(self, name, *, inplace: bool = False) -> Self | None:

        

        return self.set_names([name], inplace=inplace)



                                                                          

                           



    @property

    def nlevels(self) -> int:

        

        return 1



    def _sort_levels_monotonic(self) -> Self:

        

        return self



    @final

    def _validate_index_level(self, level) -> None:

        

        if isinstance(level, int):

            if level < 0 and level != -1:

                raise IndexError(

                    "Too many levels: Index has only 1 level, "

                    f"{level} is not a valid level number"

                )

            if level > 0:

                raise IndexError(

                    f"Too many levels: Index has only 1 level, not {level + 1}"

                )

        elif level != self.name:

            raise KeyError(

                f"Requested level ({level}) does not match index name ({self.name})"

            )



    def _get_level_number(self, level) -> int:

        self._validate_index_level(level)

        return 0



    def sortlevel(

        self,

        level=None,

        ascending: bool | list[bool] = True,

        sort_remaining=None,

        na_position: NaPosition = "first",

    ) -> tuple[Self, np.ndarray]:

        

        if not isinstance(ascending, (list, bool)):

            raise TypeError(

                "ascending must be a single bool value or"

                "a list of bool values of length 1"

            )



        if isinstance(ascending, list):

            if len(ascending) != 1:

                raise TypeError("ascending must be a list of bool values of length 1")

            ascending = ascending[0]



        if not isinstance(ascending, bool):

            raise TypeError("ascending must be a bool value")



        return self.sort_values(

            return_indexer=True, ascending=ascending, na_position=na_position

        )



    def _get_level_values(self, level) -> Index:

        

        self._validate_index_level(level)

        return self



    get_level_values = _get_level_values



    @final

    def droplevel(self, level: IndexLabel = 0):

        

        if not isinstance(level, (tuple, list)):

            level = [level]



        levnums = sorted((self._get_level_number(lev) for lev in level), reverse=True)



        return self._drop_level_numbers(levnums)



    @final

    def _drop_level_numbers(self, levnums: list[int]):

        



        if not levnums and not isinstance(self, ABCMultiIndex):

            return self

        if len(levnums) >= self.nlevels:

            raise ValueError(

                f"Cannot remove {len(levnums)} levels from an index with "

                f"{self.nlevels} levels: at least one level must be left."

            )

                                                                       

        self = cast("MultiIndex", self)



        new_levels = list(self.levels)

        new_codes = list(self.codes)

        new_names = list(self.names)



        for i in levnums:

            new_levels.pop(i)

            new_codes.pop(i)

            new_names.pop(i)



        if len(new_levels) == 1:

            lev = new_levels[0]



            if len(lev) == 0:

                                                              

                if len(new_codes[0]) == 0:

                                                       

                                                            

                    result = lev[:0]

                else:

                    res_values = algos.take(lev._values, new_codes[0], allow_fill=True)

                                                                                      

                    result = lev._constructor._simple_new(res_values, name=new_names[0])

            else:

                                   

                mask = new_codes[0] == -1

                result = new_levels[0].take(new_codes[0])

                if mask.any():

                    result = result.putmask(mask, np.nan)



                result._name = new_names[0]



            return result

        else:

            from pandas.core.indexes.multi import MultiIndex



            return MultiIndex(

                levels=new_levels,

                codes=new_codes,

                names=new_names,

                verify_integrity=False,

            )



                                                                          

                           



    @cache_readonly

    @final

    def _can_hold_na(self) -> bool:

        if isinstance(self.dtype, ExtensionDtype):

            return self.dtype._can_hold_na

        if self.dtype.kind in "iub":

            return False

        return True



    @property

    def is_monotonic_increasing(self) -> bool:

        

        return self._engine.is_monotonic_increasing



    @property

    def is_monotonic_decreasing(self) -> bool:

        

        return self._engine.is_monotonic_decreasing



    @final

    @property

    def _is_strictly_monotonic_increasing(self) -> bool:

        

        return self.is_unique and self.is_monotonic_increasing



    @final

    @property

    def _is_strictly_monotonic_decreasing(self) -> bool:

        

        return self.is_unique and self.is_monotonic_decreasing



    @cache_readonly

    def is_unique(self) -> bool:

        

        return self._engine.is_unique



    @final

    @property

    def has_duplicates(self) -> bool:

        

        return not self.is_unique



    @cache_readonly

    def inferred_type(self) -> str_t:

        

        return lib.infer_dtype(self._values, skipna=False)



    @cache_readonly

    @final

    def _is_all_dates(self) -> bool:

        

        if needs_i8_conversion(self.dtype):

            return True

        elif self.dtype != _dtype_obj:

                                                                

                                                                         

                                             

            return False

        elif self._is_multi:

            return False

        return is_datetime_array(ensure_object(self._values))



    @final

    @cache_readonly

    def _is_multi(self) -> bool:

        

        return isinstance(self, ABCMultiIndex)



                                                                          

                    



    def __reduce__(self):

        d = {"data": self._data, "name": self.name}

        return _new_Index, (type(self), d), None



                                                                          

                           



    @cache_readonly

    def _na_value(self):

        

        dtype = self.dtype

        if isinstance(dtype, np.dtype):

            if dtype.kind in "mM":

                return NaT

            return np.nan

        return dtype.na_value



    @cache_readonly

    def _isnan(self) -> npt.NDArray[np.bool_]:

        

        if self._can_hold_na:

            return isna(self)

        else:

                                                                              

            values = np.empty(len(self), dtype=np.bool_)

            values.fill(False)

            return values



    @cache_readonly

    def hasnans(self) -> bool:

        

        if self._can_hold_na:

            return bool(self._isnan.any())

        else:

            return False



    @final

    def isna(self) -> npt.NDArray[np.bool_]:

        

        return self._isnan



    isnull = isna



    @final

    def notna(self) -> npt.NDArray[np.bool_]:

        

        return ~self.isna()



    notnull = notna



    def fillna(self, value):

        

        if not is_scalar(value):

            raise TypeError(f"'value' must be a scalar, passed: {type(value).__name__}")



        if self.hasnans:

            result = self.putmask(self._isnan, value)

                                                      

                                                       

                                                            

            return Index._with_infer(result, name=self.name)

        return self._view()



    def dropna(self, how: AnyAll = "any") -> Self:

        

        if how not in ("any", "all"):

            raise ValueError(f"invalid how option: {how}")



        if self.hasnans:

            res_values = self._values[~self._isnan]

            return type(self)._simple_new(res_values, name=self.name)

        return self._view()



                                                                          

                        



    def unique(self, level: Hashable | None = None) -> Self:

        

        if level is not None:

            self._validate_index_level(level)



        if self.is_unique:

            return self._view()



        result = super().unique()

        return self._shallow_copy(result)



    def drop_duplicates(self, *, keep: DropKeep = "first") -> Self:

        

        if self.is_unique:

            return self._view()



        return super().drop_duplicates(keep=keep)



    def duplicated(self, keep: DropKeep = "first") -> npt.NDArray[np.bool_]:

        

        if self.is_unique:

                                                    

            return np.zeros(len(self), dtype=bool)

        return self._duplicated(keep=keep)



                                                                          

                                  



    def __iadd__(self, other):

                           

        return self + other



    @final

    def __bool__(self) -> NoReturn:

        raise ValueError(

            f"The truth value of a {type(self).__name__} is ambiguous. "

            "Use a.empty, a.bool(), a.item(), a.any() or a.all()."

        )



                                                                          

                           



    def _get_reconciled_name_object(self, other):

        

        name = get_op_result_name(self, other)

        if self.name is not name:

            return self.rename(name)

        return self



    @final

    def _validate_sort_keyword(self, sort) -> None:

        if sort not in [None, False, True]:

            raise ValueError(

                "The 'sort' keyword only takes the values of "

                f"None, True, or False; {sort} was passed."

            )



    @final

    def _dti_setop_align_tzs(self, other: Index, setop: str_t) -> tuple[Index, Index]:

        

                                            

                                      

        if (

            isinstance(self, ABCDatetimeIndex)

            and isinstance(other, ABCDatetimeIndex)

            and self.tz is not None

            and other.tz is not None

        ):

                                          

                                                                       

            if self.tz == other.tz:

                return self, other

            else:

                left = self.tz_convert("UTC")

                right = other.tz_convert("UTC")

                return left, right

        return self, other



    @final

    def union(self, other, sort: bool | None = None):

        

        self._validate_sort_keyword(sort)

        self._assert_can_do_setop(other)

        other, result_name = self._convert_can_do_setop(other)



        if self.dtype != other.dtype:

            if (

                isinstance(self, ABCMultiIndex)

                and not is_object_dtype(_unpack_nested_dtype(other))

                and len(other) > 0

            ):

                raise NotImplementedError(

                    "Can only union MultiIndex with MultiIndex or Index of tuples, "

                    "try mi.to_flat_index().union(other) instead."

                )

            self, other = self._dti_setop_align_tzs(other, "union")



            dtype = self._find_common_type_compat(other)

            left = self.astype(dtype, copy=False)

            right = other.astype(dtype, copy=False)

            return left.union(right, sort=sort)



        elif not len(other) or self.equals(other):

                                                                                   

                                                                                 

            result = self._get_reconciled_name_object(other)

            if sort is True:

                return result.sort_values()

            return result



        elif not len(self):

            result = other._get_reconciled_name_object(self)

            if sort is True:

                return result.sort_values()

            return result



        result = self._union(other, sort=sort)



        return self._wrap_setop_result(other, result)



    def _union(self, other: Index, sort: bool | None):

        

        lvals = self._values

        rvals = other._values



        if (

            sort in (None, True)

            and (self.is_unique or other.is_unique)

            and self._can_use_libjoin

            and other._can_use_libjoin

        ):

                                                                                  

                                                                               

                                                              

            try:

                return self._outer_indexer(other)[0]

            except TypeError:

                                                                       

                value_list = list(lvals)



                                                               

                value_set = set(lvals)

                value_list.extend(x for x in rvals if x not in value_set)

                                                                        

                return np.array(value_list, dtype=object)



        elif not other.is_unique:

                                  

            result_dups = algos.union_with_duplicates(self, other)

            return _maybe_try_sort(result_dups, sort)



                                                                                     



                                                                   

                                                                  

        if self._index_as_unique:

            indexer = self.get_indexer(other)

            missing = (indexer == -1).nonzero()[0]

        else:

            missing = algos.unique1d(self.get_indexer_non_unique(other)[1])



        result: Index | MultiIndex | ArrayLike

        if self._is_multi:

                                                        

            result = self.append(other.take(missing))



        else:

            if len(missing) > 0:

                other_diff = rvals.take(missing)

                result = concat_compat((lvals, other_diff))

            else:

                result = lvals



        if not self.is_monotonic_increasing or not other.is_monotonic_increasing:

                                                                        

            result = _maybe_try_sort(result, sort)



        return result



    @final

    def _wrap_setop_result(self, other: Index, result) -> Index:

        name = get_op_result_name(self, other)

        if isinstance(result, Index):

            if result.name != name:

                result = result.rename(name)

        else:

            result = self._shallow_copy(result, name=name)

        return result



    @final

    def intersection(self, other, sort: bool = False):

                                                                                

                           

        

        self._validate_sort_keyword(sort)

        self._assert_can_do_setop(other)

        other, result_name = self._convert_can_do_setop(other)



        if self.dtype != other.dtype:

            self, other = self._dti_setop_align_tzs(other, "intersection")



        if self.equals(other):

            if not self.is_unique:

                result = self.unique()._get_reconciled_name_object(other)

            else:

                result = self._get_reconciled_name_object(other)

            if sort is True:

                result = result.sort_values()

            return result



        if len(self) == 0 or len(other) == 0:

                                                                        



            if self._is_multi or other._is_multi:

                                                                            

                                       

                return self[:0].rename(result_name)



            dtype = self._find_common_type_compat(other)

            if self.dtype == dtype:

                                                                      



                                                     

                                                                  

                                                                           

                                             

                                                           

                if len(self) == 0:

                    return self[:0].rename(result_name)

                else:

                    return other[:0].rename(result_name)



            return Index([], dtype=dtype, name=result_name)



        elif not self._should_compare(other):

                                                          

            if isinstance(self, ABCMultiIndex):

                return self[:0].rename(result_name)

            return Index([], name=result_name)



        elif self.dtype != other.dtype:

            dtype = self._find_common_type_compat(other)

            this = self.astype(dtype, copy=False)

            other = other.astype(dtype, copy=False)

            return this.intersection(other, sort=sort)



        result = self._intersection(other, sort=sort)

        return self._wrap_intersection_result(other, result)



    def _intersection(self, other: Index, sort: bool = False):

        

        if self._can_use_libjoin and other._can_use_libjoin:

            try:

                res_indexer, indexer, _ = self._inner_indexer(other)

            except TypeError:

                                                                 

                pass

            else:

                                                              

                if is_numeric_dtype(self.dtype):

                                                                                  

                                                           

                    res = algos.unique1d(res_indexer)

                else:

                    result = self.take(indexer)

                    res = result.drop_duplicates()

                return ensure_wrapped_if_datetimelike(res)



        res_values = self._intersection_via_get_indexer(other, sort=sort)

        res_values = _maybe_try_sort(res_values, sort)

        return res_values



    def _wrap_intersection_result(self, other, result):

                                                                 

        return self._wrap_setop_result(other, result)



    @final

    def _intersection_via_get_indexer(

        self, other: Index | MultiIndex, sort

    ) -> ArrayLike | MultiIndex:

        

        left_unique = self.unique()

        right_unique = other.unique()



                                                                              

        indexer = left_unique.get_indexer_for(right_unique)



        mask = indexer != -1



        taker = indexer.take(mask.nonzero()[0])

        if sort is False:

                                                                             

                                                                          

            taker = np.sort(taker)



        result: MultiIndex | ExtensionArray | np.ndarray

        if isinstance(left_unique, ABCMultiIndex):

            result = left_unique.take(taker)

        else:

            result = left_unique.take(taker)._values

        return result



    @final

    def difference(self, other, sort: bool | None = None):

        

        self._validate_sort_keyword(sort)

        self._assert_can_do_setop(other)

        other, result_name = self._convert_can_do_setop(other)



                                                                  

                                                                        

                              



        if self.equals(other):

                                                                   

            return self[:0].rename(result_name)



        if len(other) == 0:

                                                                   

            result = self.unique().rename(result_name)

            if sort is True:

                return result.sort_values()

            return result



        if not self._should_compare(other):

                                                         

            result = self.unique().rename(result_name)

            if sort is True:

                return result.sort_values()

            return result



        result = self._difference(other, sort=sort)

        return self._wrap_difference_result(other, result)



    def _difference(self, other, sort):

                                  

        this = self

        if isinstance(self, ABCCategoricalIndex) and self.hasnans and other.hasnans:

            this = this.dropna()

        other = other.unique()

        the_diff = this[other.get_indexer_for(this) == -1]

        the_diff = the_diff if this.is_unique else the_diff.unique()

        the_diff = _maybe_try_sort(the_diff, sort)

        return the_diff



    def _wrap_difference_result(self, other, result):

                                                                 

        return self._wrap_setop_result(other, result)



    def symmetric_difference(

        self,

        other,

        result_name: abc.Hashable | None = None,

        sort: bool | None = None,

    ):

        

        self._validate_sort_keyword(sort)

        self._assert_can_do_setop(other)

        other, result_name_update = self._convert_can_do_setop(other)

        if result_name is None:

            result_name = result_name_update



        if self.dtype != other.dtype:

            self, other = self._dti_setop_align_tzs(other, "symmetric_difference")



        if not self._should_compare(other):

            return self.union(other, sort=sort).rename(result_name)



        elif self.dtype != other.dtype:

            dtype = self._find_common_type_compat(other)

            this = self.astype(dtype, copy=False)

            that = other.astype(dtype, copy=False)

            return this.symmetric_difference(that, sort=sort).rename(result_name)



        this = self.unique()

        other = other.unique()

        indexer = this.get_indexer_for(other)



                              

        common_indexer = indexer.take((indexer != -1).nonzero()[0])

        left_indexer = np.setdiff1d(

            np.arange(this.size), common_indexer, assume_unique=True

        )

        left_diff = this.take(left_indexer)



                              

        right_indexer = (indexer == -1).nonzero()[0]

        right_diff = other.take(right_indexer)



        res_values = left_diff.append(right_diff)

        result = _maybe_try_sort(res_values, sort)



        if not self._is_multi:

            return Index(result, name=result_name, dtype=res_values.dtype)

        else:

            left_diff = cast("MultiIndex", left_diff)

            if len(result) == 0:

                                                                 

                return left_diff.remove_unused_levels().set_names(result_name)

            return result.set_names(result_name)



    @final

    def _assert_can_do_setop(self, other) -> bool:

        if not is_list_like(other):

            raise TypeError("Input must be Index or array-like")

        return True



    def _convert_can_do_setop(self, other) -> tuple[Index, Hashable]:

        if not isinstance(other, Index):

            other = Index(other, name=self.name)

            result_name = self.name

        else:

            result_name = get_op_result_name(self, other)

        return other, result_name



                                                                          

                      



    def get_loc(self, key):

        

        casted_key = self._maybe_cast_indexer(key)

        try:

            return self._engine.get_loc(casted_key)

        except KeyError as err:

            if isinstance(casted_key, slice) or (

                isinstance(casted_key, abc.Iterable)

                and any(isinstance(x, slice) for x in casted_key)

            ):

                raise InvalidIndexError(key) from err

            raise KeyError(key) from err

        except TypeError:

                                                                         

                                                                        

                             

            self._check_indexing_error(key)

            raise



    @final

    def get_indexer(

        self,

        target,

        method: ReindexMethod | None = None,

        limit: int | None = None,

        tolerance=None,

    ) -> npt.NDArray[np.intp]:

        

        method = clean_reindex_fill_method(method)

        orig_target = target

        target = self._maybe_cast_listlike_indexer(target)



        self._check_indexing_method(method, limit, tolerance)



        if not self._index_as_unique:

            raise InvalidIndexError(self._requires_unique_msg)



        if len(target) == 0:

            return np.array([], dtype=np.intp)



        if not self._should_compare(target) and not self._should_partial_index(target):

                                                                           

                                          

            return self._get_indexer_non_comparable(target, method=method, unique=True)



        if isinstance(self.dtype, CategoricalDtype):

                                                                       

                                                                           

            assert self.dtype == target.dtype



            indexer = self._engine.get_indexer(target.codes)

            if self.hasnans and target.hasnans:

                                                                                  

                                                             

                                                                                 

                          

                target_nans = isna(orig_target)

                loc = self.get_loc(np.nan)

                mask = target.isna()

                indexer[target_nans] = loc

                indexer[mask & ~target_nans] = -1

            return indexer



        if isinstance(target.dtype, CategoricalDtype):

                                

                                                                                      

                                                                             

                                                       

            categories_indexer = self.get_indexer(target.categories)



            indexer = algos.take_nd(categories_indexer, target.codes, fill_value=-1)



            if (not self._is_multi and self.hasnans) and target.hasnans:

                                                                               

                                                                                

                          

                loc = self.get_loc(np.nan)

                mask = target.isna()

                indexer[mask] = loc



            return ensure_platform_int(indexer)



        pself, ptarget = self._maybe_downcast_for_indexing(target)

        if pself is not self or ptarget is not target:

            return pself.get_indexer(

                ptarget, method=method, limit=limit, tolerance=tolerance

            )



        if self.dtype == target.dtype and self.equals(target):

                                                                               

            return np.arange(len(target), dtype=np.intp)



        if self.dtype != target.dtype and not self._should_partial_index(target):

                                                                           

                                                       

            dtype = self._find_common_type_compat(target)



            this = self.astype(dtype, copy=False)

            target = target.astype(dtype, copy=False)

            return this._get_indexer(

                target, method=method, limit=limit, tolerance=tolerance

            )



        return self._get_indexer(target, method, limit, tolerance)



    def _get_indexer(

        self,

        target: Index,

        method: str_t | None = None,

        limit: int | None = None,

        tolerance=None,

    ) -> npt.NDArray[np.intp]:

        if tolerance is not None:

            tolerance = self._convert_tolerance(tolerance, target)



        if method in ["pad", "backfill"]:

            indexer = self._get_fill_indexer(target, method, limit, tolerance)

        elif method == "nearest":

            indexer = self._get_nearest_indexer(target, limit, tolerance)

        else:

            if target._is_multi and self._is_multi:

                engine = self._engine

                                                                                    

                                                         

                tgt_values = engine._extract_level_codes(                            

                    target

                )

            else:

                tgt_values = target._get_engine_target()



            indexer = self._engine.get_indexer(tgt_values)



        return ensure_platform_int(indexer)



    @final

    def _should_partial_index(self, target: Index) -> bool:

        

        if isinstance(self.dtype, IntervalDtype):

            if isinstance(target.dtype, IntervalDtype):

                return False

                                             

            return self.left._should_compare(target)                              

        return False



    @final

    def _check_indexing_method(

        self,

        method: str_t | None,

        limit: int | None = None,

        tolerance=None,

    ) -> None:

        

        if method not in [None, "bfill", "backfill", "pad", "ffill", "nearest"]:

                                                                        

                                 

            raise ValueError("Invalid fill method")                    



        if self._is_multi:

            if method == "nearest":

                raise NotImplementedError(

                    "method='nearest' not implemented yet "

                    "for MultiIndex; see GitHub issue 9365"

                )

            if method in ("pad", "backfill"):

                if tolerance is not None:

                    raise NotImplementedError(

                        "tolerance not implemented yet for MultiIndex"

                    )



        if isinstance(self.dtype, (IntervalDtype, CategoricalDtype)):

                                                                                  

            if method is not None:

                raise NotImplementedError(

                    f"method {method} not yet implemented for {type(self).__name__}"

                )



        if method is None:

            if tolerance is not None:

                raise ValueError(

                    "tolerance argument only valid if doing pad, "

                    "backfill or nearest reindexing"

                )

            if limit is not None:

                raise ValueError(

                    "limit argument only valid if doing pad, "

                    "backfill or nearest reindexing"

                )



    def _convert_tolerance(self, tolerance, target: np.ndarray | Index) -> np.ndarray:

                                            

        tolerance = np.asarray(tolerance)

        if target.size != tolerance.size and tolerance.size > 1:

            raise ValueError("list-like tolerance size must match target index size")

        elif is_numeric_dtype(self) and not np.issubdtype(tolerance.dtype, np.number):

            if tolerance.ndim > 0:

                raise ValueError(

                    f"tolerance argument for {type(self).__name__} with dtype "

                    f"{self.dtype} must contain numeric elements if it is list type"

                )



            raise ValueError(

                f"tolerance argument for {type(self).__name__} with dtype {self.dtype} "

                f"must be numeric if it is a scalar: {tolerance!r}"

            )

        return tolerance



    @final

    def _get_fill_indexer(

        self, target: Index, method: str_t, limit: int | None = None, tolerance=None

    ) -> npt.NDArray[np.intp]:

        if self._is_multi:

            if not (self.is_monotonic_increasing or self.is_monotonic_decreasing):

                raise ValueError("index must be monotonic increasing or decreasing")

            encoded = self.append(target)._engine.values                            

            self_encoded = Index(encoded[: len(self)])

            target_encoded = Index(encoded[len(self) :])

            return self_encoded._get_fill_indexer(

                target_encoded, method, limit, tolerance

            )



        if self.is_monotonic_increasing and target.is_monotonic_increasing:

            target_values = target._get_engine_target()

            own_values = self._get_engine_target()

            if not isinstance(target_values, np.ndarray) or not isinstance(

                own_values, np.ndarray

            ):

                raise NotImplementedError



            if method == "pad":

                indexer = libalgos.pad(own_values, target_values, limit=limit)

            else:

                                 

                indexer = libalgos.backfill(own_values, target_values, limit=limit)

        else:

            indexer = self._get_fill_indexer_searchsorted(target, method, limit)

        if tolerance is not None and len(self):

            indexer = self._filter_indexer_tolerance(target, indexer, tolerance)

        return indexer



    @final

    def _get_fill_indexer_searchsorted(

        self, target: Index, method: str_t, limit: int | None = None

    ) -> npt.NDArray[np.intp]:

        

        if limit is not None:

            raise ValueError(

                f"limit argument for {method!r} method only well-defined "

                "if index and target are monotonic"

            )



        side: Literal["left", "right"] = "left" if method == "pad" else "right"



                                                                  

        indexer = self.get_indexer(target)

        nonexact = indexer == -1

        indexer[nonexact] = self._searchsorted_monotonic(target[nonexact], side)

        if side == "left":

                                                                          

                                                                         

                                                          

                                                                     

            indexer[nonexact] -= 1

                                                                 

                                                                    

                                         

        else:

                                                                         

            indexer[indexer == len(self)] = -1

        return indexer



    @final

    def _get_nearest_indexer(

        self, target: Index, limit: int | None, tolerance

    ) -> npt.NDArray[np.intp]:

        

        if not len(self):

            return self._get_fill_indexer(target, "pad")



        left_indexer = self.get_indexer(target, "pad", limit=limit)

        right_indexer = self.get_indexer(target, "backfill", limit=limit)



        left_distances = self._difference_compat(target, left_indexer)

        right_distances = self._difference_compat(target, right_indexer)



        op = operator.lt if self.is_monotonic_increasing else operator.le

        indexer = np.where(

                                                                              

                                                                    

                                                                    

            op(left_distances, right_distances)                          

            | (right_indexer == -1),

            left_indexer,

            right_indexer,

        )

        if tolerance is not None:

            indexer = self._filter_indexer_tolerance(target, indexer, tolerance)

        return indexer



    @final

    def _filter_indexer_tolerance(

        self,

        target: Index,

        indexer: npt.NDArray[np.intp],

        tolerance,

    ) -> npt.NDArray[np.intp]:

        distance = self._difference_compat(target, indexer)



        return np.where(distance <= tolerance, indexer, -1)



    @final

    def _difference_compat(

        self, target: Index, indexer: npt.NDArray[np.intp]

    ) -> ArrayLike:

                                                                                     

                                                                                 

                       



        if isinstance(self.dtype, PeriodDtype):

                                                         

            own_values = cast("PeriodArray", self._data)._ndarray

            target_values = cast("PeriodArray", target._data)._ndarray

            diff = own_values[indexer] - target_values

        else:

                                                                           

            diff = self._values[indexer] - target._values                          

        return abs(diff)



                                                                          

                                



    @final

    def _validate_positional_slice(self, key: slice) -> None:

        

        self._validate_indexer("positional", key.start, "iloc")

        self._validate_indexer("positional", key.stop, "iloc")

        self._validate_indexer("positional", key.step, "iloc")



    def _convert_slice_indexer(self, key: slice, kind: Literal["loc", "getitem"]):

        



                                                 

        start, stop, step = key.start, key.stop, key.step



                                                    

        is_index_slice = is_valid_positional_slice(key)



                                                                                 

                            

        if kind == "getitem":

                                                                                    

            if is_index_slice:

                                                                               

                return key

            elif self.dtype.kind in "iu":

                                                                            

                self._validate_indexer("slice", key.start, "getitem")

                self._validate_indexer("slice", key.stop, "getitem")

                self._validate_indexer("slice", key.step, "getitem")

                return key



                                                                             

                                         

        is_positional = is_index_slice and self._should_fallback_to_positional



                                           

        if is_positional:

            try:

                                       

                if start is not None:

                    self.get_loc(start)

                if stop is not None:

                    self.get_loc(stop)

                is_positional = False

            except KeyError:

                pass



        if com.is_null_slice(key):

                                                                   

            indexer = key

        elif is_positional:

            if kind == "loc":

                                              

                raise TypeError(

                    "Slicing a positional slice with .loc is not allowed, "

                    "Use .loc with labels or .iloc with positions instead.",

                )

            indexer = key

        else:

            indexer = self.slice_indexer(start, stop, step)



        return indexer



    @final

    def _raise_invalid_indexer(

        self,

        form: Literal["slice", "positional"],

        key,

        reraise: lib.NoDefault | None | Exception = lib.no_default,

    ) -> None:

        

        msg = (

            f"cannot do {form} indexing on {type(self).__name__} with these "

            f"indexers [{key}] of type {type(key).__name__}"

        )

        if reraise is not lib.no_default:

            raise TypeError(msg) from reraise

        raise TypeError(msg)



                                                                          

                     



    @final

    def _validate_can_reindex(self, indexer: np.ndarray) -> None:

        

                                                      

        if not self._index_as_unique and len(indexer):

            raise ValueError("cannot reindex on an axis with duplicate labels")



    def reindex(

        self,

        target,

        method: ReindexMethod | None = None,

        level=None,

        limit: int | None = None,

        tolerance: float | None = None,

    ) -> tuple[Index, npt.NDArray[np.intp] | None]:

        

                                                                    

                                          

        preserve_names = not hasattr(target, "name")



                                                                        

        if is_iterator(target):

            target = list(target)



        if not isinstance(target, Index) and len(target) == 0:

            if level is not None and self._is_multi:

                                                                     

                idx = self.levels[level]                              

            else:

                idx = self

            target = idx[:0]

        else:

            target = ensure_index(target)



        if level is not None and (

            isinstance(self, ABCMultiIndex) or isinstance(target, ABCMultiIndex)

        ):

            if method is not None:

                raise TypeError("Fill method not supported if level passed")



                                                                       

                                                         

            target, indexer, _ = self._join_level(

                target, level, how="right", keep_order=not self._is_multi

            )



        else:

            if self.equals(target):

                indexer = None

            else:

                if self._index_as_unique:

                    indexer = self.get_indexer(

                        target, method=method, limit=limit, tolerance=tolerance

                    )

                elif self._is_multi:

                    raise ValueError("cannot handle a non-unique multi-index!")

                elif not self.is_unique:

                              

                    raise ValueError("cannot reindex on an axis with duplicate labels")

                else:

                    indexer, _ = self.get_indexer_non_unique(target)



        target = self._wrap_reindex_result(target, indexer, preserve_names)

        return target, indexer



    def _wrap_reindex_result(self, target, indexer, preserve_names: bool):

        target = self._maybe_preserve_names(target, preserve_names)

        return target



    def _maybe_preserve_names(self, target: IndexT, preserve_names: bool) -> IndexT:

        if preserve_names and target.nlevels == 1 and target.name != self.name:

            target = target.copy(deep=False)

            target.name = self.name

        return target



    @final

    def _reindex_non_unique(

        self, target: Index

    ) -> tuple[Index, npt.NDArray[np.intp], npt.NDArray[np.intp] | None]:

        

        target = ensure_index(target)

        if len(target) == 0:

                      

            return self[:0], np.array([], dtype=np.intp), None



        indexer, missing = self.get_indexer_non_unique(target)

        check = indexer != -1

        new_labels: Index | np.ndarray = self.take(indexer[check])

        new_indexer = None



        if len(missing):

            length = np.arange(len(indexer), dtype=np.intp)



            missing = ensure_platform_int(missing)

            missing_labels = target.take(missing)

            missing_indexer = length[~check]

            cur_labels = self.take(indexer[check]).values

            cur_indexer = length[check]



                                                       

            new_labels = np.empty((len(indexer),), dtype=object)

            new_labels[cur_indexer] = cur_labels

            new_labels[missing_indexer] = missing_labels



                      

            if not len(self):

                new_indexer = np.arange(0, dtype=np.intp)



                              

            elif target.is_unique:

                                                                

                new_indexer = np.arange(len(indexer), dtype=np.intp)

                new_indexer[cur_indexer] = np.arange(len(cur_labels))

                new_indexer[missing_indexer] = -1



                                                                     

                          

            else:

                                                                     

                indexer[~check] = -1



                                                                   

                new_indexer = np.arange(len(self.take(indexer)), dtype=np.intp)

                new_indexer[~check] = -1



        if not isinstance(self, ABCMultiIndex):

            new_index = Index(new_labels, name=self.name)

        else:

            new_index = type(self).from_tuples(new_labels, names=self.names)

        return new_index, indexer, new_indexer



                                                                          

                  



    @overload

    def join(

        self,

        other: Index,

        *,

        how: JoinHow = ...,

        level: Level = ...,

        return_indexers: Literal[True],

        sort: bool = ...,

    ) -> tuple[Index, npt.NDArray[np.intp] | None, npt.NDArray[np.intp] | None]: ...



    @overload

    def join(

        self,

        other: Index,

        *,

        how: JoinHow = ...,

        level: Level = ...,

        return_indexers: Literal[False] = ...,

        sort: bool = ...,

    ) -> Index: ...



    @overload

    def join(

        self,

        other: Index,

        *,

        how: JoinHow = ...,

        level: Level = ...,

        return_indexers: bool = ...,

        sort: bool = ...,

    ) -> (

        Index | tuple[Index, npt.NDArray[np.intp] | None, npt.NDArray[np.intp] | None]

    ): ...



    @final

    @_maybe_return_indexers

    def join(

        self,

        other: Index,

        *,

        how: JoinHow = "left",

        level: Level | None = None,

        return_indexers: bool = False,

        sort: bool = False,

    ) -> Index | tuple[Index, npt.NDArray[np.intp] | None, npt.NDArray[np.intp] | None]:

        

        other = ensure_index(other)

        sort = sort or how == "outer"



        if isinstance(self, ABCDatetimeIndex) and isinstance(other, ABCDatetimeIndex):

            if (self.tz is None) ^ (other.tz is None):

                                                           

                raise TypeError("Cannot join tz-naive with tz-aware DatetimeIndex")



        if not self._is_multi and not other._is_multi:

                                                            

            pself, pother = self._maybe_downcast_for_indexing(other)

            if pself is not self or pother is not other:

                return pself.join(

                    pother, how=how, level=level, return_indexers=True, sort=sort

                )



                                          

                

        if level is None and (self._is_multi or other._is_multi):

                                                         

            if self.names == other.names:

                pass

            else:

                return self._join_multi(other, how=how)



                           

        if level is not None and (self._is_multi or other._is_multi):

            return self._join_level(other, level, how=how)



        if len(self) == 0 or len(other) == 0:

            try:

                return self._join_empty(other, how, sort)

            except TypeError:

                                                      

                pass



        if self.dtype != other.dtype:

            dtype = self._find_common_type_compat(other)

            this = self.astype(dtype, copy=False)

            other = other.astype(dtype, copy=False)

            return this.join(other, how=how, return_indexers=True)

        elif (

            isinstance(self, ABCCategoricalIndex)

            and isinstance(other, ABCCategoricalIndex)

            and not self.ordered

            and not self.categories.equals(other.categories)

        ):

                                                                      

            other = Index(other._values.reorder_categories(self.categories))



        _validate_join_method(how)



        if (

            self.is_monotonic_increasing

            and other.is_monotonic_increasing

            and self._can_use_libjoin

            and other._can_use_libjoin

            and (self.is_unique or other.is_unique)

        ):

            try:

                return self._join_monotonic(other, how=how)

            except TypeError:

                                                      

                pass

        elif not self.is_unique or not other.is_unique:

            return self._join_non_unique(other, how=how, sort=sort)



        return self._join_via_get_indexer(other, how, sort)



    def _join_empty(

        self, other: Index, how: JoinHow, sort: bool

    ) -> tuple[Index, npt.NDArray[np.intp] | None, npt.NDArray[np.intp] | None]:

        assert len(self) == 0 or len(other) == 0

        _validate_join_method(how)



        lidx: np.ndarray | None

        ridx: np.ndarray | None



        if len(other):

            how = cast(JoinHow, {"left": "right", "right": "left"}.get(how, how))

            join_index, ridx, lidx = other._join_empty(self, how, sort)

        elif how in ["left", "outer"]:

            if sort and not self.is_monotonic_increasing:

                lidx = self.argsort()

                join_index = self.take(lidx)

            else:

                lidx = None

                join_index = self._view()

            ridx = np.broadcast_to(np.intp(-1), len(join_index))

        else:

            join_index = other._view()

            lidx = np.array([], dtype=np.intp)

            ridx = None

        return join_index, lidx, ridx



    @final

    def _join_via_get_indexer(

        self, other: Index, how: JoinHow, sort: bool

    ) -> tuple[Index, npt.NDArray[np.intp] | None, npt.NDArray[np.intp] | None]:

                                                                     

                                  



                                                             

        lindexer: npt.NDArray[np.intp] | None

        rindexer: npt.NDArray[np.intp] | None



        if how == "left":

            if sort:

                join_index, lindexer = self.sort_values(return_indexer=True)

                rindexer = other.get_indexer_for(join_index)

                return join_index, lindexer, rindexer

            else:

                join_index = self

        elif how == "right":

            if sort:

                join_index, rindexer = other.sort_values(return_indexer=True)

                lindexer = self.get_indexer_for(join_index)

                return join_index, lindexer, rindexer

            else:

                join_index = other

        elif how == "inner":

            join_index = self.intersection(other, sort=sort)

        elif how == "outer":

            try:

                join_index = self.union(other, sort=sort)

            except TypeError:

                join_index = self.union(other)

                try:

                    join_index = _maybe_try_sort(join_index, sort)

                except TypeError:

                    pass



        names = other.names if how == "right" else self.names

        if join_index.names != names:

            join_index = join_index.set_names(names)



        if join_index is self:

            lindexer = None

        else:

            lindexer = self.get_indexer_for(join_index)

        if join_index is other:

            rindexer = None

        else:

            rindexer = other.get_indexer_for(join_index)

        return join_index, lindexer, rindexer



    @final

    def _join_multi(self, other: Index, how: JoinHow):

        from pandas.core.indexes.multi import MultiIndex

        from pandas.core.reshape.merge import restore_dropped_levels_multijoin



                               

        self_names_list = list(self.names)

        other_names_list = list(other.names)

        self_names_order = self_names_list.index

        other_names_order = other_names_list.index

        self_names = set(self_names_list)

        other_names = set(other_names_list)

        overlap = self_names & other_names



                                   

        if not overlap:

            raise ValueError("cannot join with no overlapping index names")



        if isinstance(self, MultiIndex) and isinstance(other, MultiIndex):

                                                                           

            ldrop_names = sorted(self_names - overlap, key=self_names_order)

            rdrop_names = sorted(other_names - overlap, key=other_names_order)



                                       

            if not len(ldrop_names + rdrop_names):

                self_jnlevels = self

                other_jnlevels = other.reorder_levels(self.names)

            else:

                self_jnlevels = self.droplevel(ldrop_names)

                other_jnlevels = other.droplevel(rdrop_names)



                                 

                                                                  

            join_idx, lidx, ridx = self_jnlevels.join(

                other_jnlevels, how=how, return_indexers=True

            )



                                        

                                           

                                                     

            dropped_names = ldrop_names + rdrop_names



                                                                           

                                                                              

                                                                       

            levels, codes, names = restore_dropped_levels_multijoin(

                self,

                other,

                dropped_names,

                join_idx,

                lidx,                          

                ridx,                          

            )



                                       

            multi_join_idx = MultiIndex(

                levels=levels, codes=codes, names=names, verify_integrity=False

            )



            multi_join_idx = multi_join_idx.remove_unused_levels()



                                                    

            if how == "right":

                level_order = other_names_list + ldrop_names

            else:

                level_order = self_names_list + rdrop_names

            multi_join_idx = multi_join_idx.reorder_levels(level_order)



            return multi_join_idx, lidx, ridx



        jl = next(iter(overlap))



                                            

                                               

        flip_order = False

        if isinstance(self, MultiIndex):

            self, other = other, self

            flip_order = True

                                                  

            flip: dict[JoinHow, JoinHow] = {"right": "left", "left": "right"}

            how = flip.get(how, how)



        level = other.names.index(jl)

        result = self._join_level(other, level, how=how)



        if flip_order:

            return result[0], result[2], result[1]

        return result



    @final

    def _join_non_unique(

        self, other: Index, how: JoinHow = "left", sort: bool = False

    ) -> tuple[Index, npt.NDArray[np.intp], npt.NDArray[np.intp]]:

        from pandas.core.reshape.merge import get_join_indexers_non_unique



                                          

        assert self.dtype == other.dtype



        left_idx, right_idx = get_join_indexers_non_unique(

            self._values, other._values, how=how, sort=sort

        )



        if how == "right":

            join_index = other.take(right_idx)

        else:

            join_index = self.take(left_idx)



        if how == "outer":

            mask = left_idx == -1

            if mask.any():

                right = other.take(right_idx)

                join_index = join_index.putmask(mask, right)



        if isinstance(join_index, ABCMultiIndex) and how == "outer":

                                    

            join_index = join_index._sort_levels_monotonic()

        return join_index, left_idx, right_idx



    @final

    def _join_level(

        self, other: Index, level, how: JoinHow = "left", keep_order: bool = True

    ) -> tuple[MultiIndex, npt.NDArray[np.intp] | None, npt.NDArray[np.intp] | None]:

        

        from pandas.core.indexes.multi import MultiIndex



        def _get_leaf_sorter(labels: list[np.ndarray]) -> npt.NDArray[np.intp]:

            

            if labels[0].size == 0:

                return np.empty(0, dtype=np.intp)



            if len(labels) == 1:

                return get_group_index_sorter(ensure_platform_int(labels[0]))



                                                       

                                                      

            tic = labels[0][:-1] != labels[0][1:]

            for lab in labels[1:-1]:

                tic |= lab[:-1] != lab[1:]



            starts = np.hstack(([True], tic, [True])).nonzero()[0]

            lab = ensure_int64(labels[-1])

            return lib.get_level_sorter(lab, ensure_platform_int(starts))



        if isinstance(self, MultiIndex) and isinstance(other, MultiIndex):

            raise TypeError("Join on level between two MultiIndex objects is ambiguous")



        left, right = self, other



        flip_order = not isinstance(self, MultiIndex)

        if flip_order:

            left, right = right, left

            flip: dict[JoinHow, JoinHow] = {"right": "left", "left": "right"}

            how = flip.get(how, how)



        assert isinstance(left, MultiIndex)



        level = left._get_level_number(level)

        old_level = left.levels[level]



        if not right.is_unique:

            raise NotImplementedError(

                "Index._join_level on non-unique index is not implemented"

            )



        new_level, left_lev_indexer, right_lev_indexer = old_level.join(

            right, how=how, return_indexers=True

        )



        if left_lev_indexer is None:

            if keep_order or len(left) == 0:

                left_indexer = None

                join_index = left

            else:                   

                left_indexer = _get_leaf_sorter(left.codes[: level + 1])

                join_index = left[left_indexer]



        else:

            left_lev_indexer = ensure_platform_int(left_lev_indexer)

            rev_indexer = lib.get_reverse_indexer(left_lev_indexer, len(old_level))

            old_codes = left.codes[level]



            taker = old_codes[old_codes != -1]

            new_lev_codes = rev_indexer.take(taker)



            new_codes = list(left.codes)

            new_codes[level] = new_lev_codes



            new_levels = list(left.levels)

            new_levels[level] = new_level



            if keep_order:                                             

                left_indexer = np.arange(len(left), dtype=np.intp)

                left_indexer = cast(np.ndarray, left_indexer)

                mask = new_lev_codes != -1

                if not mask.all():

                    new_codes = [lab[mask] for lab in new_codes]

                    left_indexer = left_indexer[mask]



            else:                                

                if level == 0:                                         

                    max_new_lev = 0 if len(new_lev_codes) == 0 else new_lev_codes.max()

                    ngroups = 1 + max_new_lev

                    left_indexer, counts = libalgos.groupsort_indexer(

                        new_lev_codes, ngroups

                    )



                                                                 

                    left_indexer = left_indexer[counts[0] :]

                    new_codes = [lab[left_indexer] for lab in new_codes]



                else:                   

                    mask = new_lev_codes != -1

                    mask_all = mask.all()

                    if not mask_all:

                        new_codes = [lab[mask] for lab in new_codes]



                    left_indexer = _get_leaf_sorter(new_codes[: level + 1])

                    new_codes = [lab[left_indexer] for lab in new_codes]



                                                           

                                                

                    if not mask_all:

                        left_indexer = mask.nonzero()[0][left_indexer]



            join_index = MultiIndex(

                levels=new_levels,

                codes=new_codes,

                names=left.names,

                verify_integrity=False,

            )



        if right_lev_indexer is not None:

            right_indexer = right_lev_indexer.take(join_index.codes[level])

        else:

            right_indexer = join_index.codes[level]



        if flip_order:

            left_indexer, right_indexer = right_indexer, left_indexer



        left_indexer = (

            None if left_indexer is None else ensure_platform_int(left_indexer)

        )

        right_indexer = (

            None if right_indexer is None else ensure_platform_int(right_indexer)

        )

        return join_index, left_indexer, right_indexer



    def _join_monotonic(

        self, other: Index, how: JoinHow = "left"

    ) -> tuple[Index, npt.NDArray[np.intp] | None, npt.NDArray[np.intp] | None]:

                                                                     

                             

                                       

                                               

        assert other.dtype == self.dtype

        assert self._can_use_libjoin and other._can_use_libjoin



        if self.equals(other):

                                                                            

                                                                      

                                     

            ret_index = other if how == "right" else self

            return ret_index, None, None



        ridx: npt.NDArray[np.intp] | None

        lidx: npt.NDArray[np.intp] | None



        if how == "left":

            if other.is_unique:

                                                                  

                join_index = self

                lidx = None

                ridx = self._left_indexer_unique(other)

            else:

                join_array, lidx, ridx = self._left_indexer(other)

                join_index, lidx, ridx = self._wrap_join_result(

                    join_array, other, lidx, ridx, how

                )

        elif how == "right":

            if self.is_unique:

                                                                  

                join_index = other

                lidx = other._left_indexer_unique(self)

                ridx = None

            else:

                join_array, ridx, lidx = other._left_indexer(self)

                join_index, lidx, ridx = self._wrap_join_result(

                    join_array, other, lidx, ridx, how

                )

        elif how == "inner":

            join_array, lidx, ridx = self._inner_indexer(other)

            join_index, lidx, ridx = self._wrap_join_result(

                join_array, other, lidx, ridx, how

            )

        elif how == "outer":

            join_array, lidx, ridx = self._outer_indexer(other)

            join_index, lidx, ridx = self._wrap_join_result(

                join_array, other, lidx, ridx, how

            )



        lidx = None if lidx is None else ensure_platform_int(lidx)

        ridx = None if ridx is None else ensure_platform_int(ridx)

        return join_index, lidx, ridx



    def _wrap_join_result(

        self,

        joined: ArrayLike,

        other: Self,

        lidx: npt.NDArray[np.intp] | None,

        ridx: npt.NDArray[np.intp] | None,

        how: JoinHow,

    ) -> tuple[Self, npt.NDArray[np.intp] | None, npt.NDArray[np.intp] | None]:

        assert other.dtype == self.dtype



        if lidx is not None and lib.is_range_indexer(lidx, len(self)):

            lidx = None

        if ridx is not None and lib.is_range_indexer(ridx, len(other)):

            ridx = None



                                                                        

        if lidx is None:

            join_index = self

        elif ridx is None:

            join_index = other

        else:

            join_index = self._constructor._with_infer(joined, dtype=self.dtype)



        names = other.names if how == "right" else self.names

        if join_index.names != names:

            join_index = join_index.set_names(names)



        return join_index, lidx, ridx



    @final

    @cache_readonly

    def _can_use_libjoin(self) -> bool:

        

        if not self.is_monotonic_increasing:

                                                            

            return False



        if type(self) is Index:

                                                                         

                                        

            return (

                isinstance(self.dtype, np.dtype)

                or isinstance(self._values, (ArrowExtensionArray, BaseMaskedArray))

                or (

                    isinstance(self.dtype, StringDtype)

                    and self.dtype.storage == "python"

                )

            )

                                                                                     

                                                           

                                                                           

                         

                                                            

                                                                

        return not isinstance(self, (ABCIntervalIndex, ABCMultiIndex))



                                                                          

                           



    @property

    def values(self) -> ArrayLike:

        

        data = self._data

        if isinstance(data, np.ndarray):

            data = data.view()

            data.flags.writeable = False

        return data



    @cache_readonly

    @doc(IndexOpsMixin.array)

    def array(self) -> ExtensionArray:

        array = self._data

        if isinstance(array, np.ndarray):

            from pandas.core.arrays.numpy_ import NumpyExtensionArray



            array = NumpyExtensionArray(array)

        return array



    @property

    def _values(self) -> ExtensionArray | np.ndarray:

        

        return self._data



    def _get_engine_target(self) -> ArrayLike:

        

        vals = self._values

        if isinstance(vals, StringArray):

                                                                

            return vals._ndarray

        if isinstance(vals, ArrowExtensionArray) and self.dtype.kind in "Mm":

            import pyarrow as pa



            pa_type = vals._pa_array.type

            if pa.types.is_timestamp(pa_type):

                vals = vals._to_datetimearray()

                return vals._ndarray.view("i8")

            elif pa.types.is_duration(pa_type):

                vals = vals._to_timedeltaarray()

                return vals._ndarray.view("i8")

        if (

            type(self) is Index

            and isinstance(self._values, ExtensionArray)

            and not isinstance(self._values, BaseMaskedArray)

            and not (

                isinstance(self._values, ArrowExtensionArray)

                and is_numeric_dtype(self.dtype)

                                 

                and self.dtype.kind != "O"

            )

        ):

                                                                              

            return self._values.astype(object)

        return vals



    @final

    def _get_join_target(self) -> np.ndarray:

        

        if isinstance(self._values, BaseMaskedArray):

                                                                            

            return self._values._data

        elif isinstance(self._values, ArrowExtensionArray):

                                                                               

                     

            return self._values.to_numpy()



                                                            

        target = self._get_engine_target()

        if not isinstance(target, np.ndarray):

            raise ValueError("_can_use_libjoin should return False.")

        return target



    def _from_join_target(self, result: np.ndarray) -> ArrayLike:

        

        if isinstance(self.values, BaseMaskedArray):

            return type(self.values)(result, np.zeros(result.shape, dtype=np.bool_))

        elif isinstance(self.values, (ArrowExtensionArray, StringArray)):

            return type(self.values)._from_sequence(result, dtype=self.dtype)

        return result



    @doc(IndexOpsMixin._memory_usage)

    def memory_usage(self, deep: bool = False) -> int:

        result = self._memory_usage(deep=deep)



                                                                   

        if "_engine" in self._cache:

            result += self._engine.sizeof(deep=deep)

        return result



    @final

    def where(self, cond, other=None) -> Index:

        

        if isinstance(self, ABCMultiIndex):

            raise NotImplementedError(

                ".where is not supported for MultiIndex operations"

            )

        cond = np.asarray(cond, dtype=bool)

        return self.putmask(~cond, other)



                          

    @final

    @classmethod

    def _raise_scalar_data_error(cls, data):

                                                                              

                                      

        raise TypeError(

            f"{cls.__name__}(...) must be called with a collection of some "

            f"kind, {repr(data) if not isinstance(data, np.generic) else str(data)} "

            "was passed"

        )



    def _validate_fill_value(self, value):

        

        dtype = self.dtype

        if isinstance(dtype, np.dtype) and dtype.kind not in "mM":

                                                      

            try:

                return np_can_hold_element(dtype, value)

            except LossySetitemError as err:

                                                       

                raise TypeError from err

        elif not can_hold_element(self._values, value):

            raise TypeError

        return value



    @cache_readonly

    def _is_memory_usage_qualified(self) -> bool:

        

        return is_object_dtype(self.dtype) or (

            is_string_dtype(self.dtype) and self.dtype.storage == "python"                            

        )



    def __contains__(self, key: Any) -> bool:

        

        hash(key)

        try:

            return key in self._engine

        except (OverflowError, TypeError, ValueError):

            return False



                                                                           

                                                                              

                                                             

    __hash__: ClassVar[None]                            



    @final

    def __setitem__(self, key, value) -> None:

        raise TypeError("Index does not support mutable operations")



    def __getitem__(self, key):

        

        getitem = self._data.__getitem__



        key = lib.item_from_zerodim(key)

        if is_integer(key) or is_float(key):

                                                                    

            key = com.cast_scalar_indexer(key)

            return getitem(key)



        if isinstance(key, slice):

                                                                        

                                                                

            return self._getitem_slice(key)



        if com.is_bool_indexer(key):

                                                                              

                                                                     

                                               

                                                                              

            if isinstance(getattr(key, "dtype", None), ExtensionDtype):

                key = key.to_numpy(dtype=bool, na_value=False)

            else:

                key = np.asarray(key, dtype=bool)



            if not isinstance(self.dtype, ExtensionDtype):

                if len(key) == 0 and len(key) != len(self):

                    raise ValueError(

                        "The length of the boolean indexer cannot be 0 "

                        "when the Index has length greater than 0."

                    )



        result = getitem(key)

                                                                             

        if result.ndim > 1:

            disallow_ndim_indexing(result)



                                                                      

                                      

        return self._constructor._simple_new(result, name=self._name)



    def _getitem_slice(self, slobj: slice) -> Self:

        

        res = self._data[slobj]

        result = type(self)._simple_new(res, name=self._name, refs=self._references)

        if "_engine" in self._cache:

            reverse = slobj.step is not None and slobj.step < 0

            result._engine._update_from_sliced(self._engine, reverse=reverse)                            



        return result



    @final

    def _can_hold_identifiers_and_holds_name(self, name) -> bool:

        

        if (

            is_object_dtype(self.dtype)

            or is_string_dtype(self.dtype)

            or isinstance(self.dtype, CategoricalDtype)

        ):

            return name in self

        return False



    def append(self, other: Index | Sequence[Index]) -> Index:

        

        to_concat = [self]



        if isinstance(other, (list, tuple)):

            to_concat += list(other)

        else:

                                                                           

                                                               

            to_concat.append(other)                          



        for obj in to_concat:

            if not isinstance(obj, Index):

                raise TypeError("all inputs must be Index")



        names = {obj.name for obj in to_concat}

        name = None if len(names) > 1 else self.name



        return self._concat(to_concat, name)



    def _concat(self, to_concat: list[Index], name: Hashable) -> Index:

        

        to_concat_vals = [x._values for x in to_concat]



        result = concat_compat(to_concat_vals)



        return Index._with_infer(result, name=name)



    def putmask(self, mask, value) -> Index:

        

        mask, noop = validate_putmask(self._values, mask)

        if noop:

            return self.copy()



        if self.dtype != object and is_valid_na_for_dtype(value, self.dtype):

                                                                         

            value = self._na_value



        try:

            converted = self._validate_fill_value(value)

        except (LossySetitemError, ValueError, TypeError) as err:

            if is_object_dtype(self.dtype):                    

                raise err



                                                    

            dtype = self._find_common_type_compat(value)

            return self.astype(dtype).putmask(mask, value)



        values = self._values.copy()



        if isinstance(values, np.ndarray):

            converted = setitem_datetimelike_compat(values, mask.sum(), converted)

            np.putmask(values, mask, converted)



        else:

                                                                     

                                                     

            values._putmask(mask, value)



        return self._shallow_copy(values)



    def equals(self, other: Any) -> bool:

        

        if self.is_(other):

            return True



        if not isinstance(other, Index):

            return False



        if len(self) != len(other):

                                                         

            return False



        if isinstance(self.dtype, StringDtype) and other.dtype != self.dtype:

                                                                

                                              

            return other.equals(self.astype(object))



        if is_object_dtype(self.dtype) and not is_object_dtype(other.dtype):

                                                                    

            return other.equals(self)



        if isinstance(other, ABCMultiIndex):

                                                        

            return other.equals(self)



        if isinstance(self._values, ExtensionArray):

                                                              

            if not isinstance(other, type(self)):

                return False



            earr = cast(ExtensionArray, self._data)

            return earr.equals(other._data)



        if isinstance(other.dtype, ExtensionDtype):

                                                            

            return other.equals(self)



        return array_equivalent(self._values, other._values)



    @final

    def identical(self, other) -> bool:

        

        return (

            self.equals(other)

            and all(

                getattr(self, c, None) == getattr(other, c, None)

                for c in self._comparables

            )

            and type(self) == type(other)

            and self.dtype == other.dtype

        )



    @final

    def asof(self, label):

        

        self._searchsorted_monotonic(label)                       

        try:

            loc = self.get_loc(label)

        except (KeyError, TypeError) as err:

                                                        

                                                                        

                                           

            indexer = self.get_indexer([label], method="pad")

            if indexer.ndim > 1 or indexer.size > 1:

                raise TypeError("asof requires scalar valued input") from err

            loc = indexer.item()

            if loc == -1:

                return self._na_value

        else:

            if isinstance(loc, slice):

                loc = loc.indices(len(self))[-1]



        return self[loc]



    def asof_locs(

        self, where: Index, mask: npt.NDArray[np.bool_]

    ) -> npt.NDArray[np.intp]:

        

                                                                                    

                                                                 

                                                                         

        locs = self._values[mask].searchsorted(

            where._values,

            side="right",                               

        )

        locs = np.where(locs > 0, locs - 1, 0)



        result = np.arange(len(self), dtype=np.intp)[mask].take(locs)



        first_value = self._values[mask.argmax()]

        result[(locs == 0) & (where._values < first_value)] = -1



        return result



    @overload

    def sort_values(

        self,

        *,

        return_indexer: Literal[False] = ...,

        ascending: bool = ...,

        na_position: NaPosition = ...,

        key: Callable | None = ...,

    ) -> Self: ...



    @overload

    def sort_values(

        self,

        *,

        return_indexer: Literal[True],

        ascending: bool = ...,

        na_position: NaPosition = ...,

        key: Callable | None = ...,

    ) -> tuple[Self, np.ndarray]: ...



    @overload

    def sort_values(

        self,

        *,

        return_indexer: bool = ...,

        ascending: bool = ...,

        na_position: NaPosition = ...,

        key: Callable | None = ...,

    ) -> Self | tuple[Self, np.ndarray]: ...



    def sort_values(

        self,

        *,

        return_indexer: bool = False,

        ascending: bool = True,

        na_position: NaPosition = "last",

        key: Callable | None = None,

    ) -> Self | tuple[Self, np.ndarray]:

        

        if key is None and (

            (ascending and self.is_monotonic_increasing)

            or (not ascending and self.is_monotonic_decreasing)

        ):

            if return_indexer:

                indexer = np.arange(len(self), dtype=np.intp)

                return self.copy(), indexer

            else:

                return self.copy()



                                                                      

                                           

        if not isinstance(self, ABCMultiIndex):

            _as = nargsort(

                items=self, ascending=ascending, na_position=na_position, key=key

            )

        else:

            idx = cast(Index, ensure_key_mapped(self, key))

            _as = idx.argsort(na_position=na_position)

            if not ascending:

                _as = _as[::-1]



        sorted_index = self.take(_as)



        if return_indexer:

            return sorted_index, _as

        else:

            return sorted_index



    def shift(self, periods: int = 1, freq=None) -> Self:

        

        raise NotImplementedError(

            f"This method is only implemented for DatetimeIndex, PeriodIndex and "

            f"TimedeltaIndex; Got type {type(self).__name__}"

        )



    def argsort(self, *args, **kwargs) -> npt.NDArray[np.intp]:

        

                                                            

                                    

        return self._data.argsort(*args, **kwargs)



    def _check_indexing_error(self, key) -> None:

        if not is_scalar(key):

                                                                             

                                                                              

            raise InvalidIndexError(key)



    @cache_readonly

    def _should_fallback_to_positional(self) -> bool:

        

        return self.inferred_type not in {

            "integer",

            "mixed-integer",

            "floating",

            "complex",

        }



    _index_shared_docs["get_indexer_non_unique"] = """
        Compute indexer and mask for new index given the current index.

        The indexer should be then used as an input to ndarray.take to align the
        current data to the new index.

        Parameters
        ----------
        target : %(target_klass)s
            An iterable containing the values to be used for computing indexer.

        Returns
        -------
        indexer : np.ndarray[np.intp]
            Integers from 0 to n - 1 indicating that the index at these
            positions matches the corresponding target values. Missing values
            in the target are marked by -1.
        missing : np.ndarray[np.intp]
            An indexer into the target of the values not found.
            These correspond to the -1 in the indexer array.

        See Also
        --------
        Index.get_indexer : Computes indexer and mask for new index given
            the current index.
        Index.get_indexer_for : Returns an indexer even when non-unique.

        Examples
        --------
        >>> index = pd.Index(['c', 'b', 'a', 'b', 'b'])
        >>> index.get_indexer_non_unique(['b', 'b'])
        (array([1, 3, 4, 1, 3, 4]), array([], dtype=int64))

        In the example below there are no matched values.

        >>> index = pd.Index(['c', 'b', 'a', 'b', 'b'])
        >>> index.get_indexer_non_unique(['q', 'r', 't'])
        (array([-1, -1, -1]), array([0, 1, 2]))

        For this reason, the returned ``indexer`` contains only integers equal to -1.
        It demonstrates that there's no match between the index and the ``target``
        values at these positions. The mask [0, 1, 2] in the return value shows that
        the first, second, and third elements are missing.

        Notice that the return value is a tuple contains two items. In the example
        below the first item is an array of locations in ``index``. The second
        item is a mask shows that the first and third elements are missing.

        >>> index = pd.Index(['c', 'b', 'a', 'b', 'b'])
        >>> index.get_indexer_non_unique(['f', 'b', 's'])
        (array([-1,  1,  3,  4, -1]), array([0, 2]))
        """



    @Appender(_index_shared_docs["get_indexer_non_unique"] % _index_doc_kwargs)

    def get_indexer_non_unique(

        self, target

    ) -> tuple[npt.NDArray[np.intp], npt.NDArray[np.intp]]:

        target = self._maybe_cast_listlike_indexer(target)



        if not self._should_compare(target) and not self._should_partial_index(target):

                                                                           

                                                       

            return self._get_indexer_non_comparable(target, method=None, unique=False)



        pself, ptarget = self._maybe_downcast_for_indexing(target)

        if pself is not self or ptarget is not target:

            return pself.get_indexer_non_unique(ptarget)



        if self.dtype != target.dtype:

                                                                      

                                                  

            dtype = self._find_common_type_compat(target)



            this = self.astype(dtype, copy=False)

            that = target.astype(dtype, copy=False)

            return this.get_indexer_non_unique(that)



                                                                       

                                                                



                                                                      

                                                    

        if self._is_multi and target._is_multi:

            engine = self._engine

                                                                             

                                                 

            tgt_values = engine._extract_level_codes(target)                            

        else:

            tgt_values = target._get_engine_target()



        indexer, missing = self._engine.get_indexer_non_unique(tgt_values)

        return ensure_platform_int(indexer), ensure_platform_int(missing)



    @final

    def get_indexer_for(self, target) -> npt.NDArray[np.intp]:

        

        if self._index_as_unique:

            return self.get_indexer(target)

        indexer, _ = self.get_indexer_non_unique(target)

        return indexer



    def _get_indexer_strict(self, key, axis_name: str_t) -> tuple[Index, np.ndarray]:

        

        keyarr = key

        if not isinstance(keyarr, Index):

            keyarr = com.asarray_tuplesafe(keyarr)



        if self._index_as_unique:

            indexer = self.get_indexer_for(keyarr)

            keyarr = self.reindex(keyarr)[0]

        else:

            keyarr, indexer, new_indexer = self._reindex_non_unique(keyarr)



        self._raise_if_missing(keyarr, indexer, axis_name)



        keyarr = self.take(indexer)

        if isinstance(key, Index):

                                                    

            keyarr.name = key.name

        if lib.is_np_dtype(keyarr.dtype, "mM") or isinstance(

            keyarr.dtype, DatetimeTZDtype

        ):

                                                                               

            if isinstance(key, list) or (

                isinstance(key, type(self))

                                                 

                and key.freq is None                              

            ):

                keyarr = keyarr._with_freq(None)



        return keyarr, indexer



    def _raise_if_missing(self, key, indexer, axis_name: str_t) -> None:

        

        if len(key) == 0:

            return



                              

        missing_mask = indexer < 0

        nmissing = missing_mask.sum()



        if nmissing:

            if nmissing == len(indexer):

                raise KeyError(f"None of [{key}] are in the [{axis_name}]")



            not_found = list(ensure_index(key)[missing_mask.nonzero()[0]].unique())

            raise KeyError(f"{not_found} not in index")



    @overload

    def _get_indexer_non_comparable(

        self, target: Index, method, unique: Literal[True] = ...

    ) -> npt.NDArray[np.intp]: ...



    @overload

    def _get_indexer_non_comparable(

        self, target: Index, method, unique: Literal[False]

    ) -> tuple[npt.NDArray[np.intp], npt.NDArray[np.intp]]: ...



    @overload

    def _get_indexer_non_comparable(

        self, target: Index, method, unique: bool = True

    ) -> npt.NDArray[np.intp] | tuple[npt.NDArray[np.intp], npt.NDArray[np.intp]]: ...



    @final

    def _get_indexer_non_comparable(

        self, target: Index, method, unique: bool = True

    ) -> npt.NDArray[np.intp] | tuple[npt.NDArray[np.intp], npt.NDArray[np.intp]]:

        

        if method is not None:

            other_dtype = _unpack_nested_dtype(target)

            raise TypeError(f"Cannot compare dtypes {self.dtype} and {other_dtype}")



        no_matches = -1 * np.ones(target.shape, dtype=np.intp)

        if unique:

                                     

            return no_matches

        else:

                                                

            missing = np.arange(len(target), dtype=np.intp)

            return no_matches, missing



    @property

    def _index_as_unique(self) -> bool:

        

        return self.is_unique



    _requires_unique_msg = "Reindexing only valid with uniquely valued Index objects"



    @final

    def _maybe_downcast_for_indexing(self, other: Index) -> tuple[Index, Index]:

        



        if isinstance(self, ABCDatetimeIndex) and isinstance(other, ABCDatetimeIndex):

            if (

                self.tz is not None

                and other.tz is not None

                and not tz_compare(self.tz, other.tz)

            ):

                                    

                return self.tz_convert("UTC"), other.tz_convert("UTC")



        elif self.inferred_type == "date" and isinstance(other, ABCDatetimeIndex):

            try:

                return type(other)(self), other

            except OutOfBoundsDatetime:

                return self, other

        elif self.inferred_type == "timedelta" and isinstance(other, ABCTimedeltaIndex):

                                                    

            return type(other)(self), other



        elif self.dtype.kind == "u" and other.dtype.kind == "i":

                      

            if other.min() >= 0:

                                                

                                                                             

                return self, other.astype(self.dtype)



        elif self._is_multi and not other._is_multi:

            try:

                                                              

                other = type(self).from_tuples(other)                              

            except (TypeError, ValueError):

                                                         

                self = Index(self._values)



        if not is_object_dtype(self.dtype) and is_object_dtype(other.dtype):

                                                                          

            other, self = other._maybe_downcast_for_indexing(self)



        return self, other



    @final

    def _find_common_type_compat(self, target) -> DtypeObj:

        

        target_dtype, _ = infer_dtype_from(target)



        if using_string_dtype():

                                                                           

                                                                                   

                                                                            

                                                               

            from pandas.core.indexes.range import RangeIndex



            if len(self) == 0 and (

                isinstance(self, RangeIndex) or self.dtype == np.object_

            ):

                return target_dtype

            if (

                isinstance(target, Index)

                and len(target) == 0

                and (isinstance(target, RangeIndex) or target_dtype == np.object_)

            ):

                return self.dtype



                                                                                        

                                                                              

                   

                                   

                                          

                                                              

        if self.dtype == "uint64" or target_dtype == "uint64":

            if is_signed_integer_dtype(self.dtype) or is_signed_integer_dtype(

                target_dtype

            ):

                return _dtype_obj



        dtype = find_result_type(self.dtype, target)

        dtype = common_dtype_categorical_compat([self, target], dtype)

        return dtype



    @final

    def _should_compare(self, other: Index) -> bool:

        



                                                                     

                                                                           

        if (

            other.inferred_type == "boolean" and is_any_real_numeric_dtype(self.dtype)

        ) or (

            self.inferred_type == "boolean" and is_any_real_numeric_dtype(other.dtype)

        ):

                                                                            

                                                                                 

                            

            return False



        dtype = _unpack_nested_dtype(other)

        return (

            self._is_comparable_dtype(dtype)

            or is_object_dtype(dtype)

            or is_string_dtype(dtype)

        )



    def _is_comparable_dtype(self, dtype: DtypeObj) -> bool:

        

        if self.dtype.kind == "b":

            return dtype.kind == "b"

        elif is_numeric_dtype(self.dtype):

            return is_numeric_dtype(dtype)

                                                                             

                                                                

        return True



    @final

    def groupby(self, values) -> PrettyDict[Hashable, Index]:

        

                                                        

                                   

        if isinstance(values, ABCMultiIndex):

            values = values._values

        values = Categorical(values)

        result = values._reverse_indexer()



                          

        result = {k: self.take(v) for k, v in result.items()}



        return PrettyDict(result)



    def map(self, mapper, na_action: Literal["ignore"] | None = None):

        

        from pandas.core.indexes.multi import MultiIndex



        new_values = self._map_values(mapper, na_action=na_action)



                                    

        if new_values.size and isinstance(new_values[0], tuple):

            if isinstance(self, MultiIndex):

                names = self.names

            elif self.name:

                names = [self.name] * len(new_values[0])

            else:

                names = None

            return MultiIndex.from_tuples(new_values, names=names)



        dtype = None

        if not new_values.size:

                   

            dtype = self.dtype

        elif isinstance(new_values, Categorical):

                                                  

            dtype = new_values.dtype

        else:

            if isinstance(self, MultiIndex):

                arr = self[:0].to_flat_index().array

            else:

                arr = self[:0].array

                                                                         

                                                                         

                                                          

            new_values = arr._cast_pointwise_result(new_values)

            dtype = new_values.dtype

        return Index(new_values, dtype=dtype, copy=False, name=self.name)



                                                

    @final

    def _transform_index(self, func, *, level=None) -> Index:

        

        if isinstance(self, ABCMultiIndex):

            values = [

                self.get_level_values(i).map(func)

                if i == level or level is None

                else self.get_level_values(i)

                for i in range(self.nlevels)

            ]

            return type(self).from_arrays(values)

        else:

            items = [func(x) for x in self]

            return Index(items, name=self.name, tupleize_cols=False)



    def isin(self, values, level: str_t | int | None = None) -> npt.NDArray[np.bool_]:

        

        if level is not None:

            self._validate_index_level(level)

        return algos.isin(self._values, values)



    def _get_string_slice(self, key: str_t):

                                              

                                                                     

        raise NotImplementedError



    def slice_indexer(

        self,

        start: Hashable | None = None,

        end: Hashable | None = None,

        step: int | None = None,

    ) -> slice:

        

        start_slice, end_slice = self.slice_locs(start, end, step=step)



                        

        if not is_scalar(start_slice):

            raise AssertionError("Start slice bound is non-scalar")

        if not is_scalar(end_slice):

            raise AssertionError("End slice bound is non-scalar")



        return slice(start_slice, end_slice, step)



    def _maybe_cast_indexer(self, key):

        

        return key



    def _maybe_cast_listlike_indexer(self, target) -> Index:

        

        target_index = ensure_index(target)

        if (

            not hasattr(target, "dtype")

            and self.dtype == object

            and target_index.dtype == "string"

        ):

                                                                                     

                                                                                      

            target_index = Index(target, dtype=self.dtype)

        return target_index



    @final

    def _validate_indexer(

        self,

        form: Literal["positional", "slice"],

        key,

        kind: Literal["getitem", "iloc"],

    ) -> None:

        

        if not lib.is_int_or_none(key):

            self._raise_invalid_indexer(form, key)



    def _maybe_cast_slice_bound(self, label, side: str_t):

        



                                                                           

                                                                                   



        if is_numeric_dtype(self.dtype):

            return self._maybe_cast_indexer(label)



                                                      

        if (is_float(label) or is_integer(label)) and label not in self:

            self._raise_invalid_indexer("slice", label)



        return label



    def _searchsorted_monotonic(self, label, side: Literal["left", "right"] = "left"):

        if self.is_monotonic_increasing:

            return self.searchsorted(label, side=side)

        elif self.is_monotonic_decreasing:

                                                                           

                                                                          

                               

            pos = self[::-1].searchsorted(

                label, side="right" if side == "left" else "left"

            )

            return len(self) - pos



        raise ValueError("index must be monotonic increasing or decreasing")



    def get_slice_bound(self, label, side: Literal["left", "right"]) -> int:

        



        if side not in ("left", "right"):

            raise ValueError(

                "Invalid value for side kwarg, must be either "

                f"'left' or 'right': {side}"

            )



        original_label = label



                                                                             

                                                           

        label = self._maybe_cast_slice_bound(label, side)



                                      

        try:

            slc = self.get_loc(label)

        except KeyError as err:

            try:

                return self._searchsorted_monotonic(label, side)

            except ValueError:

                                             

                raise err from None



        if isinstance(slc, np.ndarray):

                                                       

                                                                 

            assert is_bool_dtype(slc.dtype)

            slc = lib.maybe_booleans_to_slice(slc.view("u1"))

            if isinstance(slc, np.ndarray):

                raise KeyError(

                    f"Cannot get {side} slice bound for non-unique "

                    f"label: {original_label!r}"

                )



        if isinstance(slc, slice):

            if side == "left":

                return slc.start

            else:

                return slc.stop

        else:

            if side == "right":

                return slc + 1

            else:

                return slc



    def slice_locs(

        self,

        start: SliceType = None,

        end: SliceType = None,

        step: int | None = None,

    ) -> tuple[int, int]:

        

        inc = step is None or step >= 0



        if not inc:

                                                               

            start, end = end, start



                                                                               

                                                                  

        if isinstance(start, (str, datetime)) and isinstance(end, (str, datetime)):

            try:

                ts_start = Timestamp(start)

                ts_end = Timestamp(end)

            except (ValueError, TypeError):

                pass

            else:

                if not tz_compare(ts_start.tzinfo, ts_end.tzinfo):

                    raise ValueError("Both dates must have the same UTC offset")



        start_slice = None

        if start is not None:

            start_slice = self.get_slice_bound(start, "left")

        if start_slice is None:

            start_slice = 0



        end_slice = None

        if end is not None:

            end_slice = self.get_slice_bound(end, "right")

        if end_slice is None:

            end_slice = len(self)



        if not inc:

                                                                               

             

                                                         

             

                                                      

                                                    

                                                    

                                                           

                                                           

                                                           

                                                  

                                                  

                                                      

             

            end_slice, start_slice = start_slice - 1, end_slice - 1



                                                                             

                                                                           

                               

            if end_slice == -1:

                end_slice -= len(self)

            if start_slice == -1:

                start_slice -= len(self)



        return start_slice, end_slice



    def delete(

        self, loc: int | np.integer | list[int] | npt.NDArray[np.integer]

    ) -> Self:

        

        values = self._values

        res_values: ArrayLike

        if isinstance(values, np.ndarray):

                                                                          

            res_values = np.delete(values, loc)

        else:

            res_values = values.delete(loc)



                                                                

        return self._constructor._simple_new(res_values, name=self.name)



    def insert(self, loc: int, item) -> Index:

        

        item = lib.item_from_zerodim(item)

        if is_valid_na_for_dtype(item, self.dtype) and self.dtype != object:

            item = self._na_value



        arr = self._values



        if using_string_dtype() and len(self) == 0 and self.dtype == np.object_:

                                                                       

                                                                         

                                                               

            dtype = self._find_common_type_compat(item)

            if dtype != self.dtype:

                return self.astype(dtype).insert(loc, item)



        try:

            if isinstance(arr, ExtensionArray):

                res_values = arr.insert(loc, item)

                return type(self)._simple_new(res_values, name=self.name)

            else:

                item = self._validate_fill_value(item)

        except (TypeError, ValueError, LossySetitemError):

                                                                   

                                                                           

                                                            

            dtype = self._find_common_type_compat(item)

            if dtype == self.dtype:

                                                                        

                raise

            return self.astype(dtype).insert(loc, item)



        if arr.dtype != object or not isinstance(

            item, (tuple, np.datetime64, np.timedelta64)

        ):

                                                                                

                                                                           

                                                                                  

            casted = arr.dtype.type(item)

            new_values = np.insert(arr, loc, casted)



        else:

                                                                           

                                                

            new_values = np.insert(arr, loc, None)                               

            loc = loc if loc >= 0 else loc - 1

            new_values[loc] = item



                                                     

        out = Index(new_values, dtype=new_values.dtype, name=self.name)

        return out



    def drop(

        self,

        labels: Index | np.ndarray | Iterable[Hashable],

        errors: IgnoreRaise = "raise",

    ) -> Index:

        

        if not isinstance(labels, Index):

                                                 

            arr_dtype = "object" if self.dtype == "object" else None

            labels = com.index_labels_to_array(labels, dtype=arr_dtype)



        indexer = self.get_indexer_for(labels)

        mask = indexer == -1

        if mask.any():

            if errors != "ignore":

                raise KeyError(f"{labels[mask].tolist()} not found in axis")

            indexer = indexer[~mask]

        return self.delete(indexer)



    @final

    def infer_objects(self, copy: bool = True) -> Index:

        

        if self._is_multi:

            raise NotImplementedError(

                "infer_objects is not implemented for MultiIndex. "

                "Use index.to_frame().infer_objects() instead."

            )

        if self.dtype != object:

            return self.copy() if copy else self



        values = self._values

        values = cast("npt.NDArray[np.object_]", values)

        res_values = lib.maybe_convert_objects(

            values,

            convert_non_numeric=True,

        )

        if copy and res_values is values:

            return self.copy()

        result = Index(res_values, name=self.name)

        if not copy and res_values is values and self._references is not None:

            result._references = self._references

            result._references.add_index_reference(result)

        return result



    @final

    def diff(self, periods: int = 1) -> Index:

        

        return Index(self.to_series().diff(periods))



    def round(self, decimals: int = 0) -> Self:

        

        return self._constructor(self.to_series().round(decimals))



                                                                          

                                                         



    def _cmp_method(self, other, op):

        

        if self.is_(other):

                      

            if op in {operator.eq, operator.le, operator.ge}:

                arr = np.ones(len(self), dtype=bool)

                if self._can_hold_na and not isinstance(self, ABCMultiIndex):

                                                                       

                    arr[self.isna()] = False

                return arr

            elif op is operator.ne:

                arr = np.zeros(len(self), dtype=bool)

                if self._can_hold_na and not isinstance(self, ABCMultiIndex):

                    arr[self.isna()] = True

                return arr



        if isinstance(other, (np.ndarray, Index, ABCSeries, ExtensionArray)) and len(

            self

        ) != len(other):

            raise ValueError("Lengths must match to compare")



        if not isinstance(other, ABCMultiIndex):

            other = extract_array(other, extract_numpy=True)

        else:

            other = np.asarray(other)



        if is_object_dtype(self.dtype) and isinstance(other, ExtensionArray):

                                           

            result = op(self._values, other)



        elif isinstance(self._values, ExtensionArray):

            result = op(self._values, other)



        elif is_object_dtype(self.dtype) and not isinstance(self, ABCMultiIndex):

                                   

            result = ops.comp_method_OBJECT_ARRAY(op, self._values, other)



        else:

            result = ops.comparison_op(self._values, other, op)



        return result



    @final

    def _logical_method(self, other, op):

        res_name = ops.get_op_result_name(self, other)



        lvalues = self._values

        rvalues = extract_array(other, extract_numpy=True, extract_range=True)



        res_values = ops.logical_op(lvalues, rvalues, op)

        return self._construct_result(res_values, name=res_name, other=other)



    @final

    def _construct_result(self, result, name, other):

        if isinstance(result, tuple):

            return (

                Index(result[0], name=name, dtype=result[0].dtype),

                Index(result[1], name=name, dtype=result[1].dtype),

            )

        return Index(result, name=name, dtype=result.dtype)



    def _arith_method(self, other, op):

        if (

            isinstance(other, Index)

            and is_object_dtype(other.dtype)

            and type(other) is not Index

        ):

                                                                                       

                                                              

                                                                   

            return NotImplemented



        return super()._arith_method(other, op)



    @final

    def _unary_method(self, op):

        result = op(self._values)

        return Index(result, name=self.name)



    def __abs__(self) -> Index:

        return self._unary_method(operator.abs)



    def __neg__(self) -> Index:

        return self._unary_method(operator.neg)



    def __pos__(self) -> Index:

        return self._unary_method(operator.pos)



    def __invert__(self) -> Index:

                 

        return self._unary_method(operator.inv)



                                                                          

                



    def any(self, *args, **kwargs):

        

        nv.validate_any(args, kwargs)

        self._maybe_disable_logical_methods("any")

        vals = self._values

        if not isinstance(vals, np.ndarray):

                                                                             

                                

            return vals._reduce("any")

        return np.any(vals)



    def all(self, *args, **kwargs):

        

        nv.validate_all(args, kwargs)

        self._maybe_disable_logical_methods("all")

        vals = self._values

        if not isinstance(vals, np.ndarray):

                                                                             

                                

            return vals._reduce("all")

        return np.all(vals)



    @final

    def _maybe_disable_logical_methods(self, opname: str_t) -> None:

        

        if isinstance(self, ABCMultiIndex):

            raise TypeError(f"cannot perform {opname} with {type(self).__name__}")



    @Appender(IndexOpsMixin.argmin.__doc__)

    def argmin(

        self, axis: AxisInt | None = None, skipna: bool = True, *args, **kwargs

    ) -> int:

        nv.validate_argmin(args, kwargs)

        nv.validate_minmax_axis(axis)



        if not self._is_multi and self.hasnans:

            if not skipna:

                raise ValueError("Encountered an NA value with skipna=False")

            elif self._isnan.all():

                raise ValueError("Encountered all NA values")



        return super().argmin(skipna=skipna)



    @Appender(IndexOpsMixin.argmax.__doc__)

    def argmax(

        self, axis: AxisInt | None = None, skipna: bool = True, *args, **kwargs

    ) -> int:

        nv.validate_argmax(args, kwargs)

        nv.validate_minmax_axis(axis)



        if not self._is_multi and self.hasnans:

            if not skipna:

                raise ValueError("Encountered an NA value with skipna=False")

            elif self._isnan.all():

                raise ValueError("Encountered all NA values")

        return super().argmax(skipna=skipna)



    def min(self, axis: AxisInt | None = None, skipna: bool = True, *args, **kwargs):

        

        nv.validate_min(args, kwargs)

        nv.validate_minmax_axis(axis)



        if not len(self):

            return self._na_value



        if len(self) and self.is_monotonic_increasing:

                         

            first = self[0]

            if not isna(first):

                return first



        if not self._is_multi and self.hasnans:

                                     

            mask = self._isnan

            if not skipna or mask.all():

                return self._na_value



        if not self._is_multi and not isinstance(self._values, np.ndarray):

            return self._values._reduce(name="min", skipna=skipna)



        return nanops.nanmin(self._values, skipna=skipna)



    def max(self, axis: AxisInt | None = None, skipna: bool = True, *args, **kwargs):

        



        nv.validate_max(args, kwargs)

        nv.validate_minmax_axis(axis)



        if not len(self):

            return self._na_value



        if len(self) and self.is_monotonic_increasing:

                         

            last = self[-1]

            if not isna(last):

                return last



        if not self._is_multi and self.hasnans:

                                     

            mask = self._isnan

            if not skipna or mask.all():

                return self._na_value



        if not self._is_multi and not isinstance(self._values, np.ndarray):

            return self._values._reduce(name="max", skipna=skipna)



        return nanops.nanmax(self._values, skipna=skipna)



                                                                          



    @final

    @property

    def shape(self) -> Shape:

        

                                                                              

        return (len(self),)





def maybe_sequence_to_range(sequence) -> Any | range:

    

    if isinstance(sequence, (range, ExtensionArray)):

        return sequence

    elif len(sequence) == 1 or lib.infer_dtype(sequence, skipna=False) != "integer":

        return sequence

    elif isinstance(sequence, (ABCSeries, Index)) and not (

        isinstance(sequence.dtype, np.dtype) and sequence.dtype.kind == "i"

    ):

        return sequence

    if len(sequence) == 0:

        return range(0)

    try:

        np_sequence = np.asarray(sequence, dtype=np.int64)

    except OverflowError:

        return sequence

    diff = np_sequence[1] - np_sequence[0]

    if diff == 0:

        return sequence

    elif len(sequence) == 2 or lib.is_sequence_range(np_sequence, diff):

        return range(np_sequence[0], np_sequence[-1] + diff, diff)

    else:

        return sequence





def ensure_index_from_sequences(sequences, names=None) -> Index:

    

    from pandas.core.indexes.api import default_index

    from pandas.core.indexes.multi import MultiIndex



    if len(sequences) == 0:

        return default_index(0)

    elif len(sequences) == 1:

        if names is not None:

            names = names[0]

        return Index(maybe_sequence_to_range(sequences[0]), name=names)

    else:

                                                           

        return MultiIndex.from_arrays(sequences, names=names)





def ensure_index(index_like: Axes, copy: bool = False) -> Index:

    

    if isinstance(index_like, Index):

        if copy:

            index_like = index_like.copy()

        return index_like



    if isinstance(index_like, ABCSeries):

        name = index_like.name

        return Index(index_like, name=name, copy=copy)



    if is_iterator(index_like):

        index_like = list(index_like)



    if isinstance(index_like, list):

        if type(index_like) is not list:

                                                                     

                                       

            index_like = list(index_like)



        if index_like and lib.is_all_arraylike(index_like):

            from pandas.core.indexes.multi import MultiIndex



            return MultiIndex.from_arrays(index_like)

        else:

            return Index(index_like, copy=copy, tupleize_cols=False)

    else:

        return Index(index_like, copy=copy)





def trim_front(strings: list[str]) -> list[str]:

    

    if not strings:

        return strings

    smallest_leading_space = min(len(x) - len(x.lstrip()) for x in strings)

    if smallest_leading_space > 0:

        strings = [x[smallest_leading_space:] for x in strings]

    return strings





def _validate_join_method(method: str) -> None:

    if method not in ["left", "right", "inner", "outer"]:

        raise ValueError(f"do not recognize join method {method}")





def maybe_extract_name(name, obj, cls) -> Hashable:

    

    if name is None and isinstance(obj, (Index, ABCSeries)):

                                                                        

                                  

        name = obj.name



              

    if not is_hashable(name):

        raise TypeError(f"{cls.__name__}.name must be a hashable type")



    return name





def get_unanimous_names(*indexes: Index) -> tuple[Hashable, ...]:

    

    name_tups = (tuple(i.names) for i in indexes)

    name_sets = ({*ns} for ns in zip_longest(*name_tups))

    names = tuple(ns.pop() if len(ns) == 1 else None for ns in name_sets)

    return names





def _unpack_nested_dtype(other: Index) -> DtypeObj:

    

    dtype = other.dtype

    if isinstance(dtype, CategoricalDtype):

                                                                   

                    

        return dtype.categories.dtype

    elif isinstance(dtype, ArrowDtype):

                  

        import pyarrow as pa



        if pa.types.is_dictionary(dtype.pyarrow_dtype):

            other = other[:0].astype(ArrowDtype(dtype.pyarrow_dtype.value_type))

    return other.dtype





def _maybe_try_sort(result: Index | ArrayLike, sort: bool | None):

    if sort is not False:

        try:

                                                                          

                                                                      

                                                                                   

                                                                   

                                                         

            result = algos.safe_sort(result)                            

        except TypeError as err:

            if sort is True:

                raise

            warnings.warn(

                f"{err}, sort order is undefined for incomparable objects.",

                RuntimeWarning,

                stacklevel=find_stack_level(),

            )

    return result





def get_values_for_csv(

    values: ArrayLike,

    *,

    date_format,

    na_rep: str = "nan",

    quoting=None,

    float_format=None,

    decimal: str = ".",

) -> npt.NDArray[np.object_]:

    

    if isinstance(values, Categorical) and values.categories.dtype.kind in "Mm":

                                                                  

        values = algos.take_nd(

            values.categories._values,

            ensure_platform_int(values._codes),

            fill_value=na_rep,

        )



    values = ensure_wrapped_if_datetimelike(values)



    if isinstance(values, (DatetimeArray, TimedeltaArray)):

        if values.ndim == 1:

            result = values._format_native_types(na_rep=na_rep, date_format=date_format)

            result = result.astype(object, copy=False)

            return result



                                                                                     

        results_converted = []

        for i in range(len(values)):

            result = values[i, :]._format_native_types(

                na_rep=na_rep, date_format=date_format

            )

            results_converted.append(result.astype(object, copy=False))

        return np.vstack(results_converted)



    elif isinstance(values.dtype, PeriodDtype):

                                                  

        values = cast("PeriodArray", values)

        res = values._format_native_types(na_rep=na_rep, date_format=date_format)

        return res



    elif isinstance(values.dtype, IntervalDtype):

                                                  

        values = cast("IntervalArray", values)

        mask = values.isna()

        if not quoting:

            result = np.asarray(values).astype(str)

        else:

            result = np.array(values, dtype=object, copy=True)



        result[mask] = na_rep

        return result



    elif values.dtype.kind == "f" and not isinstance(values.dtype, SparseDtype):

                                                               

                                                                 

                                                           

        if float_format is None and decimal == ".":

            mask = isna(values)



            if not quoting:

                values = values.astype(str)

            else:

                values = np.array(values, dtype="object")



            values[mask] = na_rep

            values = values.astype(object, copy=False)

            return values



        from pandas.io.formats.format import FloatArrayFormatter



        formatter = FloatArrayFormatter(

            values,

            na_rep=na_rep,

            float_format=float_format,

            decimal=decimal,

            quoting=quoting,

            fixed_width=False,

        )

        res = formatter.get_result_as_array()

        res = res.astype(object, copy=False)

        return res



    elif isinstance(values, ExtensionArray):

        mask = isna(values)



        new_values = np.asarray(values.astype(object))

        new_values[mask] = na_rep

        return new_values



    else:

        mask = isna(values)

        itemsize = writers.word_len(na_rep)



        if values.dtype != _dtype_obj and not quoting and itemsize:

            values = values.astype(str)

            if values.dtype.itemsize / np.dtype("U1").itemsize < itemsize:

                                        

                values = values.astype(f"<U{itemsize}")

        else:

            values = np.array(values, dtype="object")



        values[mask] = na_rep

        values = values.astype(object, copy=False)

        return values

