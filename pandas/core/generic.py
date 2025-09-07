                                           

from __future__ import annotations



import collections

from copy import deepcopy

import datetime as dt

from functools import partial

from json import loads

import operator

import pickle

import re

import sys

from typing import (

    TYPE_CHECKING,

    Any,

    ClassVar,

    Concatenate,

    Literal,

    NoReturn,

    Self,

    cast,

    final,

    overload,

)

import warnings



import numpy as np



from pandas._config import config



from pandas._libs import lib

from pandas._libs.lib import is_range_indexer

from pandas._libs.tslibs import (

    Period,

    Timestamp,

    to_offset,

)

from pandas._typing import (

    AlignJoin,

    AnyArrayLike,

    ArrayLike,

    Axes,

    Axis,

    AxisInt,

    CompressionOptions,

    DtypeArg,

    DtypeBackend,

    DtypeObj,

    FilePath,

    FillnaOptions,

    FloatFormatType,

    FormattersType,

    Frequency,

    IgnoreRaise,

    IndexKeyFunc,

    IndexLabel,

    InterpolateOptions,

    IntervalClosedType,

    JSONSerializable,

    Level,

    ListLike,

    Manager,

    NaPosition,

    NDFrameT,

    OpenFileErrors,

    RandomState,

    ReindexMethod,

    Renamer,

    Scalar,

    SequenceNotStr,

    SortKind,

    StorageOptions,

    Suffixes,

    T,

    TimeAmbiguous,

    TimedeltaConvertibleTypes,

    TimeNonexistent,

    TimestampConvertibleTypes,

    TimeUnit,

    ValueKeyFunc,

    WriteBuffer,

    WriteExcelBuffer,

    npt,

)

from pandas.compat import PYPY

from pandas.compat._constants import REF_COUNT

from pandas.compat._optional import import_optional_dependency

from pandas.compat.numpy import function as nv

from pandas.errors import (

    AbstractMethodError,

    ChainedAssignmentError,

    InvalidIndexError,

    Pandas4Warning,

)

from pandas.errors.cow import _chained_assignment_method_msg

from pandas.util._decorators import (

    deprecate_kwarg,

    doc,

)

from pandas.util._exceptions import find_stack_level

from pandas.util._validators import (

    check_dtype_backend,

    validate_ascending,

    validate_bool_kwarg,

    validate_inclusive,

)



from pandas.core.dtypes.astype import astype_is_view

from pandas.core.dtypes.common import (

    ensure_object,

    ensure_platform_int,

    ensure_str,

    is_bool,

    is_bool_dtype,

    is_dict_like,

    is_extension_array_dtype,

    is_list_like,

    is_number,

    is_numeric_dtype,

    is_re_compilable,

    is_scalar,

    pandas_dtype,

)

from pandas.core.dtypes.dtypes import (

    DatetimeTZDtype,

    ExtensionDtype,

    PeriodDtype,

)

from pandas.core.dtypes.generic import (

    ABCDataFrame,

    ABCSeries,

)

from pandas.core.dtypes.inference import (

    is_hashable,

    is_nested_list_like,

)

from pandas.core.dtypes.missing import (

    isna,

    notna,

)



from pandas.core import (

    algorithms as algos,

    arraylike,

    common,

    indexing,

    missing,

    nanops,

    sample,

)

from pandas.core.array_algos.replace import should_use_regex

from pandas.core.arrays import ExtensionArray

from pandas.core.base import PandasObject

from pandas.core.construction import extract_array

from pandas.core.flags import Flags

from pandas.core.indexes.api import (

    DatetimeIndex,

    Index,

    MultiIndex,

    PeriodIndex,

    default_index,

    ensure_index,

)

from pandas.core.internals import BlockManager

from pandas.core.methods.describe import describe_ndframe

from pandas.core.missing import (

    clean_fill_method,

    clean_reindex_fill_method,

    find_valid_index,

)

from pandas.core.reshape.concat import concat

from pandas.core.shared_docs import _shared_docs

from pandas.core.sorting import get_indexer_indexer

from pandas.core.window import (

    Expanding,

    ExponentialMovingWindow,

    Rolling,

    Window,

)



from pandas.io.formats.format import (

    DataFrameFormatter,

    DataFrameRenderer,

)

from pandas.io.formats.printing import pprint_thing



if TYPE_CHECKING:

    from collections.abc import Callable

    from collections.abc import (

        Hashable,

        Iterator,

        Mapping,

        Sequence,

    )



    from pandas._libs.tslibs import BaseOffset

    from pandas._typing import P



    from pandas import (

        DataFrame,

        ExcelWriter,

        HDFStore,

        Series,

    )

    from pandas.core.indexers.objects import BaseIndexer

    from pandas.core.resample import Resampler



import textwrap



                                                                            

               

_shared_docs = {**_shared_docs}

_shared_doc_kwargs = {

    "axes": "keywords for axes",

    "klass": "Series/DataFrame",

    "axes_single_arg": "{0 or 'index'} for Series, {0 or 'index', 1 or 'columns'} for DataFrame",              

    "inplace": """
    inplace : bool, default False
        If True, performs operation inplace and returns None.""",

    "optional_by": """
        by : str or list of str
            Name or list of names to sort by""",

}





class NDFrame(PandasObject, indexing.IndexingMixin):

    



    _internal_names: list[str] = [

        "_mgr",

        "_cache",

        "_name",

        "_metadata",

        "_flags",

    ]

    _internal_names_set: set[str] = set(_internal_names)

    _accessors: set[str] = set()

    _hidden_attrs: frozenset[str] = frozenset([])

    _metadata: list[str] = []

    _mgr: Manager

    _attrs: dict[Hashable, Any]

    _typ: str



                                                                            

                  



    def __init__(self, data: Manager) -> None:

        object.__setattr__(self, "_mgr", data)

        object.__setattr__(self, "_attrs", {})

        object.__setattr__(self, "_flags", Flags(self, allows_duplicate_labels=True))



    @final

    @classmethod

    def _init_mgr(

        cls,

        mgr: Manager,

        axes: dict[Literal["index", "columns"], Axes | None],

        dtype: DtypeObj | None = None,

        copy: bool = False,

    ) -> Manager:

        

        for a, axe in axes.items():

            if axe is not None:

                axe = ensure_index(axe)

                bm_axis = cls._get_block_manager_axis(a)

                mgr = mgr.reindex_axis(axe, axis=bm_axis)



                                             

        if copy:

            mgr = mgr.copy()

        if dtype is not None:

                                            

            if (

                isinstance(mgr, BlockManager)

                and len(mgr.blocks) == 1

                and mgr.blocks[0].values.dtype == dtype

            ):

                pass

            else:

                mgr = mgr.astype(dtype=dtype)

        return mgr



    @final

    @classmethod

    def _from_mgr(cls, mgr: Manager, axes: list[Index]) -> Self:

        

        obj = cls.__new__(cls)

        NDFrame.__init__(obj, mgr)

        return obj



                                                                            

                     



    @property

    def attrs(self) -> dict[Hashable, Any]:

        

        return self._attrs



    @attrs.setter

    def attrs(self, value: Mapping[Hashable, Any]) -> None:

        self._attrs = dict(value)



    @final

    @property

    def flags(self) -> Flags:

        

        return self._flags



    @final

    def set_flags(

        self,

        *,

        copy: bool | lib.NoDefault = lib.no_default,

        allows_duplicate_labels: bool | None = None,

    ) -> Self:

        

        self._check_copy_deprecation(copy)

        df = self.copy(deep=False)

        if allows_duplicate_labels is not None:

            df.flags["allows_duplicate_labels"] = allows_duplicate_labels

        return df



    @final

    @classmethod

    def _validate_dtype(cls, dtype) -> DtypeObj | None:

        

        if dtype is not None:

            dtype = pandas_dtype(dtype)



                              

            if dtype.kind == "V":

                raise NotImplementedError(

                    "compound dtypes are not implemented "

                    f"in the {cls.__name__} constructor"

                )



        return dtype



                                                                            

                  



                                                                                   

    @property

    def _constructor(self) -> Callable[..., Self]:                          

        

        raise AbstractMethodError(self)



                                                                            

          

    _AXIS_ORDERS: list[Literal["index", "columns"]]

    _AXIS_TO_AXIS_NUMBER: dict[Axis, AxisInt] = {0: 0, "index": 0, "rows": 0}

    _info_axis_number: int

    _info_axis_name: Literal["index", "columns"]

    _AXIS_LEN: int



    @final

    def _construct_axes_dict(

        self, axes: Sequence[Axis] | None = None, **kwargs: AxisInt

    ) -> dict:

        

        d = {a: self._get_axis(a) for a in (axes or self._AXIS_ORDERS)}

                                                                                 

                                                                                   

        d.update(kwargs)                          

        return d



    @final

    @classmethod

    def _get_axis_number(cls, axis: Axis) -> AxisInt:

        try:

            return cls._AXIS_TO_AXIS_NUMBER[axis]

        except KeyError as err:

            raise ValueError(

                f"No axis named {axis} for object type {cls.__name__}"

            ) from err



    @final

    @classmethod

    def _get_axis_name(cls, axis: Axis) -> Literal["index", "columns"]:

        axis_number = cls._get_axis_number(axis)

        return cls._AXIS_ORDERS[axis_number]



    @final

    def _get_axis(self, axis: Axis) -> Index:

        axis_number = self._get_axis_number(axis)

        assert axis_number in {0, 1}

        return self.index if axis_number == 0 else self.columns



    @final

    @classmethod

    def _get_block_manager_axis(cls, axis: Axis) -> AxisInt:

        

        axis = cls._get_axis_number(axis)

        ndim = cls._AXIS_LEN

        if ndim == 2:

                            

            return 1 - axis

        return axis



    @final

    def _get_axis_resolvers(self, axis: str) -> dict[str, Series | MultiIndex]:

                          

        axis_index = getattr(self, axis)

        d = {}

        prefix = axis[0]



        for i, name in enumerate(axis_index.names):

            if name is not None:

                key = level = name

            else:

                                                                    

                                                                            

                             

                key = f"{prefix}level_{i}"

                level = i



            level_values = axis_index.get_level_values(level)

            s = level_values.to_series()

            s.index = axis_index

            d[key] = s



                                                  

        if isinstance(axis_index, MultiIndex):

            dindex = axis_index

        else:

            dindex = axis_index.to_series()



        d[axis] = dindex

        return d



    @final

    def _get_index_resolvers(self) -> dict[Hashable, Series | MultiIndex]:

        from pandas.core.computation.parsing import clean_column_name



        d: dict[str, Series | MultiIndex] = {}

        for axis_name in self._AXIS_ORDERS:

            d.update(self._get_axis_resolvers(axis_name))



        return {clean_column_name(k): v for k, v in d.items() if not isinstance(k, int)}



    @final

    def _get_cleaned_column_resolvers(self) -> dict[Hashable, Series]:

        

        from pandas.core.computation.parsing import clean_column_name

        from pandas.core.series import Series



        if isinstance(self, ABCSeries):

            return {clean_column_name(self.name): self}



        dtypes = self.dtypes

        return {

            clean_column_name(k): Series(

                v, copy=False, index=self.index, name=k, dtype=dtype

            ).__finalize__(self)

            for k, v, dtype in zip(self.columns, self._iter_column_arrays(), dtypes)

        }



    @final

    @property

    def _info_axis(self) -> Index:

        return getattr(self, self._info_axis_name)



    @property

    def shape(self) -> tuple[int, ...]:

        

        return tuple(len(self._get_axis(a)) for a in self._AXIS_ORDERS)



    @property

    def axes(self) -> list[Index]:

        

                                                                  

                                               

        return [self._get_axis(a) for a in self._AXIS_ORDERS]



    @final

    @property

    def ndim(self) -> int:

        

        return self._mgr.ndim



    @final

    @property

    def size(self) -> int:

        



        return int(np.prod(self.shape))



    def set_axis(

        self,

        labels,

        *,

        axis: Axis = 0,

        copy: bool | lib.NoDefault = lib.no_default,

    ) -> Self:

        

        self._check_copy_deprecation(copy)

        return self._set_axis_nocheck(labels, axis, inplace=False)



    @overload

    def _set_axis_nocheck(

        self, labels, axis: Axis, inplace: Literal[False]

    ) -> Self: ...



    @overload

    def _set_axis_nocheck(self, labels, axis: Axis, inplace: Literal[True]) -> None: ...



    @overload

    def _set_axis_nocheck(self, labels, axis: Axis, inplace: bool) -> Self | None: ...



    @final

    def _set_axis_nocheck(self, labels, axis: Axis, inplace: bool) -> Self | None:

        if inplace:

            setattr(self, self._get_axis_name(axis), labels)

            return None

        obj = self.copy(deep=False)

        setattr(obj, obj._get_axis_name(axis), labels)

        return obj



    @final

    def _set_axis(self, axis: AxisInt, labels: AnyArrayLike | list) -> None:

        

        labels = ensure_index(labels)

        self._mgr.set_axis(axis, labels)



    @final

    @doc(klass=_shared_doc_kwargs["klass"])

    def droplevel(self, level: IndexLabel, axis: Axis = 0) -> Self:

        

        labels = self._get_axis(axis)

        new_labels = labels.droplevel(level)

        return self.set_axis(new_labels, axis=axis)



    def pop(self, item: Hashable) -> Series | Any:

        result = self[item]

        del self[item]



        return result



    @final

    def squeeze(self, axis: Axis | None = None) -> Scalar | Series | DataFrame:

        

        axes = range(self._AXIS_LEN) if axis is None else (self._get_axis_number(axis),)

        result = self.iloc[

            tuple(

                0 if i in axes and len(a) == 1 else slice(None)

                for i, a in enumerate(self.axes)

            )

        ]

        if isinstance(result, NDFrame):

            result = result.__finalize__(self, method="squeeze")

        return result



                                                                            

            



    @overload

    def _rename(

        self,

        mapper: Renamer | None = ...,

        *,

        index: Renamer | None = ...,

        columns: Renamer | None = ...,

        axis: Axis | None = ...,

        inplace: Literal[False] = ...,

        level: Level | None = ...,

        errors: str = ...,

    ) -> Self: ...



    @overload

    def _rename(

        self,

        mapper: Renamer | None = ...,

        *,

        index: Renamer | None = ...,

        columns: Renamer | None = ...,

        axis: Axis | None = ...,

        inplace: Literal[True],

        level: Level | None = ...,

        errors: str = ...,

    ) -> None: ...



    @overload

    def _rename(

        self,

        mapper: Renamer | None = ...,

        *,

        index: Renamer | None = ...,

        columns: Renamer | None = ...,

        axis: Axis | None = ...,

        inplace: bool,

        level: Level | None = ...,

        errors: str = ...,

    ) -> Self | None: ...



    @final

    def _rename(

        self,

        mapper: Renamer | None = None,

        *,

        index: Renamer | None = None,

        columns: Renamer | None = None,

        axis: Axis | None = None,

        inplace: bool = False,

        level: Level | None = None,

        errors: str = "ignore",

    ) -> Self | None:

                                                      



        if mapper is None and index is None and columns is None:

            raise TypeError("must pass an index to rename")



        if index is not None or columns is not None:

            if axis is not None:

                raise TypeError(

                    "Cannot specify both 'axis' and any of 'index' or 'columns'"

                )

            if mapper is not None:

                raise TypeError(

                    "Cannot specify both 'mapper' and any of 'index' or 'columns'"

                )

        else:

                                     

            if axis and self._get_axis_number(axis) == 1:

                columns = mapper

            else:

                index = mapper



        self._check_inplace_and_allows_duplicate_labels(inplace)

        result = self if inplace else self.copy(deep=False)



        for axis_no, replacements in enumerate((index, columns)):

            if replacements is None:

                continue



            ax = self._get_axis(axis_no)

            f = common.get_rename_function(replacements)



            if level is not None:

                level = ax._get_level_number(level)



                      

            if not callable(replacements):

                if ax._is_multi and level is not None:

                    indexer = ax.get_level_values(level).get_indexer_for(replacements)

                else:

                    indexer = ax.get_indexer_for(replacements)



                if errors == "raise" and len(indexer[indexer == -1]):

                    missing_labels = [

                        label

                        for index, label in enumerate(replacements)

                        if indexer[index] == -1

                    ]

                    raise KeyError(f"{missing_labels} not found in axis")



            new_index = ax._transform_index(f, level=level)

            result._set_axis_nocheck(new_index, axis=axis_no, inplace=True)



        if inplace:

            self._update_inplace(result)

            return None

        else:

            return result.__finalize__(self, method="rename")



    @overload

    def rename_axis(

        self,

        mapper: IndexLabel | lib.NoDefault = ...,

        *,

        index=...,

        columns=...,

        axis: Axis = ...,

        copy: bool | lib.NoDefault = lib.no_default,

        inplace: Literal[False] = ...,

    ) -> Self: ...



    @overload

    def rename_axis(

        self,

        mapper: IndexLabel | lib.NoDefault = ...,

        *,

        index=...,

        columns=...,

        axis: Axis = ...,

        copy: bool | lib.NoDefault = lib.no_default,

        inplace: Literal[True],

    ) -> None: ...



    @overload

    def rename_axis(

        self,

        mapper: IndexLabel | lib.NoDefault = ...,

        *,

        index=...,

        columns=...,

        axis: Axis = ...,

        copy: bool | lib.NoDefault = lib.no_default,

        inplace: bool = ...,

    ) -> Self | None: ...



    def rename_axis(

        self,

        mapper: IndexLabel | lib.NoDefault = lib.no_default,

        *,

        index=lib.no_default,

        columns=lib.no_default,

        axis: Axis = 0,

        copy: bool | lib.NoDefault = lib.no_default,

        inplace: bool = False,

    ) -> Self | None:

        

        self._check_copy_deprecation(copy)

        axes = {"index": index, "columns": columns}



        if axis is not None:

            axis = self._get_axis_number(axis)



        inplace = validate_bool_kwarg(inplace, "inplace")



        if mapper is not lib.no_default:

                                                    

            non_mapper = is_scalar(mapper) or (

                is_list_like(mapper) and not is_dict_like(mapper)

            )

            if non_mapper:

                return self._set_axis_name(mapper, axis=axis, inplace=inplace)

            else:

                raise ValueError("Use `.rename` to alter labels with a mapper.")

        else:

                                                                

                          

            result = self if inplace else self.copy(deep=False)



            for axis in range(self._AXIS_LEN):

                v = axes.get(self._get_axis_name(axis))

                if v is lib.no_default:

                    continue

                non_mapper = is_scalar(v) or (is_list_like(v) and not is_dict_like(v))

                if non_mapper:

                    newnames = v

                else:

                    f = common.get_rename_function(v)

                    curnames = self._get_axis(axis).names

                    newnames = [f(name) for name in curnames]

                result._set_axis_name(newnames, axis=axis, inplace=True)

            if not inplace:

                return result

            return None



    @overload

    def _set_axis_name(

        self, name, axis: Axis = ..., *, inplace: Literal[False] = ...

    ) -> Self: ...



    @overload

    def _set_axis_name(

        self, name, axis: Axis = ..., *, inplace: Literal[True]

    ) -> None: ...



    @overload

    def _set_axis_name(

        self, name, axis: Axis = ..., *, inplace: bool

    ) -> Self | None: ...



    @final

    def _set_axis_name(

        self, name, axis: Axis = 0, *, inplace: bool = False

    ) -> Self | None:

        

        axis = self._get_axis_number(axis)

        idx = self._get_axis(axis).set_names(name)



        inplace = validate_bool_kwarg(inplace, "inplace")

        renamed = self if inplace else self.copy(deep=False)

        if axis == 0:

            renamed.index = idx

        else:

            renamed.columns = idx



        if not inplace:

            return renamed

        return None



                                                                            

                        



    @final

    def _indexed_same(self, other) -> bool:

        return all(

            self._get_axis(a).equals(other._get_axis(a)) for a in self._AXIS_ORDERS

        )



    @final

    def equals(self, other: object) -> bool:

        

        if not (isinstance(other, type(self)) or isinstance(self, type(other))):

            return False

        other = cast(NDFrame, other)

        return self._mgr.equals(other._mgr)



                                                                               

                   



    @final

    def __neg__(self) -> Self:

        def blk_func(values: ArrayLike):

            if is_bool_dtype(values.dtype):

                                                                         

                                                                

                                                                  

                return operator.inv(values)                          

            else:

                                                                         

                                                                

                                                          

                return operator.neg(values)                          



        new_data = self._mgr.apply(blk_func)

        res = self._constructor_from_mgr(new_data, axes=new_data.axes)

        return res.__finalize__(self, method="__neg__")



    @final

    def __pos__(self) -> Self:

        def blk_func(values: ArrayLike):

            if is_bool_dtype(values.dtype):

                return values.copy()

            else:

                                                                         

                                                                

                                                          

                return operator.pos(values)                          



        new_data = self._mgr.apply(blk_func)

        res = self._constructor_from_mgr(new_data, axes=new_data.axes)

        return res.__finalize__(self, method="__pos__")



    @final

    def __invert__(self) -> Self:

        if not self.size:

                                  

            return self.copy(deep=False)



        new_data = self._mgr.apply(operator.invert)

        res = self._constructor_from_mgr(new_data, axes=new_data.axes)

        return res.__finalize__(self, method="__invert__")



    @final

    def __bool__(self) -> NoReturn:

        raise ValueError(

            f"The truth value of a {type(self).__name__} is ambiguous. "

            "Use a.empty, a.bool(), a.item(), a.any() or a.all()."

        )



    @final

    def abs(self) -> Self:

        

        res_mgr = self._mgr.apply(np.abs)

        return self._constructor_from_mgr(res_mgr, axes=res_mgr.axes).__finalize__(

            self, name="abs"

        )



    @final

    def __abs__(self) -> Self:

        return self.abs()



    @final

    def __round__(self, decimals: int = 0) -> Self:

        return self.round(decimals).__finalize__(self, method="__round__")



                                                                               

                                        

     

                                                                         

                                                                       

                                                                             

                                                                             



    @final

    def _is_level_reference(self, key: Level, axis: Axis = 0) -> bool:

        

        axis_int = self._get_axis_number(axis)



        return (

            key is not None

            and is_hashable(key)

            and key in self.axes[axis_int].names

            and not self._is_label_reference(key, axis=axis_int)

        )



    @final

    def _is_label_reference(self, key: Level, axis: Axis = 0) -> bool:

        

        axis_int = self._get_axis_number(axis)

        other_axes = (ax for ax in range(self._AXIS_LEN) if ax != axis_int)



        return is_hashable(key) and any(key in self.axes[ax] for ax in other_axes)



    @final

    def _is_label_or_level_reference(self, key: Level, axis: AxisInt = 0) -> bool:

        

        return self._is_level_reference(key, axis=axis) or self._is_label_reference(

            key, axis=axis

        )



    @final

    def _check_label_or_level_ambiguity(self, key: Level, axis: Axis = 0) -> None:

        



        axis_int = self._get_axis_number(axis)

        other_axes = (ax for ax in range(self._AXIS_LEN) if ax != axis_int)



        if (

            key is not None

            and is_hashable(key)

            and key in self.axes[axis_int].names

            and any(key in self.axes[ax] for ax in other_axes)

        ):

                                                          

            level_article, level_type = (

                ("an", "index") if axis_int == 0 else ("a", "column")

            )



            label_article, label_type = (

                ("a", "column") if axis_int == 0 else ("an", "index")

            )



            msg = (

                f"'{key}' is both {level_article} {level_type} level and "

                f"{label_article} {label_type} label, which is ambiguous."

            )

            raise ValueError(msg)



    @final

    def _get_label_or_level_values(self, key: Level, axis: AxisInt = 0) -> ArrayLike:

        

        axis = self._get_axis_number(axis)

        first_other_axes = next(

            (ax for ax in range(self._AXIS_LEN) if ax != axis), None

        )



        if self._is_label_reference(key, axis=axis):

            self._check_label_or_level_ambiguity(key, axis=axis)

            if first_other_axes is None:

                raise ValueError("axis matched all axes")

            values = self.xs(key, axis=first_other_axes)._values

        elif self._is_level_reference(key, axis=axis):

            values = self.axes[axis].get_level_values(key)._values

        else:

            raise KeyError(key)



                              

        if values.ndim > 1:

            if first_other_axes is not None and isinstance(

                self._get_axis(first_other_axes), MultiIndex

            ):

                multi_message = (

                    "\n"

                    "For a multi-index, the label must be a "

                    "tuple with elements corresponding to each level."

                )

            else:

                multi_message = ""



            label_axis_name = "column" if axis == 0 else "index"

            raise ValueError(

                f"The {label_axis_name} label '{key}' is not unique.{multi_message}"

            )



        return values



    @final

    def _drop_labels_or_levels(self, keys, axis: AxisInt = 0):

        

        axis = self._get_axis_number(axis)



                       

        keys = common.maybe_make_list(keys)

        invalid_keys = [

            k for k in keys if not self._is_label_or_level_reference(k, axis=axis)

        ]



        if invalid_keys:

            raise ValueError(

                "The following keys are not valid labels or "

                f"levels for axis {axis}: {invalid_keys}"

            )



                                           

        levels_to_drop = [k for k in keys if self._is_level_reference(k, axis=axis)]



        labels_to_drop = [k for k in keys if not self._is_level_reference(k, axis=axis)]



                                                                     

                                                               

                                                                           

        dropped = self.copy(deep=False)



        if axis == 0:

                                          

            if levels_to_drop:

                dropped.reset_index(levels_to_drop, drop=True, inplace=True)



                                            

            if labels_to_drop:

                dropped.drop(labels_to_drop, axis=1, inplace=True)

        else:

                                           

            if levels_to_drop:

                if isinstance(dropped.columns, MultiIndex):

                                                                   

                    dropped.columns = dropped.columns.droplevel(levels_to_drop)

                else:

                                                                    

                                  

                    dropped.columns = default_index(dropped.columns.size)



                                          

            if labels_to_drop:

                dropped.drop(labels_to_drop, axis=0, inplace=True)



        return dropped



                                                                            

               



                                                                           

                                                                              

                                                             

    __hash__: ClassVar[None]                            



    def __iter__(self) -> Iterator:

        

        return iter(self._info_axis)



                                              

    def keys(self) -> Index:

        

        return self._info_axis



    def items(self):

        

        for h in self._info_axis:

            yield h, self[h]



    def __len__(self) -> int:

        

        return len(self._info_axis)



    @final

    def __contains__(self, key) -> bool:

        

        return key in self._info_axis



    @property

    def empty(self) -> bool:

        

        return any(len(self._get_axis(a)) == 0 for a in self._AXIS_ORDERS)



                                                                            

                     



                                       

                                                                      

    __array_priority__: int = 1000



    def __array__(

        self, dtype: npt.DTypeLike | None = None, copy: bool | None = None

    ) -> np.ndarray:

        if copy is False and not self._mgr.is_single_block and not self.empty:

                                                                                

                                                                      

            raise ValueError(

                "Unable to avoid copy while creating an array as requested."

            )

        values = self._values

        if copy is None:

                                                                   

            arr = np.asarray(values, dtype=dtype)

        else:

            arr = np.array(values, dtype=dtype, copy=copy)



        if (

            copy is not True

            and astype_is_view(values.dtype, arr.dtype)

            and self._mgr.is_single_block

        ):

                                                                  

            if astype_is_view(self.dtypes.iloc[0], values.dtype) and astype_is_view(

                values.dtype, arr.dtype

            ):

                arr = arr.view()

                arr.flags.writeable = False

        return arr



    @final

    def __array_ufunc__(

        self, ufunc: np.ufunc, method: str, *inputs: Any, **kwargs: Any

    ):

        return arraylike.array_ufunc(self, ufunc, method, *inputs, **kwargs)



                                                                            

                  



    @final

    def __getstate__(self) -> dict[str, Any]:

        meta = {k: getattr(self, k, None) for k in self._metadata}

        return {

            "_mgr": self._mgr,

            "_typ": self._typ,

            "_metadata": self._metadata,

            "attrs": self.attrs,

            "_flags": {k: self.flags[k] for k in self.flags._keys},

            **meta,

        }



    @final

    def __setstate__(self, state) -> None:

        if isinstance(state, BlockManager):

            self._mgr = state

        elif isinstance(state, dict):

            if "_data" in state and "_mgr" not in state:

                                          

                state["_mgr"] = state.pop("_data")

            typ = state.get("_typ")

            if typ is not None:

                attrs = state.get("_attrs", {})

                if attrs is None:                                                     

                    attrs = {}

                object.__setattr__(self, "_attrs", attrs)

                flags = state.get("_flags", {"allows_duplicate_labels": True})

                object.__setattr__(self, "_flags", Flags(self, **flags))



                                                    

                                                 

                                                        

                         

                meta = set(self._internal_names + self._metadata)

                for k in meta:

                    if k in state and k != "_flags":

                        v = state[k]

                        object.__setattr__(self, k, v)



                for k, v in state.items():

                    if k not in meta:

                        object.__setattr__(self, k, v)



            else:

                raise NotImplementedError("Pre-0.12 pickles are no longer supported")

        elif len(state) == 2:

            raise NotImplementedError("Pre-0.12 pickles are no longer supported")



                                                                            

                       



    def __repr__(self) -> str:

                                                              

                                                                 

        prepr = f"[{','.join(map(pprint_thing, self))}]"

        return f"{type(self).__name__}({prepr})"



    @final

    def _repr_latex_(self):

        

        if config.get_option("styler.render.repr") == "latex":

            return self.to_latex()

        else:

            return None



    @final

    def _repr_data_resource_(self):

        

        if config.get_option("display.html.table_schema"):

            data = self.head(config.get_option("display.max_rows"))



            as_json = data.to_json(orient="table")

            as_json = cast(str, as_json)

            return loads(as_json, object_pairs_hook=collections.OrderedDict)



                                                                            

                 



    @final

    @doc(

        klass="object",

        storage_options=_shared_docs["storage_options"],

        storage_options_versionadded="1.2.0",

        encoding_parameter="",

        verbose_parameter="",

        extra_parameters=textwrap.dedent(

            """\
        engine_kwargs : dict, optional
            Arbitrary keyword arguments passed to excel engine.
        """

        ),

    )

    def to_excel(

        self,

        excel_writer: FilePath | WriteExcelBuffer | ExcelWriter,

        *,

        sheet_name: str = "Sheet1",

        na_rep: str = "",

        float_format: str | None = None,

        columns: Sequence[Hashable] | None = None,

        header: Sequence[Hashable] | bool = True,

        index: bool = True,

        index_label: IndexLabel | None = None,

        startrow: int = 0,

        startcol: int = 0,

        engine: Literal["openpyxl", "xlsxwriter"] | None = None,

        merge_cells: bool = True,

        inf_rep: str = "inf",

        freeze_panes: tuple[int, int] | None = None,

        storage_options: StorageOptions | None = None,

        engine_kwargs: dict[str, Any] | None = None,

    ) -> None:

        

        if engine_kwargs is None:

            engine_kwargs = {}



        df = self if isinstance(self, ABCDataFrame) else self.to_frame()



        from pandas.io.formats.excel import ExcelFormatter



        formatter = ExcelFormatter(

            df,

            na_rep=na_rep,

            cols=columns,

            header=header,

            float_format=float_format,

            index=index,

            index_label=index_label,

            merge_cells=merge_cells,

            inf_rep=inf_rep,

        )

        formatter.write(

            excel_writer,

            sheet_name=sheet_name,

            startrow=startrow,

            startcol=startcol,

            freeze_panes=freeze_panes,

            engine=engine,

            storage_options=storage_options,

            engine_kwargs=engine_kwargs,

        )



    @final

    @doc(

        storage_options=_shared_docs["storage_options"],

        compression_options=_shared_docs["compression_options"] % "path_or_buf",

    )

    def to_json(

        self,

        path_or_buf: FilePath | WriteBuffer[bytes] | WriteBuffer[str] | None = None,

        *,

        orient: Literal["split", "records", "index", "table", "columns", "values"]

        | None = None,

        date_format: str | None = None,

        double_precision: int = 10,

        force_ascii: bool = True,

        date_unit: TimeUnit = "ms",

        default_handler: Callable[[Any], JSONSerializable] | None = None,

        lines: bool = False,

        compression: CompressionOptions = "infer",

        index: bool | None = None,

        indent: int | None = None,

        storage_options: StorageOptions | None = None,

        mode: Literal["a", "w"] = "w",

    ) -> str | None:

        

        from pandas.io import json



        if date_format is None and orient == "table":

            date_format = "iso"

        elif date_format is None:

            date_format = "epoch"

            dtypes = self.dtypes if self.ndim == 2 else [self.dtype]

            if any(lib.is_np_dtype(dtype, "mM") for dtype in dtypes):

                warnings.warn(

                    "The default 'epoch' date format is deprecated and will be removed "

                    "in a future version, please use 'iso' date format instead.",

                    Pandas4Warning,

                    stacklevel=find_stack_level(),

                )

        elif date_format == "epoch":

                      

            warnings.warn(

                "'epoch' date format is deprecated and will be removed in a future "

                "version, please use 'iso' date format instead.",

                Pandas4Warning,

                stacklevel=find_stack_level(),

            )



        config.is_nonnegative_int(indent)

        indent = indent or 0



        return json.to_json(

            path_or_buf=path_or_buf,

            obj=self,

            orient=orient,

            date_format=date_format,

            double_precision=double_precision,

            force_ascii=force_ascii,

            date_unit=date_unit,

            default_handler=default_handler,

            lines=lines,

            compression=compression,

            index=index,

            indent=indent,

            storage_options=storage_options,

            mode=mode,

        )



    @final

    def to_hdf(

        self,

        path_or_buf: FilePath | HDFStore,

        *,

        key: str,

        mode: Literal["a", "w", "r+"] = "a",

        complevel: int | None = None,

        complib: Literal["zlib", "lzo", "bzip2", "blosc"] | None = None,

        append: bool = False,

        format: Literal["fixed", "table"] | None = None,

        index: bool = True,

        min_itemsize: int | dict[str, int] | None = None,

        nan_rep=None,

        dropna: bool | None = None,

        data_columns: Literal[True] | list[str] | None = None,

        errors: OpenFileErrors = "strict",

        encoding: str = "UTF-8",

    ) -> None:

        

        from pandas.io import pytables



                                                                          

                                               

        pytables.to_hdf(

            path_or_buf,

            key,

            self,                          

            mode=mode,

            complevel=complevel,

            complib=complib,

            append=append,

            format=format,

            index=index,

            min_itemsize=min_itemsize,

            nan_rep=nan_rep,

            dropna=dropna,

            data_columns=data_columns,

            errors=errors,

            encoding=encoding,

        )



    @final

    def to_sql(

        self,

        name: str,

        con,

        *,

        schema: str | None = None,

        if_exists: Literal["fail", "replace", "append", "delete_rows"] = "fail",

        index: bool = True,

        index_label: IndexLabel | None = None,

        chunksize: int | None = None,

        dtype: DtypeArg | None = None,

        method: Literal["multi"] | Callable | None = None,

    ) -> int | None:

                      

        from pandas.io import sql



        return sql.to_sql(

            self,

            name,

            con,

            schema=schema,

            if_exists=if_exists,

            index=index,

            index_label=index_label,

            chunksize=chunksize,

            dtype=dtype,

            method=method,

        )



    @final

    @doc(

        storage_options=_shared_docs["storage_options"],

        compression_options=_shared_docs["compression_options"] % "path",

    )

    def to_pickle(

        self,

        path: FilePath | WriteBuffer[bytes],

        *,

        compression: CompressionOptions = "infer",

        protocol: int = pickle.HIGHEST_PROTOCOL,

        storage_options: StorageOptions | None = None,

    ) -> None:

        

        from pandas.io.pickle import to_pickle



        to_pickle(

            self,

            path,

            compression=compression,

            protocol=protocol,

            storage_options=storage_options,

        )



    @final

    def to_clipboard(

        self, *, excel: bool = True, sep: str | None = None, **kwargs

    ) -> None:

        

        from pandas.io import clipboards



        clipboards.to_clipboard(self, excel=excel, sep=sep, **kwargs)



    @final

    def to_xarray(self):

        

        xarray = import_optional_dependency("xarray")



        if self.ndim == 1:

            return xarray.DataArray.from_series(self)

        else:

            return xarray.Dataset.from_dataframe(self)



    @overload

    def to_latex(

        self,

        buf: None = ...,

        *,

        columns: Sequence[Hashable] | None = ...,

        header: bool | SequenceNotStr[str] = ...,

        index: bool = ...,

        na_rep: str = ...,

        formatters: FormattersType | None = ...,

        float_format: FloatFormatType | None = ...,

        sparsify: bool | None = ...,

        index_names: bool = ...,

        bold_rows: bool = ...,

        column_format: str | None = ...,

        longtable: bool | None = ...,

        escape: bool | None = ...,

        encoding: str | None = ...,

        decimal: str = ...,

        multicolumn: bool | None = ...,

        multicolumn_format: str | None = ...,

        multirow: bool | None = ...,

        caption: str | tuple[str, str] | None = ...,

        label: str | None = ...,

        position: str | None = ...,

    ) -> str: ...



    @overload

    def to_latex(

        self,

        buf: FilePath | WriteBuffer[str],

        *,

        columns: Sequence[Hashable] | None = ...,

        header: bool | SequenceNotStr[str] = ...,

        index: bool = ...,

        na_rep: str = ...,

        formatters: FormattersType | None = ...,

        float_format: FloatFormatType | None = ...,

        sparsify: bool | None = ...,

        index_names: bool = ...,

        bold_rows: bool = ...,

        column_format: str | None = ...,

        longtable: bool | None = ...,

        escape: bool | None = ...,

        encoding: str | None = ...,

        decimal: str = ...,

        multicolumn: bool | None = ...,

        multicolumn_format: str | None = ...,

        multirow: bool | None = ...,

        caption: str | tuple[str, str] | None = ...,

        label: str | None = ...,

        position: str | None = ...,

    ) -> None: ...



    @final

    def to_latex(

        self,

        buf: FilePath | WriteBuffer[str] | None = None,

        *,

        columns: Sequence[Hashable] | None = None,

        header: bool | SequenceNotStr[str] = True,

        index: bool = True,

        na_rep: str = "NaN",

        formatters: FormattersType | None = None,

        float_format: FloatFormatType | None = None,

        sparsify: bool | None = None,

        index_names: bool = True,

        bold_rows: bool = False,

        column_format: str | None = None,

        longtable: bool | None = None,

        escape: bool | None = None,

        encoding: str | None = None,

        decimal: str = ".",

        multicolumn: bool | None = None,

        multicolumn_format: str | None = None,

        multirow: bool | None = None,

        caption: str | tuple[str, str] | None = None,

        label: str | None = None,

        position: str | None = None,

    ) -> str | None:

        

                                             

        if self.ndim == 1:

            self = self.to_frame()

        if longtable is None:

            longtable = config.get_option("styler.latex.environment") == "longtable"

        if escape is None:

            escape = config.get_option("styler.format.escape") == "latex"

        if multicolumn is None:

            multicolumn = config.get_option("styler.sparse.columns")

        if multicolumn_format is None:

            multicolumn_format = config.get_option("styler.latex.multicol_align")

        if multirow is None:

            multirow = config.get_option("styler.sparse.index")



        if column_format is not None and not isinstance(column_format, str):

            raise ValueError("`column_format` must be str or unicode")

        length = len(self.columns) if columns is None else len(columns)

        if isinstance(header, (list, tuple)) and len(header) != length:

            raise ValueError(f"Writing {length} cols but got {len(header)} aliases")



                                                                                    

        base_format_ = {

            "na_rep": na_rep,

            "escape": "latex" if escape else None,

            "decimal": decimal,

        }

        index_format_: dict[str, Any] = {"axis": 0, **base_format_}

        column_format_: dict[str, Any] = {"axis": 1, **base_format_}



        if isinstance(float_format, str):

            float_format_: Callable | None = lambda x: float_format % x

        else:

            float_format_ = float_format



        def _wrap(x, alt_format_):

            if isinstance(x, (float, complex)) and float_format_ is not None:

                return float_format_(x)

            else:

                return alt_format_(x)



        formatters_: list | tuple | dict | Callable | None = None

        if isinstance(formatters, list):

            formatters_ = {

                c: partial(_wrap, alt_format_=formatters[i])

                for i, c in enumerate(self.columns)

            }

        elif isinstance(formatters, dict):

            index_formatter = formatters.pop("__index__", None)

            column_formatter = formatters.pop("__columns__", None)

            if index_formatter is not None:

                index_format_.update({"formatter": index_formatter})

            if column_formatter is not None:

                column_format_.update({"formatter": column_formatter})



            formatters_ = formatters

            float_columns = self.select_dtypes(include="float").columns

            for col in float_columns:

                if col not in formatters.keys():

                    formatters_.update({col: float_format_})

        elif formatters is None and float_format is not None:

            formatters_ = partial(_wrap, alt_format_=lambda v: v)

        format_index_ = [index_format_, column_format_]

        format_index_names_ = [index_format_, column_format_]



                                                               

        hide_: list[dict] = []

        relabel_index_: list[dict] = []

        if columns:

            hide_.append(

                {

                    "subset": [c for c in self.columns if c not in columns],

                    "axis": "columns",

                }

            )

        if header is False:

            hide_.append({"axis": "columns"})

        elif isinstance(header, (list, tuple)):

            relabel_index_.append({"labels": header, "axis": "columns"})

            format_index_ = [index_format_]                                



        if index is False:

            hide_.append({"axis": "index"})

        if index_names is False:

            hide_.append({"names": True, "axis": "index"})



        render_kwargs_ = {

            "hrules": True,

            "sparse_index": sparsify,

            "sparse_columns": sparsify,

            "environment": "longtable" if longtable else None,

            "multicol_align": multicolumn_format

            if multicolumn

            else f"naive-{multicolumn_format}",

            "multirow_align": "t" if multirow else "naive",

            "encoding": encoding,

            "caption": caption,

            "label": label,

            "position": position,

            "column_format": column_format,

            "clines": "skip-last;data"

            if (multirow and isinstance(self.index, MultiIndex))

            else None,

            "bold_rows": bold_rows,

        }



        return self._to_latex_via_styler(

            buf,

            hide=hide_,

            relabel_index=relabel_index_,

            format={"formatter": formatters_, **base_format_},

            format_index=format_index_,

            format_index_names=format_index_names_,

            render_kwargs=render_kwargs_,

        )



    @final

    def _to_latex_via_styler(

        self,

        buf=None,

        *,

        hide: dict | list[dict] | None = None,

        relabel_index: dict | list[dict] | None = None,

        format: dict | list[dict] | None = None,

        format_index: dict | list[dict] | None = None,

        format_index_names: dict | list[dict] | None = None,

        render_kwargs: dict | None = None,

    ):

        

        from pandas.io.formats.style import Styler



        self = cast("DataFrame", self)

        styler = Styler(self, uuid="")



        for kw_name in [

            "hide",

            "relabel_index",

            "format",

            "format_index",

            "format_index_names",

        ]:

            kw = vars()[kw_name]

            if isinstance(kw, dict):

                getattr(styler, kw_name)(**kw)

            elif isinstance(kw, list):

                for sub_kw in kw:

                    getattr(styler, kw_name)(**sub_kw)



                                                            

        render_kwargs = {} if render_kwargs is None else render_kwargs

        if render_kwargs.pop("bold_rows"):

            styler.map_index(lambda v: "textbf:--rwrap;")



        return styler.to_latex(buf=buf, **render_kwargs)



    @overload

    def to_csv(

        self,

        path_or_buf: None = ...,

        *,

        sep: str = ...,

        na_rep: str = ...,

        float_format: str | Callable | None = ...,

        columns: Sequence[Hashable] | None = ...,

        header: bool | list[str] = ...,

        index: bool = ...,

        index_label: IndexLabel | None = ...,

        mode: str = ...,

        encoding: str | None = ...,

        compression: CompressionOptions = ...,

        quoting: int | None = ...,

        quotechar: str = ...,

        lineterminator: str | None = ...,

        chunksize: int | None = ...,

        date_format: str | None = ...,

        doublequote: bool = ...,

        escapechar: str | None = ...,

        decimal: str = ...,

        errors: OpenFileErrors = ...,

        storage_options: StorageOptions = ...,

    ) -> str: ...



    @overload

    def to_csv(

        self,

        path_or_buf: FilePath | WriteBuffer[bytes] | WriteBuffer[str],

        *,

        sep: str = ...,

        na_rep: str = ...,

        float_format: str | Callable | None = ...,

        columns: Sequence[Hashable] | None = ...,

        header: bool | list[str] = ...,

        index: bool = ...,

        index_label: IndexLabel | None = ...,

        mode: str = ...,

        encoding: str | None = ...,

        compression: CompressionOptions = ...,

        quoting: int | None = ...,

        quotechar: str = ...,

        lineterminator: str | None = ...,

        chunksize: int | None = ...,

        date_format: str | None = ...,

        doublequote: bool = ...,

        escapechar: str | None = ...,

        decimal: str = ...,

        errors: OpenFileErrors = ...,

        storage_options: StorageOptions = ...,

    ) -> None: ...



    @final

    @doc(

        storage_options=_shared_docs["storage_options"],

        compression_options=_shared_docs["compression_options"] % "path_or_buf",

    )

    def to_csv(

        self,

        path_or_buf: FilePath | WriteBuffer[bytes] | WriteBuffer[str] | None = None,

        *,

        sep: str = ",",

        na_rep: str = "",

        float_format: str | Callable | None = None,

        columns: Sequence[Hashable] | None = None,

        header: bool | list[str] = True,

        index: bool = True,

        index_label: IndexLabel | None = None,

        mode: str = "w",

        encoding: str | None = None,

        compression: CompressionOptions = "infer",

        quoting: int | None = None,

        quotechar: str = '"',

        lineterminator: str | None = None,

        chunksize: int | None = None,

        date_format: str | None = None,

        doublequote: bool = True,

        escapechar: str | None = None,

        decimal: str = ".",

        errors: OpenFileErrors = "strict",

        storage_options: StorageOptions | None = None,

    ) -> str | None:

        

        df = self if isinstance(self, ABCDataFrame) else self.to_frame()



        formatter = DataFrameFormatter(

            frame=df,

            header=header,

            index=index,

            na_rep=na_rep,

            float_format=float_format,

            decimal=decimal,

        )



        return DataFrameRenderer(formatter).to_csv(

            path_or_buf,

            lineterminator=lineterminator,

            sep=sep,

            encoding=encoding,

            errors=errors,

            compression=compression,

            quoting=quoting,

            columns=columns,

            index_label=index_label,

            mode=mode,

            chunksize=chunksize,

            quotechar=quotechar,

            date_format=date_format,

            doublequote=doublequote,

            escapechar=escapechar,

            storage_options=storage_options,

        )



                                                                            

                      



    @final

    def take(self, indices, axis: Axis = 0, **kwargs) -> Self:

        



        nv.validate_take((), kwargs)



        if isinstance(indices, slice):

            raise TypeError(

                f"{type(self).__name__}.take requires a sequence of integers, "

                "not slice."

            )

        indices = np.asarray(indices, dtype=np.intp)

        if axis == 0 and indices.ndim == 1 and is_range_indexer(indices, len(self)):

            return self.copy(deep=False)



        new_data = self._mgr.take(

            indices,

            axis=self._get_block_manager_axis(axis),

            verify=True,

        )

        return self._constructor_from_mgr(new_data, axes=new_data.axes).__finalize__(

            self, method="take"

        )



    @final

    def xs(

        self,

        key: IndexLabel,

        axis: Axis = 0,

        level: IndexLabel | None = None,

        drop_level: bool = True,

    ) -> Self:

        

        axis = self._get_axis_number(axis)

        labels = self._get_axis(axis)



        if isinstance(key, list):

            raise TypeError("list keys are not supported in xs, pass a tuple instead")



        if level is not None:

            if not isinstance(labels, MultiIndex):

                raise TypeError("Index must be a MultiIndex")

            loc, new_ax = labels.get_loc_level(key, level=level, drop_level=drop_level)



                                             

            _indexer = [slice(None)] * self.ndim

            _indexer[axis] = loc

            indexer = tuple(_indexer)



            result = self.iloc[indexer]

            setattr(result, result._get_axis_name(axis), new_ax)

            return result



        if axis == 1:

            if drop_level:

                return self[key]

            index = self.columns

        else:

            index = self.index



        if isinstance(index, MultiIndex):

            loc, new_index = index._get_loc_level(key, level=0)

            if not drop_level:

                if lib.is_integer(loc):

                                                            

                    new_index = index[loc : loc + 1]

                else:

                    new_index = index[loc]

        else:

            loc = index.get_loc(key)



            if isinstance(loc, np.ndarray):

                if loc.dtype == np.bool_:

                    (inds,) = loc.nonzero()

                    return self.take(inds, axis=axis)

                else:

                    return self.take(loc, axis=axis)



            if not is_scalar(loc):

                new_index = index[loc]



        if is_scalar(loc) and axis == 0:

                                                   

            if self.ndim == 1:

                                                                      

                                                                            

                                               

                return self._values[loc]



            new_mgr = self._mgr.fast_xs(loc)



            result = self._constructor_sliced_from_mgr(new_mgr, axes=new_mgr.axes)

            result._name = self.index[loc]

            result = result.__finalize__(self)

        elif is_scalar(loc):

            result = self.iloc[:, slice(loc, loc + 1)]

        elif axis == 1:

            result = self.iloc[:, loc]

        else:

            result = self.iloc[loc]

            result.index = new_index



        return result



    def __getitem__(self, item):

        raise AbstractMethodError(self)



    @final

    def _getitem_slice(self, key: slice) -> Self:

        

                                                                         

                                                                   

        slobj = self.index._convert_slice_indexer(key, kind="getitem")

        if isinstance(slobj, np.ndarray):

                                          

            indexer = lib.maybe_indices_to_slice(slobj.astype(np.intp), len(self))

            if isinstance(indexer, np.ndarray):

                                                          

                return self.take(indexer, axis=0)

            slobj = indexer

        return self._slice(slobj)



    def _slice(self, slobj: slice, axis: AxisInt = 0) -> Self:

        

        assert isinstance(slobj, slice), type(slobj)

        axis = self._get_block_manager_axis(axis)

        new_mgr = self._mgr.get_slice(slobj, axis=axis)

        result = self._constructor_from_mgr(new_mgr, axes=new_mgr.axes)

        result = result.__finalize__(self)

        return result



    @final

    def __delitem__(self, key) -> None:

        

        deleted = False



        maybe_shortcut = False

        if self.ndim == 2 and isinstance(self.columns, MultiIndex):

            try:

                                                               

                                                

                maybe_shortcut = key not in self.columns._engine

            except TypeError:

                pass



        if maybe_shortcut:

                                                                        

                                 

            if not isinstance(key, tuple):

                key = (key,)

            for col in self.columns:

                if isinstance(col, tuple) and col[: len(key)] == key:

                    del self[col]

                    deleted = True

        if not deleted:

                                                                      

                                                                        

                        

            loc = self.axes[-1].get_loc(key)

            self._mgr = self._mgr.idelete(loc)



                                                                            

              



    @final

    def _check_inplace_and_allows_duplicate_labels(self, inplace: bool) -> None:

        if inplace and not self.flags.allows_duplicate_labels:

            raise ValueError(

                "Cannot specify 'inplace=True' when "

                "'self.flags.allows_duplicate_labels' is False."

            )



    @final

    def get(self, key, default=None):

        

        try:

            return self[key]

        except (KeyError, ValueError, IndexError):

            return default



    @staticmethod

    def _check_copy_deprecation(copy):

        if copy is not lib.no_default:

            warnings.warn(

                "The copy keyword is deprecated and will be removed in a future "

                "version. Copy-on-Write is active in pandas since 3.0 which utilizes "

                "a lazy copy mechanism that defers copies until necessary. Use "

                ".copy() to make an eager copy if necessary.",

                Pandas4Warning,

                stacklevel=find_stack_level(),

            )



                 

    @deprecate_kwarg(Pandas4Warning, "method", new_arg_name=None)

    @final

    def reindex_like(

        self,

        other,

        method: Literal["backfill", "bfill", "pad", "ffill", "nearest"] | None = None,

        copy: bool | lib.NoDefault = lib.no_default,

        limit: int | None = None,

        tolerance=None,

    ) -> Self:

        

        self._check_copy_deprecation(copy)

        d = other._construct_axes_dict(

            axes=self._AXIS_ORDERS,

            method=method,

            limit=limit,

            tolerance=tolerance,

        )



        return self.reindex(**d)



    @overload

    def drop(

        self,

        labels: IndexLabel | ListLike = ...,

        *,

        axis: Axis = ...,

        index: IndexLabel | ListLike = ...,

        columns: IndexLabel | ListLike = ...,

        level: Level | None = ...,

        inplace: Literal[True],

        errors: IgnoreRaise = ...,

    ) -> None: ...



    @overload

    def drop(

        self,

        labels: IndexLabel | ListLike = ...,

        *,

        axis: Axis = ...,

        index: IndexLabel | ListLike = ...,

        columns: IndexLabel | ListLike = ...,

        level: Level | None = ...,

        inplace: Literal[False] = ...,

        errors: IgnoreRaise = ...,

    ) -> Self: ...



    @overload

    def drop(

        self,

        labels: IndexLabel | ListLike = ...,

        *,

        axis: Axis = ...,

        index: IndexLabel | ListLike = ...,

        columns: IndexLabel | ListLike = ...,

        level: Level | None = ...,

        inplace: bool = ...,

        errors: IgnoreRaise = ...,

    ) -> Self | None: ...



    def drop(

        self,

        labels: IndexLabel | ListLike = None,

        *,

        axis: Axis = 0,

        index: IndexLabel | ListLike = None,

        columns: IndexLabel | ListLike = None,

        level: Level | None = None,

        inplace: bool = False,

        errors: IgnoreRaise = "raise",

    ) -> Self | None:

        inplace = validate_bool_kwarg(inplace, "inplace")



        if labels is not None:

            if index is not None or columns is not None:

                raise ValueError("Cannot specify both 'labels' and 'index'/'columns'")

            axis_name = self._get_axis_name(axis)

            axes = {axis_name: labels}

        elif index is not None or columns is not None:

            if axis == 1:

                raise ValueError("Cannot specify both 'axis' and 'index'/'columns'")

            axes = {"index": index}

            if self.ndim == 2:

                axes["columns"] = columns

        else:

            raise ValueError(

                "Need to specify at least one of 'labels', 'index' or 'columns'"

            )



        obj = self



        for axis, labels in axes.items():

            if labels is not None:

                obj = obj._drop_axis(labels, axis, level=level, errors=errors)



        if inplace:

            self._update_inplace(obj)

            return None

        else:

            return obj



    @final

    def _drop_axis(

        self,

        labels,

        axis,

        level=None,

        errors: IgnoreRaise = "raise",

        only_slice: bool = False,

    ) -> Self:

        

        axis_num = self._get_axis_number(axis)

        axis = self._get_axis(axis)



        if axis.is_unique:

            if level is not None:

                if not isinstance(axis, MultiIndex):

                    raise AssertionError("axis must be a MultiIndex")

                new_axis = axis.drop(labels, level=level, errors=errors)

            else:

                new_axis = axis.drop(labels, errors=errors)

            indexer = axis.get_indexer(new_axis)



                                  

        else:

            is_tuple_labels = is_nested_list_like(labels) or isinstance(labels, tuple)

            labels = ensure_object(common.index_labels_to_array(labels))

            if level is not None:

                if not isinstance(axis, MultiIndex):

                    raise AssertionError("axis must be a MultiIndex")

                mask = ~axis.get_level_values(level).isin(labels)



                                                                          

                if errors == "raise" and mask.all():

                    raise KeyError(f"{labels} not found in axis")

            elif (

                isinstance(axis, MultiIndex)

                and labels.dtype == "object"

                and not is_tuple_labels

            ):

                                                                              

                                                                              

                                                                                     

                mask = ~axis.get_level_values(0).isin(labels)

            else:

                mask = ~axis.isin(labels)

                                                         

                labels_missing = (axis.get_indexer_for(labels) == -1).any()

                if errors == "raise" and labels_missing:

                    raise KeyError(f"{labels} not found in axis")



            if isinstance(mask.dtype, ExtensionDtype):

                          

                mask = mask.to_numpy(dtype=bool)



            indexer = mask.nonzero()[0]

            new_axis = axis.take(indexer)



        bm_axis = self.ndim - axis_num - 1

        new_mgr = self._mgr.reindex_indexer(

            new_axis,

            indexer,

            axis=bm_axis,

            allow_dups=True,

            only_slice=only_slice,

        )

        result = self._constructor_from_mgr(new_mgr, axes=new_mgr.axes)

        if self.ndim == 1:

            result._name = self.name



        return result.__finalize__(self)



    @final

    def _update_inplace(self, result) -> None:

        

                                                                        

                                                     

        self._mgr = result._mgr



    @final

    def add_prefix(self, prefix: str, axis: Axis | None = None) -> Self:

        

        f = lambda x: f"{prefix}{x}"



        axis_name = self._info_axis_name

        if axis is not None:

            axis_name = self._get_axis_name(axis)



        mapper = {axis_name: f}



                                         

                                                                      

                                                                                 

        return self._rename(**mapper)                                     



    @final

    def add_suffix(self, suffix: str, axis: Axis | None = None) -> Self:

        

        f = lambda x: f"{x}{suffix}"



        axis_name = self._info_axis_name

        if axis is not None:

            axis_name = self._get_axis_name(axis)



        mapper = {axis_name: f}

                                         

                                                                               

                                                                        

        return self._rename(**mapper)                                     



    @overload

    def sort_values(

        self,

        *,

        axis: Axis = ...,

        ascending: bool | Sequence[bool] = ...,

        inplace: Literal[False] = ...,

        kind: SortKind = ...,

        na_position: NaPosition = ...,

        ignore_index: bool = ...,

        key: ValueKeyFunc = ...,

    ) -> Self: ...



    @overload

    def sort_values(

        self,

        *,

        axis: Axis = ...,

        ascending: bool | Sequence[bool] = ...,

        inplace: Literal[True],

        kind: SortKind = ...,

        na_position: NaPosition = ...,

        ignore_index: bool = ...,

        key: ValueKeyFunc = ...,

    ) -> None: ...



    @overload

    def sort_values(

        self,

        *,

        axis: Axis = ...,

        ascending: bool | Sequence[bool] = ...,

        inplace: bool = ...,

        kind: SortKind = ...,

        na_position: NaPosition = ...,

        ignore_index: bool = ...,

        key: ValueKeyFunc = ...,

    ) -> Self | None: ...



    def sort_values(

        self,

        *,

        axis: Axis = 0,

        ascending: bool | Sequence[bool] = True,

        inplace: bool = False,

        kind: SortKind = "quicksort",

        na_position: NaPosition = "last",

        ignore_index: bool = False,

        key: ValueKeyFunc | None = None,

    ) -> Self | None:

        

        raise AbstractMethodError(self)



    @overload

    def sort_index(

        self,

        *,

        axis: Axis = ...,

        level: IndexLabel = ...,

        ascending: bool | Sequence[bool] = ...,

        inplace: Literal[True],

        kind: SortKind = ...,

        na_position: NaPosition = ...,

        sort_remaining: bool = ...,

        ignore_index: bool = ...,

        key: IndexKeyFunc = ...,

    ) -> None: ...



    @overload

    def sort_index(

        self,

        *,

        axis: Axis = ...,

        level: IndexLabel = ...,

        ascending: bool | Sequence[bool] = ...,

        inplace: Literal[False] = ...,

        kind: SortKind = ...,

        na_position: NaPosition = ...,

        sort_remaining: bool = ...,

        ignore_index: bool = ...,

        key: IndexKeyFunc = ...,

    ) -> Self: ...



    @overload

    def sort_index(

        self,

        *,

        axis: Axis = ...,

        level: IndexLabel = ...,

        ascending: bool | Sequence[bool] = ...,

        inplace: bool = ...,

        kind: SortKind = ...,

        na_position: NaPosition = ...,

        sort_remaining: bool = ...,

        ignore_index: bool = ...,

        key: IndexKeyFunc = ...,

    ) -> Self | None: ...



    def sort_index(

        self,

        *,

        axis: Axis = 0,

        level: IndexLabel | None = None,

        ascending: bool | Sequence[bool] = True,

        inplace: bool = False,

        kind: SortKind = "quicksort",

        na_position: NaPosition = "last",

        sort_remaining: bool = True,

        ignore_index: bool = False,

        key: IndexKeyFunc | None = None,

    ) -> Self | None:

        inplace = validate_bool_kwarg(inplace, "inplace")

        axis = self._get_axis_number(axis)

        ascending = validate_ascending(ascending)



        target = self._get_axis(axis)



        indexer = get_indexer_indexer(

            target, level, ascending, kind, na_position, sort_remaining, key

        )



        if indexer is None:

            if inplace:

                result = self

            else:

                result = self.copy(deep=False)



            if ignore_index:

                if axis == 1:

                    result.columns = default_index(len(self.columns))

                else:

                    result.index = default_index(len(self))

            if inplace:

                return None

            else:

                return result



        baxis = self._get_block_manager_axis(axis)

        new_data = self._mgr.take(indexer, axis=baxis, verify=False)



                                    

        if not ignore_index:

            new_axis = new_data.axes[baxis]._sort_levels_monotonic()

        else:

            new_axis = default_index(len(indexer))

        new_data.set_axis(baxis, new_axis)



        result = self._constructor_from_mgr(new_data, axes=new_data.axes)



        if inplace:

            return self._update_inplace(result)

        else:

            return result.__finalize__(self, method="sort_index")



    @doc(

        klass=_shared_doc_kwargs["klass"],

        optional_reindex="",

    )

    def reindex(

        self,

        labels=None,

        *,

        index=None,

        columns=None,

        axis: Axis | None = None,

        method: ReindexMethod | None = None,

        copy: bool | lib.NoDefault = lib.no_default,

        level: Level | None = None,

        fill_value: Scalar | None = np.nan,

        limit: int | None = None,

        tolerance=None,

    ) -> Self:

        

                                                                               

               



                                                                                       

                                                                                      

                                                            

        if (

            level is None

            and index is not None

            and isinstance(index, MultiIndex)

            and not isinstance(self.index, MultiIndex)

            and self.index.name in index.names

        ):

            level = self.index.name

        self._check_copy_deprecation(copy)



        if index is not None and columns is not None and labels is not None:

            raise TypeError("Cannot specify all of 'labels', 'index', 'columns'.")

        elif index is not None or columns is not None:

            if axis is not None:

                raise TypeError(

                    "Cannot specify both 'axis' and any of 'index' or 'columns'"

                )

            if labels is not None:

                if index is not None:

                    columns = labels

                else:

                    index = labels

        else:

            if axis and self._get_axis_number(axis) == 1:

                columns = labels

            else:

                index = labels

        axes: dict[Literal["index", "columns"], Any] = {

            "index": index,

            "columns": columns,

        }

        method = clean_reindex_fill_method(method)



                                                                             

                                                                         

        if all(

            self._get_axis(axis_name).identical(ax)

            for axis_name, ax in axes.items()

            if ax is not None

        ):

            return self.copy(deep=False)



                                         

        if self._needs_reindex_multi(axes, method, level):

            return self._reindex_multi(axes, fill_value)



                                         

        return self._reindex_axes(

            axes, level, limit, tolerance, method, fill_value

        ).__finalize__(self, method="reindex")



    @final

    def _reindex_axes(

        self,

        axes,

        level: Level | None,

        limit: int | None,

        tolerance,

        method,

        fill_value: Scalar | None,

    ) -> Self:

        

        obj = self

        for a in self._AXIS_ORDERS:

            labels = axes[a]

            if labels is None:

                continue



            ax = self._get_axis(a)

            new_index, indexer = ax.reindex(

                labels, level=level, limit=limit, tolerance=tolerance, method=method

            )



            axis = self._get_axis_number(a)

            obj = obj._reindex_with_indexers(

                {axis: [new_index, indexer]},

                fill_value=fill_value,

                allow_dups=False,

            )



        return obj



    def _needs_reindex_multi(self, axes, method, level: Level | None) -> bool:

        

        return (

            (common.count_not_none(*axes.values()) == self._AXIS_LEN)

            and method is None

            and level is None

                                                                    

                                                     

            and self._can_fast_transpose

        )



    def _reindex_multi(self, axes, fill_value):

        raise AbstractMethodError(self)



    @final

    def _reindex_with_indexers(

        self,

        reindexers,

        fill_value=None,

        allow_dups: bool = False,

    ) -> Self:

        

                                                                          

        new_data = self._mgr

        for axis in sorted(reindexers.keys()):

            index, indexer = reindexers[axis]

            baxis = self._get_block_manager_axis(axis)



            if index is None:

                continue



            index = ensure_index(index)

            if indexer is not None:

                indexer = ensure_platform_int(indexer)



                                                                                  

            new_data = new_data.reindex_indexer(

                index,

                indexer,

                axis=baxis,

                fill_value=fill_value,

                allow_dups=allow_dups,

            )



        if new_data is self._mgr:

            new_data = new_data.copy(deep=False)



        return self._constructor_from_mgr(new_data, axes=new_data.axes).__finalize__(

            self

        )



    def filter(

        self,

        items=None,

        like: str | None = None,

        regex: str | None = None,

        axis: Axis | None = None,

    ) -> Self:

        

        nkw = common.count_not_none(items, like, regex)

        if nkw > 1:

            raise TypeError(

                "Keyword arguments `items`, `like`, or `regex` are mutually exclusive"

            )



        if axis is None:

            axis = self._info_axis_name

        labels = self._get_axis(axis)



        if items is not None:

            name = self._get_axis_name(axis)

            items = Index(items).intersection(labels)

            if len(items) == 0:

                                                            

                items = items.astype(labels.dtype)

                                             

            return self.reindex(**{name: items})                      

        elif like:



            def f(x) -> bool:

                assert like is not None                   

                return like in ensure_str(x)



            values = labels.map(f)

            return self.loc(axis=axis)[values]

        elif regex:



            def f(x) -> bool:

                return matcher.search(ensure_str(x)) is not None



            matcher = re.compile(regex)

            values = labels.map(f)

            return self.loc(axis=axis)[values]

        else:

            raise TypeError("Must pass either `items`, `like`, or `regex`")



    @final

    def head(self, n: int = 5) -> Self:

        

        return self.iloc[:n].copy()



    @final

    def tail(self, n: int = 5) -> Self:

        

        if n == 0:

            return self.iloc[0:0].copy()

        return self.iloc[-n:].copy()



    @final

    def sample(

        self,

        n: int | None = None,

        frac: float | None = None,

        replace: bool = False,

        weights=None,

        random_state: RandomState | None = None,

        axis: Axis | None = None,

        ignore_index: bool = False,

    ) -> Self:

                      

        if axis is None:

            axis = 0



        axis = self._get_axis_number(axis)

        obj_len = self.shape[axis]



                                       

        rs = common.random_state(random_state)



        size = sample.process_sampling_size(n, frac, replace)

        if size is None:

            assert frac is not None

            size = round(frac * obj_len)



        if weights is not None:

            weights = sample.preprocess_weights(self, weights, axis)



        sampled_indices = sample.sample(obj_len, size, replace, weights, rs)

        result = self.take(sampled_indices, axis=axis)



        if ignore_index:

            result.index = default_index(len(result))



        return result



    @overload

    def pipe(

        self,

        func: Callable[Concatenate[Self, P], T],

        *args: P.args,

        **kwargs: P.kwargs,

    ) -> T: ...



    @overload

    def pipe(

        self,

        func: tuple[Callable[..., T], str],

        *args: Any,

        **kwargs: Any,

    ) -> T: ...



    @final

    @doc(klass=_shared_doc_kwargs["klass"])

    def pipe(

        self,

        func: Callable[Concatenate[Self, P], T] | tuple[Callable[..., T], str],

        *args: Any,

        **kwargs: Any,

    ) -> T:

        

        return common.pipe(self.copy(deep=False), func, *args, **kwargs)



                                                                            

                      



    @final

    def __finalize__(self, other, method: str | None = None, **kwargs) -> Self:

        

        if isinstance(other, NDFrame):

            if other.attrs:

                                                                       

                                                                            

                                                                             

                                                                              

                self.attrs = deepcopy(other.attrs)

            self.flags.allows_duplicate_labels = (

                self.flags.allows_duplicate_labels

                and other.flags.allows_duplicate_labels

            )

                                             

            for name in set(self._metadata) & set(other._metadata):

                assert isinstance(name, str)

                object.__setattr__(self, name, getattr(other, name, None))



        elif hasattr(other, "input_objs"):

            objs = other.input_objs

                                                                    

            if all(bool(obj.attrs) for obj in objs):

                                                 

                attrs = objs[0].attrs

                have_same_attrs = all(obj.attrs == attrs for obj in objs[1:])

                if have_same_attrs:

                    self.attrs = deepcopy(attrs)



            allows_duplicate_labels = all(x.flags.allows_duplicate_labels for x in objs)

            self.flags.allows_duplicate_labels = allows_duplicate_labels



        return self



    @final

    def __getattr__(self, name: str):

        

                                                                         

                                       

        if (

            name not in self._internal_names_set

            and name not in self._metadata

            and name not in self._accessors

            and self._info_axis._can_hold_identifiers_and_holds_name(name)

        ):

            return self[name]

        return object.__getattribute__(self, name)



    @final

    def __setattr__(self, name: str, value) -> None:

        

                                                                          

                                                                       

                             



        try:

            object.__getattribute__(self, name)

            return object.__setattr__(self, name, value)

        except AttributeError:

            pass



                                                                 

                                                      

        if name in self._internal_names_set:

            object.__setattr__(self, name, value)

        elif name in self._metadata:

            object.__setattr__(self, name, value)

        else:

            try:

                existing = getattr(self, name)

                if isinstance(existing, Index):

                    object.__setattr__(self, name, value)

                elif name in self._info_axis:

                    self[name] = value

                else:

                    object.__setattr__(self, name, value)

            except (AttributeError, TypeError):

                if isinstance(self, ABCDataFrame) and (is_list_like(value)):

                    warnings.warn(

                        "Pandas doesn't allow columns to be "

                        "created via a new attribute name - see "

                        "https://pandas.pydata.org/pandas-docs/"

                        "stable/indexing.html#attribute-access",

                        stacklevel=find_stack_level(),

                    )

                object.__setattr__(self, name, value)



    @final

    def _dir_additions(self) -> set[str]:

        

        additions = super()._dir_additions()

        if self._info_axis._can_hold_strings:

            additions.update(self._info_axis._dir_additions_for_owner)

        return additions



                                                                            

                                



    @final

    def _consolidate_inplace(self) -> None:

        



        self._mgr = self._mgr.consolidate()



    @final

    def _consolidate(self):

        

        cons_data = self._mgr.consolidate()

        return self._constructor_from_mgr(cons_data, axes=cons_data.axes).__finalize__(

            self

        )



    @final

    @property

    def _is_mixed_type(self) -> bool:

        if self._mgr.is_single_block:

                                       

            return False



        if self._mgr.any_extension_types:

                                                                          

                                             

            return True



        return self.dtypes.nunique() > 1



    @final

    def _get_numeric_data(self) -> Self:

        new_mgr = self._mgr.get_numeric_data()

        return self._constructor_from_mgr(new_mgr, axes=new_mgr.axes).__finalize__(self)



    @final

    def _get_bool_data(self):

        new_mgr = self._mgr.get_bool_data()

        return self._constructor_from_mgr(new_mgr, axes=new_mgr.axes).__finalize__(self)



                                                                            

                                



    @property

    def values(self):

        raise AbstractMethodError(self)



    @property

    def _values(self) -> ArrayLike:

        

        raise AbstractMethodError(self)



    @property

    def dtypes(self):

        

        data = self._mgr.get_dtypes()

        return self._constructor_sliced(data, index=self._info_axis, dtype=np.object_)



    @final

    def astype(

        self,

        dtype,

        copy: bool | lib.NoDefault = lib.no_default,

        errors: IgnoreRaise = "raise",

    ) -> Self:

        

        self._check_copy_deprecation(copy)

        if is_dict_like(dtype):

            if self.ndim == 1:               

                if len(dtype) > 1 or self.name not in dtype:

                    raise KeyError(

                        "Only the Series name can be used for "

                        "the key in Series dtype mappings."

                    )

                new_type = dtype[self.name]

                return self.astype(new_type, errors=errors)



                                                                             

                                

            from pandas import Series



            dtype_ser = Series(dtype, dtype=object)



            for col_name in dtype_ser.index:

                if col_name not in self:

                    raise KeyError(

                        "Only a column name can be used for the "

                        "key in a dtype mappings argument. "

                        f"'{col_name}' not found in columns."

                    )



            dtype_ser = dtype_ser.reindex(self.columns, fill_value=None)



            results = []

            for i, (col_name, col) in enumerate(self.items()):

                cdt = dtype_ser.iat[i]

                if isna(cdt):

                    res_col = col.copy(deep=False)

                else:

                    try:

                        res_col = col.astype(dtype=cdt, errors=errors)

                    except ValueError as ex:

                        ex.args = (

                            f"{ex}: Error while type casting for column '{col_name}'",

                        )

                        raise

                results.append(res_col)



        elif is_extension_array_dtype(dtype) and self.ndim > 1:

                                                             

            dtype = pandas_dtype(dtype)

            if isinstance(dtype, ExtensionDtype) and all(

                block.values.dtype == dtype for block in self._mgr.blocks

            ):

                return self.copy(deep=False)

                                                                      

                                                                 

            results = [ser.astype(dtype, errors=errors) for _, ser in self.items()]



        else:

                                                

            new_data = self._mgr.astype(dtype=dtype, errors=errors)

            res = self._constructor_from_mgr(new_data, axes=new_data.axes)

            return res.__finalize__(self, method="astype")



                                                

        if not results:

            return self.copy(deep=False)



                                                       

        result = concat(results, axis=1)

                                  

                                                 

                                                                     

        result = self._constructor(result)                            

        result.columns = self.columns

        result = result.__finalize__(self, method="astype")

                                                    

        return cast(Self, result)



    @final

    def copy(self, deep: bool = True) -> Self:

        

        data = self._mgr.copy(deep=deep)

        return self._constructor_from_mgr(data, axes=data.axes).__finalize__(

            self, method="copy"

        )



    @final

    def __copy__(self, deep: bool = True) -> Self:

        return self.copy(deep=deep)



    @final

    def __deepcopy__(self, memo=None) -> Self:

        

        return self.copy(deep=True)



    @final

    def infer_objects(self, copy: bool | lib.NoDefault = lib.no_default) -> Self:

        

        self._check_copy_deprecation(copy)

        new_mgr = self._mgr.convert()

        res = self._constructor_from_mgr(new_mgr, axes=new_mgr.axes)

        return res.__finalize__(self, method="infer_objects")



    @final

    def convert_dtypes(

        self,

        infer_objects: bool = True,

        convert_string: bool = True,

        convert_integer: bool = True,

        convert_boolean: bool = True,

        convert_floating: bool = True,

        dtype_backend: DtypeBackend = "numpy_nullable",

    ) -> Self:

        

        check_dtype_backend(dtype_backend)

        new_mgr = self._mgr.convert_dtypes(

            infer_objects=infer_objects,

            convert_string=convert_string,

            convert_integer=convert_integer,

            convert_boolean=convert_boolean,

            convert_floating=convert_floating,

            dtype_backend=dtype_backend,

        )

        res = self._constructor_from_mgr(new_mgr, axes=new_mgr.axes)

        return res.__finalize__(self, method="convert_dtypes")



                                                                            

                  



    @final

    def _pad_or_backfill(

        self,

        method: Literal["ffill", "bfill", "pad", "backfill"],

        *,

        axis: None | Axis = None,

        inplace: bool = False,

        limit: None | int = None,

        limit_area: Literal["inside", "outside"] | None = None,

    ):

        if axis is None:

            axis = 0

        axis = self._get_axis_number(axis)

        method = clean_fill_method(method)



        if axis == 1:

            if not self._mgr.is_single_block and inplace:

                raise NotImplementedError

                                         

            result = self.T._pad_or_backfill(

                method=method, limit=limit, limit_area=limit_area

            ).T



            return result



        new_mgr = self._mgr.pad_or_backfill(

            method=method,

            limit=limit,

            limit_area=limit_area,

            inplace=inplace,

        )

        result = self._constructor_from_mgr(new_mgr, axes=new_mgr.axes)

        if inplace:

            return self._update_inplace(result)

        else:

            return result.__finalize__(self, method="fillna")



    @overload

    def fillna(

        self,

        value: Hashable | Mapping | Series | DataFrame,

        *,

        axis: Axis | None = ...,

        inplace: Literal[False] = ...,

        limit: int | None = ...,

    ) -> Self: ...



    @overload

    def fillna(

        self,

        value: Hashable | Mapping | Series | DataFrame,

        *,

        axis: Axis | None = ...,

        inplace: Literal[True],

        limit: int | None = ...,

    ) -> None: ...



    @overload

    def fillna(

        self,

        value: Hashable | Mapping | Series | DataFrame,

        *,

        axis: Axis | None = ...,

        inplace: bool = ...,

        limit: int | None = ...,

    ) -> Self | None: ...



    @final

    @doc(

        klass=_shared_doc_kwargs["klass"],

        axes_single_arg=_shared_doc_kwargs["axes_single_arg"],

    )

    def fillna(

        self,

        value: Hashable | Mapping | Series | DataFrame,

        *,

        axis: Axis | None = None,

        inplace: bool = False,

        limit: int | None = None,

    ) -> Self | None:

        

        inplace = validate_bool_kwarg(inplace, "inplace")

        if inplace:

            if not PYPY:

                if sys.getrefcount(self) <= REF_COUNT:

                    warnings.warn(

                        _chained_assignment_method_msg,

                        ChainedAssignmentError,

                        stacklevel=2,

                    )



        if isinstance(value, (list, tuple)):

            raise TypeError(

                '"value" parameter must be a scalar or dict, but '

                f'you passed a "{type(value).__name__}"'

            )



                                                                    

                                                                    

        if axis is None:

            axis = 0

        axis = self._get_axis_number(axis)



        if self.ndim == 1:

            if isinstance(value, (dict, ABCSeries)):

                if not len(value):

                                           

                    if inplace:

                        return None

                    return self.copy(deep=False)

                from pandas import Series



                value = Series(value)

                value = value.reindex(self.index)

                value = value._values

            elif not is_list_like(value):

                pass

            else:

                raise TypeError(

                    '"value" parameter must be a scalar, dict '

                    "or Series, but you passed a "

                    f'"{type(value).__name__}"'

                )



            new_data = self._mgr.fillna(value=value, limit=limit, inplace=inplace)



        elif isinstance(value, (dict, ABCSeries)):

            if axis == 1:

                raise NotImplementedError(

                    "Currently only can fill with dict/Series column by column"

                )

            result = self if inplace else self.copy(deep=False)

            for k, v in value.items():

                if k not in result:

                    continue



                res_k = result[k].fillna(v, limit=limit)



                if not inplace:

                    result[k] = res_k

                else:

                                                                        

                                     

                    if isinstance(res_k, ABCSeries):

                                                                     

                        if res_k.dtype == result[k].dtype:

                            result.loc[:, k] = res_k

                        else:

                                                                      

                            result[k] = res_k

                    else:

                                                                        

                        locs = result.columns.get_loc(k)

                        if isinstance(locs, slice):

                            locs = range(self.shape[1])[locs]

                        elif isinstance(locs, np.ndarray) and locs.dtype.kind == "b":

                            locs = locs.nonzero()[0]

                        elif not (

                            isinstance(locs, np.ndarray) and locs.dtype.kind == "i"

                        ):

                                                                                

                            raise NotImplementedError(

                                "Unexpected get_loc result, please report a bug at "

                                "https://github.com/pandas-dev/pandas"

                            )



                        for i, loc in enumerate(locs):

                            res_loc = res_k.iloc[:, i]

                            target = self.iloc[:, loc]



                            if res_loc.dtype == target.dtype:

                                result.iloc[:, loc] = res_loc

                            else:

                                result.isetitem(loc, res_loc)

            if inplace:

                return self._update_inplace(result)

            else:

                return result



        elif not is_list_like(value):

            if axis == 1:

                result = self.T.fillna(value=value, limit=limit).T

                new_data = result._mgr

            else:

                new_data = self._mgr.fillna(value=value, limit=limit, inplace=inplace)

        elif isinstance(value, ABCDataFrame) and self.ndim == 2:

            new_data = self.where(self.notna(), value)._mgr

        else:

            raise ValueError(f"invalid fill value with a {type(value)}")



        result = self._constructor_from_mgr(new_data, axes=new_data.axes)

        if inplace:

            return self._update_inplace(result)

        else:

            return result.__finalize__(self, method="fillna")



    @overload

    def ffill(

        self,

        *,

        axis: None | Axis = ...,

        inplace: Literal[False] = ...,

        limit: None | int = ...,

        limit_area: Literal["inside", "outside"] | None = ...,

    ) -> Self: ...



    @overload

    def ffill(

        self,

        *,

        axis: None | Axis = ...,

        inplace: Literal[True],

        limit: None | int = ...,

        limit_area: Literal["inside", "outside"] | None = ...,

    ) -> None: ...



    @overload

    def ffill(

        self,

        *,

        axis: None | Axis = ...,

        inplace: bool = ...,

        limit: None | int = ...,

        limit_area: Literal["inside", "outside"] | None = ...,

    ) -> Self | None: ...



    @final

    @doc(

        klass=_shared_doc_kwargs["klass"],

        axes_single_arg=_shared_doc_kwargs["axes_single_arg"],

    )

    def ffill(

        self,

        *,

        axis: None | Axis = None,

        inplace: bool = False,

        limit: None | int = None,

        limit_area: Literal["inside", "outside"] | None = None,

    ) -> Self | None:

        

        inplace = validate_bool_kwarg(inplace, "inplace")

        if inplace:

            if not PYPY:

                if sys.getrefcount(self) <= REF_COUNT:

                    warnings.warn(

                        _chained_assignment_method_msg,

                        ChainedAssignmentError,

                        stacklevel=2,

                    )



        return self._pad_or_backfill(

            "ffill",

            axis=axis,

            inplace=inplace,

            limit=limit,

            limit_area=limit_area,

        )



    @overload

    def bfill(

        self,

        *,

        axis: None | Axis = ...,

        inplace: Literal[False] = ...,

        limit: None | int = ...,

        limit_area: Literal["inside", "outside"] | None = ...,

    ) -> Self: ...



    @overload

    def bfill(

        self,

        *,

        axis: None | Axis = ...,

        inplace: Literal[True],

        limit: None | int = ...,

    ) -> None: ...



    @overload

    def bfill(

        self,

        *,

        axis: None | Axis = ...,

        inplace: bool = ...,

        limit: None | int = ...,

        limit_area: Literal["inside", "outside"] | None = ...,

    ) -> Self | None: ...



    @final

    @doc(

        klass=_shared_doc_kwargs["klass"],

        axes_single_arg=_shared_doc_kwargs["axes_single_arg"],

    )

    def bfill(

        self,

        *,

        axis: None | Axis = None,

        inplace: bool = False,

        limit: None | int = None,

        limit_area: Literal["inside", "outside"] | None = None,

    ) -> Self | None:

        

        inplace = validate_bool_kwarg(inplace, "inplace")

        if inplace:

            if not PYPY:

                if sys.getrefcount(self) <= REF_COUNT:

                    warnings.warn(

                        _chained_assignment_method_msg,

                        ChainedAssignmentError,

                        stacklevel=2,

                    )



        return self._pad_or_backfill(

            "bfill",

            axis=axis,

            inplace=inplace,

            limit=limit,

            limit_area=limit_area,

        )



    @overload

    def replace(

        self,

        to_replace=...,

        value=...,

        *,

        inplace: Literal[False] = ...,

        regex: bool = ...,

    ) -> Self: ...



    @overload

    def replace(

        self,

        to_replace=...,

        value=...,

        *,

        inplace: Literal[True],

        regex: bool = ...,

    ) -> None: ...



    @overload

    def replace(

        self,

        to_replace=...,

        value=...,

        *,

        inplace: bool = ...,

        regex: bool = ...,

    ) -> Self | None: ...



    @final

    @doc(

        _shared_docs["replace"],

        klass=_shared_doc_kwargs["klass"],

        inplace=_shared_doc_kwargs["inplace"],

    )

    def replace(

        self,

        to_replace=None,

        value=lib.no_default,

        *,

        inplace: bool = False,

        regex: bool = False,

    ) -> Self | None:

        if not is_bool(regex) and to_replace is not None:

            raise ValueError("'to_replace' must be 'None' if 'regex' is not a bool")



        if not (

            is_scalar(to_replace)

            or is_re_compilable(to_replace)

            or is_list_like(to_replace)

        ):

            raise TypeError(

                "Expecting 'to_replace' to be either a scalar, array-like, "

                "dict or None, got invalid type "

                f"{type(to_replace).__name__!r}"

            )



        if value is lib.no_default and not (

            is_dict_like(to_replace) or is_dict_like(regex)

        ):

            raise ValueError(

                          

                f"{type(self).__name__}.replace must specify either 'value', "

                "a dict-like 'to_replace', or dict-like 'regex'."

            )



        inplace = validate_bool_kwarg(inplace, "inplace")

        if inplace:

            if not PYPY:

                if sys.getrefcount(self) <= REF_COUNT:

                    warnings.warn(

                        _chained_assignment_method_msg,

                        ChainedAssignmentError,

                        stacklevel=2,

                    )



        if value is lib.no_default:

            if not is_dict_like(to_replace):

                                                         

                                                                  

                to_replace = regex

                regex = True



            items = list(to_replace.items())

            if items:

                keys, values = zip(*items)

            else:

                keys, values = ([], [])                            



            are_mappings = [is_dict_like(v) for v in values]



            if any(are_mappings):

                if not all(are_mappings):

                    raise TypeError(

                        "If a nested mapping is passed, all values "

                        "of the top level mapping must be mappings"

                    )

                                             

                to_rep_dict = {}

                value_dict = {}



                for k, v in items:

                                                                                  

                                                                         

                    keys, values = list(zip(*v.items())) or (                            

                        [],

                        [],

                    )



                    to_rep_dict[k] = list(keys)

                    value_dict[k] = list(values)



                to_replace, value = to_rep_dict, value_dict

            else:

                to_replace, value = keys, values



            return self.replace(to_replace, value, inplace=inplace, regex=regex)

        else:

                                             

            if not self.size:

                if inplace:

                    return None

                return self.copy(deep=False)

            if is_dict_like(to_replace):

                if is_dict_like(value):                           

                    if isinstance(self, ABCSeries):

                        raise ValueError(

                            "to_replace and value cannot be dict-like for "

                            "Series.replace"

                        )

                                                                         

                                                                                

                    mapping = {

                        col: (to_replace[col], value[col])

                        for col in to_replace.keys()

                        if col in value.keys() and col in self

                    }

                    return self._replace_columnwise(mapping, inplace, regex)



                                

                elif not is_list_like(value):

                                         

                    if self.ndim == 1:

                        raise ValueError(

                            "Series.replace cannot use dict-like to_replace "

                            "and non-None value"

                        )

                    mapping = {

                        col: (to_rep, value) for col, to_rep in to_replace.items()

                    }

                    return self._replace_columnwise(mapping, inplace, regex)

                else:

                    raise TypeError("value argument must be scalar, dict, or Series")



            elif is_list_like(to_replace):

                if not is_list_like(value):

                                                                

                                                                         

                    value = [value] * len(to_replace)



                                                                               

                if len(to_replace) != len(value):

                    raise ValueError(

                        f"Replacement lists must match in length. "

                        f"Expecting {len(to_replace)} got {len(value)} "

                    )

                new_data = self._mgr.replace_list(

                    src_list=to_replace,

                    dest_list=value,

                    inplace=inplace,

                    regex=regex,

                )



            elif to_replace is None:

                if not (

                    is_re_compilable(regex)

                    or is_list_like(regex)

                    or is_dict_like(regex)

                ):

                    raise TypeError(

                        f"'regex' must be a string or a compiled regular expression "

                        f"or a list or dict of strings or regular expressions, "

                        f"you passed a {type(regex).__name__!r}"

                    )

                return self.replace(regex, value, inplace=inplace, regex=True)

            else:

                                         

                if is_dict_like(value):                             

                                         

                    if self.ndim == 1:

                        raise ValueError(

                            "Series.replace cannot use dict-value and "

                            "non-None to_replace"

                        )

                    mapping = {col: (to_replace, val) for col, val in value.items()}

                    return self._replace_columnwise(mapping, inplace, regex)



                elif not is_list_like(value):           

                    regex = should_use_regex(regex, to_replace)

                    if regex:

                        new_data = self._mgr.replace_regex(

                            to_replace=to_replace,

                            value=value,

                            inplace=inplace,

                        )

                    else:

                        new_data = self._mgr.replace(

                            to_replace=to_replace, value=value, inplace=inplace

                        )

                else:

                    raise TypeError(

                        f'Invalid "to_replace" type: {type(to_replace).__name__!r}'

                    )



        result = self._constructor_from_mgr(new_data, axes=new_data.axes)

        if inplace:

            return self._update_inplace(result)

        else:

            return result.__finalize__(self, method="replace")



    @overload

    def interpolate(

        self,

        method: InterpolateOptions = ...,

        *,

        axis: Axis = ...,

        limit: int | None = ...,

        inplace: Literal[False] = ...,

        limit_direction: Literal["forward", "backward", "both"] | None = ...,

        limit_area: Literal["inside", "outside"] | None = ...,

        **kwargs,

    ) -> Self: ...



    @overload

    def interpolate(

        self,

        method: InterpolateOptions = ...,

        *,

        axis: Axis = ...,

        limit: int | None = ...,

        inplace: Literal[True],

        limit_direction: Literal["forward", "backward", "both"] | None = ...,

        limit_area: Literal["inside", "outside"] | None = ...,

        **kwargs,

    ) -> None: ...



    @overload

    def interpolate(

        self,

        method: InterpolateOptions = ...,

        *,

        axis: Axis = ...,

        limit: int | None = ...,

        inplace: bool = ...,

        limit_direction: Literal["forward", "backward", "both"] | None = ...,

        limit_area: Literal["inside", "outside"] | None = ...,

        **kwargs,

    ) -> Self | None: ...



    @final

    def interpolate(

        self,

        method: InterpolateOptions = "linear",

        *,

        axis: Axis = 0,

        limit: int | None = None,

        inplace: bool = False,

        limit_direction: Literal["forward", "backward", "both"] | None = None,

        limit_area: Literal["inside", "outside"] | None = None,

        **kwargs,

    ) -> Self | None:

        

        inplace = validate_bool_kwarg(inplace, "inplace")



        if inplace:

            if not PYPY:

                if sys.getrefcount(self) <= REF_COUNT:

                    warnings.warn(

                        _chained_assignment_method_msg,

                        ChainedAssignmentError,

                        stacklevel=2,

                    )



        axis = self._get_axis_number(axis)



        if self.empty:

            if inplace:

                return None

            return self.copy()



        if not isinstance(method, str):

            raise ValueError("'method' should be a string, not None.")



        obj, should_transpose = (self.T, True) if axis == 1 else (self, False)



        if isinstance(obj.index, MultiIndex) and method != "linear":

            raise ValueError(

                "Only `method=linear` interpolation is supported on MultiIndexes."

            )



        limit_direction = missing.infer_limit_direction(limit_direction, method)



        index = missing.get_interp_index(method, obj.index)

        new_data = obj._mgr.interpolate(

            method=method,

            index=index,

            limit=limit,

            limit_direction=limit_direction,

            limit_area=limit_area,

            inplace=inplace,

            **kwargs,

        )



        result = self._constructor_from_mgr(new_data, axes=new_data.axes)

        if should_transpose:

            result = result.T

        if inplace:

            return self._update_inplace(result)

        else:

            return result.__finalize__(self, method="interpolate")



                                                                            

                                



    @final

    def asof(self, where, subset=None):

        

        if isinstance(where, str):

            where = Timestamp(where)



        if not self.index.is_monotonic_increasing:

            raise ValueError("asof requires a sorted index")



        is_series = isinstance(self, ABCSeries)

        if is_series:

            if subset is not None:

                raise ValueError("subset is not valid for Series")

        else:

            if subset is None:

                subset = self.columns

            if not is_list_like(subset):

                subset = [subset]



        is_list = is_list_like(where)

        if not is_list:

            start = self.index[0]

            if isinstance(self.index, PeriodIndex):

                where = Period(where, freq=self.index.freq)



            if where < start:

                if not is_series:

                    return self._constructor_sliced(

                        index=self.columns, name=where, dtype=np.float64

                    )

                return np.nan



                                                                    

                                                              

                                                               

                                                                  

                                                            

                                                                     

            if is_series:

                loc = self.index.searchsorted(where, side="right")

                if loc > 0:

                    loc -= 1



                values = self._values

                while loc > 0 and isna(values[loc]):

                    loc -= 1

                return values[loc]



        if not isinstance(where, Index):

            where = Index(where) if is_list else Index([where])



        nulls = self.isna() if is_series else self[subset].isna().any(axis=1)

        if nulls.all():

            if is_series:

                self = cast("Series", self)

                return self._constructor(np.nan, index=where, name=self.name)

            elif is_list:

                self = cast("DataFrame", self)

                return self._constructor(np.nan, index=where, columns=self.columns)

            else:

                self = cast("DataFrame", self)

                return self._constructor_sliced(

                    np.nan, index=self.columns, name=where[0]

                )



                                             

                                                        

        locs = self.index.asof_locs(where, ~nulls._values)                          



                          

        mask = locs == -1

        data = self.take(locs)

        data.index = where

        if mask.any():

                                                                     

                                             

            data.loc[mask] = np.nan

        return data if is_list else data.iloc[-1]



                                                                            

                    



    @doc(klass=_shared_doc_kwargs["klass"])

    def isna(self) -> Self:

        

        return isna(self).__finalize__(self, method="isna")



    @doc(isna, klass=_shared_doc_kwargs["klass"])

    def isnull(self) -> Self:

        return isna(self).__finalize__(self, method="isnull")



    @doc(klass=_shared_doc_kwargs["klass"])

    def notna(self) -> Self:

        

        return notna(self).__finalize__(self, method="notna")



    @doc(notna, klass=_shared_doc_kwargs["klass"])

    def notnull(self) -> Self:

        return notna(self).__finalize__(self, method="notnull")



    @final

    def _clip_with_scalar(self, lower, upper, inplace: bool = False):

        if (lower is not None and np.any(isna(lower))) or (

            upper is not None and np.any(isna(upper))

        ):

            raise ValueError("Cannot use an NA value as a clip threshold")



        result = self

        mask = self.isna()



        if lower is not None:

            cond = mask | (self >= lower)

            result = result.where(cond, lower, inplace=inplace)                            

        if upper is not None:

            cond = mask | (self <= upper)

            result = self if inplace else result

            result = result.where(cond, upper, inplace=inplace)                            



        return result



    @final

    def _clip_with_one_bound(self, threshold, method, axis, inplace):

        if axis is not None:

            axis = self._get_axis_number(axis)



                                                                       

        if is_scalar(threshold) and is_number(threshold):

            if method.__name__ == "le":

                return self._clip_with_scalar(None, threshold, inplace=inplace)

            return self._clip_with_scalar(threshold, None, inplace=inplace)



                   

                                                               

                                                                    

        if (not isinstance(threshold, ABCSeries)) and is_list_like(threshold):

            if isinstance(self, ABCSeries):

                threshold = self._constructor(threshold, index=self.index)

            else:

                threshold = self._align_for_op(threshold, axis, flex=None)[1]



                  

                                                                        

        if is_list_like(threshold):

            fill_value = np.inf if method.__name__ == "le" else -np.inf

            threshold_inf = threshold.fillna(fill_value)

        else:

            threshold_inf = threshold



        subset = method(threshold_inf, axis=axis) | isna(self)



                  

        return self.where(subset, threshold, axis=axis, inplace=inplace)



    @overload

    def clip(

        self,

        lower=...,

        upper=...,

        *,

        axis: Axis | None = ...,

        inplace: Literal[False] = ...,

        **kwargs,

    ) -> Self: ...



    @overload

    def clip(

        self,

        lower=...,

        upper=...,

        *,

        axis: Axis | None = ...,

        inplace: Literal[True],

        **kwargs,

    ) -> None: ...



    @overload

    def clip(

        self,

        lower=...,

        upper=...,

        *,

        axis: Axis | None = ...,

        inplace: bool = ...,

        **kwargs,

    ) -> Self | None: ...



    @final

    def clip(

        self,

        lower=None,

        upper=None,

        *,

        axis: Axis | None = None,

        inplace: bool = False,

        **kwargs,

    ) -> Self | None:

        

        inplace = validate_bool_kwarg(inplace, "inplace")



        if inplace:

            if not PYPY:

                if sys.getrefcount(self) <= REF_COUNT:

                    warnings.warn(

                        _chained_assignment_method_msg,

                        ChainedAssignmentError,

                        stacklevel=2,

                    )



        axis = nv.validate_clip_with_axis(axis, (), kwargs)

        if axis is not None:

            axis = self._get_axis_number(axis)



                  

                                                

                   

                  

                                                             

        isna_lower = isna(lower)

        if not is_list_like(lower):

            if np.any(isna_lower):

                lower = None

        elif np.all(isna_lower):

            lower = None

        isna_upper = isna(upper)

        if not is_list_like(upper):

            if np.any(isna_upper):

                upper = None

        elif np.all(isna_upper):

            upper = None



                                           

        if (

            lower is not None

            and upper is not None

            and is_scalar(lower)

            and is_scalar(upper)

        ):

            lower, upper = min(lower, upper), max(lower, upper)



                               

        if (lower is None or is_number(lower)) and (upper is None or is_number(upper)):

            return self._clip_with_scalar(lower, upper, inplace=inplace)



        result = self

        if lower is not None:

            result = result._clip_with_one_bound(

                lower, method=self.ge, axis=axis, inplace=inplace

            )

        if upper is not None:

            if inplace:

                result = self

            result = result._clip_with_one_bound(

                upper, method=self.le, axis=axis, inplace=inplace

            )



        return result



    @final

    @doc(klass=_shared_doc_kwargs["klass"])

    def asfreq(

        self,

        freq: Frequency,

        method: FillnaOptions | None = None,

        how: Literal["start", "end"] | None = None,

        normalize: bool = False,

        fill_value: Hashable | None = None,

    ) -> Self:

        

        from pandas.core.resample import asfreq



        return asfreq(

            self,

            freq,

            method=method,

            how=how,

            normalize=normalize,

            fill_value=fill_value,

        )



    @final

    def at_time(self, time, asof: bool = False, axis: Axis | None = None) -> Self:

        

        if axis is None:

            axis = 0

        axis = self._get_axis_number(axis)



        index = self._get_axis(axis)



        if not isinstance(index, DatetimeIndex):

            raise TypeError("Index must be DatetimeIndex")



        indexer = index.indexer_at_time(time, asof=asof)

        return self.take(indexer, axis=axis)



    @final

    def between_time(

        self,

        start_time,

        end_time,

        inclusive: IntervalClosedType = "both",

        axis: Axis | None = None,

    ) -> Self:

        

        if axis is None:

            axis = 0

        axis = self._get_axis_number(axis)



        index = self._get_axis(axis)

        if not isinstance(index, DatetimeIndex):

            raise TypeError("Index must be DatetimeIndex")



        left_inclusive, right_inclusive = validate_inclusive(inclusive)

        indexer = index.indexer_between_time(

            start_time,

            end_time,

            include_start=left_inclusive,

            include_end=right_inclusive,

        )

        return self.take(indexer, axis=axis)



    @final

    @doc(klass=_shared_doc_kwargs["klass"])

    def resample(

        self,

        rule,

        closed: Literal["right", "left"] | None = None,

        label: Literal["right", "left"] | None = None,

        convention: Literal["start", "end", "s", "e"] | lib.NoDefault = lib.no_default,

        on: Level | None = None,

        level: Level | None = None,

        origin: str | TimestampConvertibleTypes = "start_day",

        offset: TimedeltaConvertibleTypes | None = None,

        group_keys: bool = False,

    ) -> Resampler:

        

        from pandas.core.resample import get_resampler



        if convention is not lib.no_default:

                                           

            warnings.warn(

                f"The 'convention' keyword in {type(self).__name__}.resample is "

                "deprecated and will be removed in a future version. "

                "Explicitly cast PeriodIndex to DatetimeIndex before resampling "

                "instead.",

                FutureWarning,

                stacklevel=find_stack_level(),

            )

        else:

            convention = "start"



        return get_resampler(

            cast("Series | DataFrame", self),

            freq=rule,

            label=label,

            closed=closed,

            convention=convention,

            key=on,

            level=level,

            origin=origin,

            offset=offset,

            group_keys=group_keys,

        )



    @final

    def rank(

        self,

        axis: Axis = 0,

        method: Literal["average", "min", "max", "first", "dense"] = "average",

        numeric_only: bool = False,

        na_option: Literal["keep", "top", "bottom"] = "keep",

        ascending: bool = True,

        pct: bool = False,

    ) -> Self:

        

        axis_int = self._get_axis_number(axis)



        if na_option not in {"keep", "top", "bottom"}:

            msg = "na_option must be one of 'keep', 'top', or 'bottom'"

            raise ValueError(msg)



        def ranker(data):

            if data.ndim == 2:

                                                    

                values = data.values

            else:

                                                 

                values = data._values



            if isinstance(values, ExtensionArray):

                ranks = values._rank(

                    axis=axis_int,

                    method=method,

                    ascending=ascending,

                    na_option=na_option,

                    pct=pct,

                )

            else:

                ranks = algos.rank(

                    values,

                    axis=axis_int,

                    method=method,

                    ascending=ascending,

                    na_option=na_option,

                    pct=pct,

                )



            ranks_obj = self._constructor(ranks, **data._construct_axes_dict())

            return ranks_obj.__finalize__(self, method="rank")



        if numeric_only:

            if self.ndim == 1 and not is_numeric_dtype(self.dtype):

                          

                raise TypeError(

                    "Series.rank does not allow numeric_only=True with "

                    "non-numeric dtype."

                )

            data = self._get_numeric_data()

        else:

            data = self



        return ranker(data)



    @doc(_shared_docs["compare"], klass=_shared_doc_kwargs["klass"])

    def compare(

        self,

        other: Self,

        align_axis: Axis = 1,

        keep_shape: bool = False,

        keep_equal: bool = False,

        result_names: Suffixes = ("self", "other"),

    ):

        if type(self) is not type(other):

            cls_self, cls_other = type(self).__name__, type(other).__name__

            raise TypeError(

                f"can only compare '{cls_self}' (not '{cls_other}') with '{cls_self}'"

            )



                                                             

        mask = ~((self == other) | (self.isna() & other.isna()))                          

        mask.fillna(True, inplace=True)



        if not keep_equal:

            self = self.where(mask)

            other = other.where(mask)



        if not keep_shape:

            if isinstance(self, ABCDataFrame):

                cmask = mask.any()

                rmask = mask.any(axis=1)

                self = self.loc[rmask, cmask]

                other = other.loc[rmask, cmask]

            else:

                self = self[mask]

                other = other[mask]

        if not isinstance(result_names, tuple):

            raise TypeError(

                f"Passing 'result_names' as a {type(result_names)} is not "

                "supported. Provide 'result_names' as a tuple instead."

            )



        if align_axis in (1, "columns"):                             

            axis = 1

        else:

            axis = self._get_axis_number(align_axis)



                                                                      

                                     

        diff = concat(

            [self, other],                           

            axis=axis,

            keys=result_names,

        )



        if axis >= self.ndim:

                                                                

                                                                       

            return diff



        ax = diff._get_axis(axis)

        ax_names = np.array(ax.names)



                                                         

        ax.names = np.arange(len(ax_names))



                                         

        order = list(range(1, ax.nlevels)) + [0]

        if isinstance(diff, ABCDataFrame):

            diff = diff.reorder_levels(order, axis=axis)

        else:

            diff = diff.reorder_levels(order)



                                          

        diff._get_axis(axis=axis).names = ax_names[order]



                                               

        indices = (

            np.arange(diff.shape[axis])

            .reshape([2, diff.shape[axis] // 2])

            .T.reshape(-1)

        )

        diff = diff.take(indices, axis=axis)



        return diff



    @final

    @doc(

        klass=_shared_doc_kwargs["klass"],

        axes_single_arg=_shared_doc_kwargs["axes_single_arg"],

    )

    def align(

        self,

        other: NDFrameT,

        join: AlignJoin = "outer",

        axis: Axis | None = None,

        level: Level | None = None,

        copy: bool | lib.NoDefault = lib.no_default,

        fill_value: Hashable | None = None,

    ) -> tuple[Self, NDFrameT]:

        

        self._check_copy_deprecation(copy)



        _right: DataFrame | Series

        if axis is not None:

            axis = self._get_axis_number(axis)

        if isinstance(other, ABCDataFrame):

            left, _right, join_index = self._align_frame(

                other,

                join=join,

                axis=axis,

                level=level,

                fill_value=fill_value,

            )



        elif isinstance(other, ABCSeries):

            left, _right, join_index = self._align_series(

                other,

                join=join,

                axis=axis,

                level=level,

                fill_value=fill_value,

            )

        else:                    

            raise TypeError(f"unsupported type: {type(other)}")



        right = cast(NDFrameT, _right)

        if self.ndim == 1 or axis == 0:

                                                                                 

                                                 

            if isinstance(left.index.dtype, DatetimeTZDtype):

                if left.index.tz != right.index.tz:

                    if join_index is not None:

                                                                              

                                              

                        left = left.copy(deep=False)

                        right = right.copy(deep=False)

                        left.index = join_index

                        right.index = join_index



        left = left.__finalize__(self)

        right = right.__finalize__(other)

        return left, right



    @final

    def _align_frame(

        self,

        other: DataFrame,

        join: AlignJoin = "outer",

        axis: Axis | None = None,

        level=None,

        fill_value=None,

    ) -> tuple[Self, DataFrame, Index | None]:

                  

        join_index, join_columns = None, None

        ilidx, iridx = None, None

        clidx, cridx = None, None



        is_series = isinstance(self, ABCSeries)



        if (axis is None or axis == 0) and not self.index.equals(other.index):

            join_index, ilidx, iridx = self.index.join(

                other.index, how=join, level=level, return_indexers=True

            )



        if (

            (axis is None or axis == 1)

            and not is_series

            and not self.columns.equals(other.columns)

        ):

            join_columns, clidx, cridx = self.columns.join(

                other.columns, how=join, level=level, return_indexers=True

            )



        if is_series:

            reindexers = {0: [join_index, ilidx]}

        else:

            reindexers = {0: [join_index, ilidx], 1: [join_columns, clidx]}



        left = self._reindex_with_indexers(

            reindexers, fill_value=fill_value, allow_dups=True

        )

                                        

        right = other._reindex_with_indexers(

            {0: [join_index, iridx], 1: [join_columns, cridx]},

            fill_value=fill_value,

            allow_dups=True,

        )

        return left, right, join_index



    @final

    def _align_series(

        self,

        other: Series,

        join: AlignJoin = "outer",

        axis: Axis | None = None,

        level=None,

        fill_value=None,

    ) -> tuple[Self, Series, Index | None]:

        is_series = isinstance(self, ABCSeries)



        if (not is_series and axis is None) or axis not in [None, 0, 1]:

            raise ValueError("Must specify axis=0 or 1")



        if is_series and axis == 1:

            raise ValueError("cannot align series to a series other than axis 0")



                                                             

        if not axis:

                   

            if self.index.equals(other.index):

                join_index, lidx, ridx = None, None, None

            else:

                join_index, lidx, ridx = self.index.join(

                    other.index, how=join, level=level, return_indexers=True

                )



            if is_series:

                left = self._reindex_indexer(join_index, lidx)

            elif lidx is None or join_index is None:

                left = self.copy(deep=False)

            else:

                new_mgr = self._mgr.reindex_indexer(join_index, lidx, axis=1)

                left = self._constructor_from_mgr(new_mgr, axes=new_mgr.axes)



            right = other._reindex_indexer(join_index, ridx)



        else:

                              

            fdata = self._mgr

            join_index = self.axes[1]

            lidx, ridx = None, None

            if not join_index.equals(other.index):

                join_index, lidx, ridx = join_index.join(

                    other.index, how=join, level=level, return_indexers=True

                )



            if lidx is not None:

                bm_axis = self._get_block_manager_axis(1)

                fdata = fdata.reindex_indexer(join_index, lidx, axis=bm_axis)



            left = self._constructor_from_mgr(fdata, axes=fdata.axes)



            right = other._reindex_indexer(join_index, ridx)



              

        fill_na = notna(fill_value)

        if fill_na:

            left = left.fillna(fill_value)

            right = right.fillna(fill_value)



        return left, right, join_index



    @overload

    def _where(

        self,

        cond,

        other=...,

        *,

        inplace: Literal[False] = ...,

        axis: Axis | None = ...,

        level=...,

    ) -> Self: ...



    @overload

    def _where(

        self,

        cond,

        other=...,

        *,

        inplace: Literal[True],

        axis: Axis | None = ...,

        level=...,

    ) -> None: ...



    @overload

    def _where(

        self,

        cond,

        other=...,

        *,

        inplace: bool,

        axis: Axis | None = ...,

        level=...,

    ) -> Self | None: ...



    @final

    def _where(

        self,

        cond,

        other=lib.no_default,

        *,

        inplace: bool = False,

        axis: Axis | None = None,

        level=None,

    ) -> Self | None:

        

        inplace = validate_bool_kwarg(inplace, "inplace")



        if axis is not None:

            axis = self._get_axis_number(axis)



                                                

        cond = common.apply_if_callable(cond, self)

        if isinstance(cond, NDFrame):

                                                        

            if cond.ndim == 1 and self.ndim == 2:

                cond = cond._constructor_expanddim(

                    dict.fromkeys(range(len(self.columns)), cond),

                    copy=False,

                )

                cond.columns = self.columns

            cond = cond.align(self, join="right")[0]

        else:

            if not hasattr(cond, "shape"):

                cond = np.asanyarray(cond)

            if cond.shape != self.shape:

                raise ValueError("Array conditional must be same shape as self")

            cond = self._constructor(cond, **self._construct_axes_dict(), copy=False)



                                  

        fill_value = bool(inplace)

        cond = cond.fillna(fill_value)

        cond = cond.infer_objects()



        msg = "Boolean array expected for the condition, not {dtype}"



        if not cond.empty:

            if not isinstance(cond, ABCDataFrame):

                                                      

                if not is_bool_dtype(cond):

                    raise TypeError(msg.format(dtype=cond.dtype))

            else:

                for block in cond._mgr.blocks:

                    if not is_bool_dtype(block.dtype):

                        raise TypeError(msg.format(dtype=block.dtype))

                if cond._mgr.any_extension_types:

                                                                       

                    cond = cond._constructor(

                        cond.to_numpy(dtype=bool, na_value=fill_value),

                        **cond._construct_axes_dict(),

                    )

        else:

                                                                               

            cond = cond.astype(bool)



        cond = -cond if inplace else cond

        cond = cond.reindex(self._info_axis, axis=self._info_axis_number)



                                 

        if isinstance(other, NDFrame):

                           

            if other.ndim <= self.ndim:

                                                            

                other = self.align(

                    other,

                    join="left",

                    axis=axis,

                    level=level,

                    fill_value=None,

                )[1]



                                                                       

                if axis is None and not other._indexed_same(self):

                    raise InvalidIndexError



                if other.ndim < self.ndim:

                    other = other._values

                    if isinstance(other, np.ndarray):

                                                                                   

                        if axis == 0:

                            other = np.reshape(other, (-1, 1))

                        elif axis == 1:

                            other = np.reshape(other, (1, -1))



                        other = np.broadcast_to(other, self.shape)

                    else:

                                                                                  

                        if axis == 0:

                            res_cols = [

                                self.iloc[:, i]._where(

                                    cond.iloc[:, i],

                                    other,

                                )

                                for i in range(self.shape[1])

                            ]

                        elif axis == 1:

                                                                                   

                            res_cols = [

                                self.iloc[:, i]._where(

                                    cond.iloc[:, i],

                                    other[i : i + 1].repeat(len(self)),

                                )

                                for i in range(self.shape[1])

                            ]

                        res = self._constructor(dict(enumerate(res_cols)))

                        res.index = self.index

                        res.columns = self.columns

                        if inplace:

                            return self._update_inplace(res)

                        return res.__finalize__(self)



                                       

            else:

                raise NotImplementedError(

                    "cannot align with a higher dimensional NDFrame"

                )



        elif not isinstance(other, (MultiIndex, NDFrame)):

                                             

            other = extract_array(other, extract_numpy=True)



        if isinstance(other, (np.ndarray, ExtensionArray)):

            if other.shape != self.shape:

                if self.ndim != 1:

                                                       

                                                                                  

                                                                        

                                            

                    raise ValueError(

                        "other must be the same shape as self when an ndarray"

                    )



                                                                             

            else:

                other = self._constructor(

                    other, **self._construct_axes_dict(), copy=False

                )



        if axis is None:

            axis = 0



        if self.ndim == getattr(other, "ndim", 0):

            align = True

        else:

            align = self._get_axis_number(axis) == 1



        if inplace:

                                                                       

                                           



            new_data = self._mgr.putmask(mask=cond, new=other, align=align)

            result = self._constructor_from_mgr(new_data, axes=new_data.axes)

            return self._update_inplace(result)



        else:

            new_data = self._mgr.where(

                other=other,

                cond=cond,

                align=align,

            )

            result = self._constructor_from_mgr(new_data, axes=new_data.axes)

            return result.__finalize__(self)



    @overload

    def where(

        self,

        cond,

        other=...,

        *,

        inplace: Literal[False] = ...,

        axis: Axis | None = ...,

        level: Level = ...,

    ) -> Self: ...



    @overload

    def where(

        self,

        cond,

        other=...,

        *,

        inplace: Literal[True],

        axis: Axis | None = ...,

        level: Level = ...,

    ) -> None: ...



    @overload

    def where(

        self,

        cond,

        other=...,

        *,

        inplace: bool = ...,

        axis: Axis | None = ...,

        level: Level = ...,

    ) -> Self | None: ...



    @final

    @doc(

        klass=_shared_doc_kwargs["klass"],

        cond="True",

        cond_rev="False",

        name="where",

        name_other="mask",

    )

    def where(

        self,

        cond,

        other=np.nan,

        *,

        inplace: bool = False,

        axis: Axis | None = None,

        level: Level | None = None,

    ) -> Self | None:

        

        inplace = validate_bool_kwarg(inplace, "inplace")

        if inplace:

            if not PYPY:

                if sys.getrefcount(self) <= REF_COUNT:

                    warnings.warn(

                        _chained_assignment_method_msg,

                        ChainedAssignmentError,

                        stacklevel=2,

                    )



        other = common.apply_if_callable(other, self)

        return self._where(cond, other, inplace=inplace, axis=axis, level=level)



    @overload

    def mask(

        self,

        cond,

        other=...,

        *,

        inplace: Literal[False] = ...,

        axis: Axis | None = ...,

        level: Level = ...,

    ) -> Self: ...



    @overload

    def mask(

        self,

        cond,

        other=...,

        *,

        inplace: Literal[True],

        axis: Axis | None = ...,

        level: Level = ...,

    ) -> None: ...



    @overload

    def mask(

        self,

        cond,

        other=...,

        *,

        inplace: bool = ...,

        axis: Axis | None = ...,

        level: Level = ...,

    ) -> Self | None: ...



    @final

    @doc(

        where,

        klass=_shared_doc_kwargs["klass"],

        cond="False",

        cond_rev="True",

        name="mask",

        name_other="where",

    )

    def mask(

        self,

        cond,

        other=lib.no_default,

        *,

        inplace: bool = False,

        axis: Axis | None = None,

        level: Level | None = None,

    ) -> Self | None:

        inplace = validate_bool_kwarg(inplace, "inplace")

        if inplace:

            if not PYPY:

                if sys.getrefcount(self) <= REF_COUNT:

                    warnings.warn(

                        _chained_assignment_method_msg,

                        ChainedAssignmentError,

                        stacklevel=2,

                    )



        cond = common.apply_if_callable(cond, self)

        other = common.apply_if_callable(other, self)



                      

        if not hasattr(cond, "__invert__"):

            cond = np.array(cond)



        return self._where(

            ~cond,

            other=other,

            inplace=inplace,

            axis=axis,

            level=level,

        )



    @doc(klass=_shared_doc_kwargs["klass"])

    def shift(

        self,

        periods: int | Sequence[int] = 1,

        freq=None,

        axis: Axis = 0,

        fill_value: Hashable = lib.no_default,

        suffix: str | None = None,

    ) -> Self | DataFrame:

        

        axis = self._get_axis_number(axis)



        if freq is not None and fill_value is not lib.no_default:

                      

            raise ValueError(

                "Passing a 'freq' together with a 'fill_value' is not allowed."

            )



        if periods == 0:

            return self.copy(deep=False)



        if is_list_like(periods) and isinstance(self, ABCSeries):

            return self.to_frame().shift(

                periods=periods, freq=freq, axis=axis, fill_value=fill_value

            )

        periods = cast(int, periods)



        if freq is None:

                                                              

            axis = self._get_axis_number(axis)

            assert axis == 0                                              

            new_data = self._mgr.shift(periods=periods, fill_value=fill_value)

            return self._constructor_from_mgr(

                new_data, axes=new_data.axes

            ).__finalize__(self, method="shift")



        return self._shift_with_freq(periods, axis, freq)



    @final

    def _shift_with_freq(self, periods: int, axis: int, freq) -> Self:

                           

                                                           

        index = self._get_axis(axis)



        if freq == "infer":

            freq = getattr(index, "freq", None)



            if freq is None:

                freq = getattr(index, "inferred_freq", None)



            if freq is None:

                msg = "Freq was not set in the index hence cannot be inferred"

                raise ValueError(msg)



        elif isinstance(freq, str):

            is_period = isinstance(index, PeriodIndex)

            freq = to_offset(freq, is_period=is_period)



        if isinstance(index, PeriodIndex):

            orig_freq = to_offset(index.freq)

            if freq != orig_freq:

                assert orig_freq is not None            

                raise ValueError(

                    f"Given freq {PeriodDtype(freq)._freqstr} "

                    f"does not match PeriodIndex freq "

                    f"{PeriodDtype(orig_freq)._freqstr}"

                )

            new_ax: Index = index.shift(periods)

        else:

            new_ax = index.shift(periods, freq)



        result = self.set_axis(new_ax, axis=axis)

        return result.__finalize__(self, method="shift")



    @final

    def truncate(

        self,

        before=None,

        after=None,

        axis: Axis | None = None,

        copy: bool | lib.NoDefault = lib.no_default,

    ) -> Self:

        

        self._check_copy_deprecation(copy)



        if axis is None:

            axis = 0

        axis = self._get_axis_number(axis)

        ax = self._get_axis(axis)



                  

                                    

        if not ax.is_monotonic_increasing and not ax.is_monotonic_decreasing:

            raise ValueError("truncate requires a sorted index")



                                                              

                            

        if ax._is_all_dates:

            from pandas.core.tools.datetimes import to_datetime



            before = to_datetime(before)

            after = to_datetime(after)



        if before is not None and after is not None and before > after:

            raise ValueError(f"Truncate: {after} must be after {before}")



        if len(ax) > 1 and ax.is_monotonic_decreasing and ax.nunique() > 1:

            before, after = after, before



        slicer = [slice(None, None)] * self._AXIS_LEN

        slicer[axis] = slice(before, after)

        result = self.loc[tuple(slicer)]



        if isinstance(ax, MultiIndex):

            setattr(result, self._get_axis_name(axis), ax.truncate(before, after))



        result = result.copy(deep=False)



        return result



    @final

    @doc(klass=_shared_doc_kwargs["klass"])

    def tz_convert(

        self,

        tz,

        axis: Axis = 0,

        level=None,

        copy: bool | lib.NoDefault = lib.no_default,

    ) -> Self:

        

        self._check_copy_deprecation(copy)

        axis = self._get_axis_number(axis)

        ax = self._get_axis(axis)



        def _tz_convert(ax, tz):

            if not hasattr(ax, "tz_convert"):

                if len(ax) > 0:

                    ax_name = self._get_axis_name(axis)

                    raise TypeError(

                        f"{ax_name} is not a valid DatetimeIndex or PeriodIndex"

                    )

                ax = DatetimeIndex([], tz=tz)

            else:

                ax = ax.tz_convert(tz)

            return ax



                                                              

                                     

        if isinstance(ax, MultiIndex):

            level = ax._get_level_number(level)

            new_level = _tz_convert(ax.levels[level], tz)

            ax = ax.set_levels(new_level, level=level)

        else:

            if level not in (None, 0, ax.name):

                raise ValueError(f"The level {level} is not valid")

            ax = _tz_convert(ax, tz)



        result = self.copy(deep=False)

        result = result.set_axis(ax, axis=axis)

        return result.__finalize__(self, method="tz_convert")



    @final

    @doc(klass=_shared_doc_kwargs["klass"])

    def tz_localize(

        self,

        tz,

        axis: Axis = 0,

        level=None,

        copy: bool | lib.NoDefault = lib.no_default,

        ambiguous: TimeAmbiguous = "raise",

        nonexistent: TimeNonexistent = "raise",

    ) -> Self:

        

        self._check_copy_deprecation(copy)

        nonexistent_options = ("raise", "NaT", "shift_forward", "shift_backward")

        if nonexistent not in nonexistent_options and not isinstance(

            nonexistent, dt.timedelta

        ):

            raise ValueError(

                "The nonexistent argument must be one of 'raise', "

                "'NaT', 'shift_forward', 'shift_backward' or "

                "a timedelta object"

            )



        axis = self._get_axis_number(axis)

        ax = self._get_axis(axis)



        def _tz_localize(ax, tz, ambiguous, nonexistent):

            if not hasattr(ax, "tz_localize"):

                if len(ax) > 0:

                    ax_name = self._get_axis_name(axis)

                    raise TypeError(

                        f"{ax_name} is not a valid DatetimeIndex or PeriodIndex"

                    )

                ax = DatetimeIndex([], tz=tz)

            else:

                ax = ax.tz_localize(tz, ambiguous=ambiguous, nonexistent=nonexistent)

            return ax



                                                              

                                     

        if isinstance(ax, MultiIndex):

            level = ax._get_level_number(level)

            new_level = _tz_localize(ax.levels[level], tz, ambiguous, nonexistent)

            ax = ax.set_levels(new_level, level=level)

        else:

            if level not in (None, 0, ax.name):

                raise ValueError(f"The level {level} is not valid")

            ax = _tz_localize(ax, tz, ambiguous, nonexistent)



        result = self.copy(deep=False)

        result = result.set_axis(ax, axis=axis)

        return result.__finalize__(self, method="tz_localize")



                                                                            

                     



    @final

    def describe(

        self,

        percentiles=None,

        include=None,

        exclude=None,

    ) -> Self:

        

        return describe_ndframe(

            obj=self,

            include=include,

            exclude=exclude,

            percentiles=percentiles,

        ).__finalize__(self, method="describe")



    @final

    def pct_change(

        self,

        periods: int = 1,

        fill_method: None = None,

        freq=None,

        **kwargs,

    ) -> Self:

        

                  

        if fill_method is not None:

            raise ValueError(f"fill_method must be None; got {fill_method=}.")



        axis = self._get_axis_number(kwargs.pop("axis", "index"))

        shifted = self.shift(periods=periods, freq=freq, axis=axis, **kwargs)

                                                      

        rs = self / shifted - 1                          

        if freq is not None:

                                                                           

                                                   

            rs = rs.loc[~rs.index.duplicated()]

            rs = rs.reindex_like(self)

        return rs.__finalize__(self, method="pct_change")



    @final

    def _logical_func(

        self,

        name: str,

        func,

        axis: Axis | None = 0,

        bool_only: bool = False,

        skipna: bool = True,

        **kwargs,

    ) -> Series | bool:

        nv.validate_logical_func((), kwargs, fname=name)

        validate_bool_kwarg(skipna, "skipna", none_allowed=False)



        if self.ndim > 1 and axis is None:

                                                                                      

            res = self._logical_func(

                name, func, axis=0, bool_only=bool_only, skipna=skipna, **kwargs

            )

                                                                                    

            return res._logical_func(                            

                name, func, skipna=skipna, **kwargs

            )

        elif axis is None:

            axis = 0



        if (

            self.ndim > 1

            and axis == 1

            and len(self._mgr.blocks) > 1

                                                 

            and all(block.values.ndim == 2 for block in self._mgr.blocks)

            and not kwargs

        ):

                                                               

            obj = self

            if bool_only:

                obj = self._get_bool_data()

            return obj._reduce_axis1(name, func, skipna=skipna)



        return self._reduce(

            func,

            name=name,

            axis=axis,

            skipna=skipna,

            numeric_only=bool_only,

            filter_type="bool",

        )



    def any(

        self,

        *,

        axis: Axis | None = 0,

        bool_only: bool = False,

        skipna: bool = True,

        **kwargs,

    ) -> Series | bool:

        return self._logical_func(

            "any", nanops.nanany, axis, bool_only, skipna, **kwargs

        )



    def all(

        self,

        *,

        axis: Axis = 0,

        bool_only: bool = False,

        skipna: bool = True,

        **kwargs,

    ) -> Series | bool:

        return self._logical_func(

            "all", nanops.nanall, axis, bool_only, skipna, **kwargs

        )



    @final

    def _accum_func(

        self,

        name: str,

        func,

        axis: Axis | None = None,

        skipna: bool = True,

        *args,

        **kwargs,

    ):

        skipna = nv.validate_cum_func_with_skipna(skipna, args, kwargs, name)

        if axis is None:

            axis = 0

        else:

            axis = self._get_axis_number(axis)



        if axis == 1:

            return self.T._accum_func(

                name,

                func,

                axis=0,

                skipna=skipna,

                *args,              

                **kwargs,

            ).T



        def block_accum_func(blk_values):

            values = blk_values.T if hasattr(blk_values, "T") else blk_values



            result: np.ndarray | ExtensionArray

            if isinstance(values, ExtensionArray):

                result = values._accumulate(name, skipna=skipna, **kwargs)

            else:

                result = nanops.na_accum_func(values, func, skipna=skipna)



            result = result.T if hasattr(result, "T") else result

            return result



        result = self._mgr.apply(block_accum_func)



        return self._constructor_from_mgr(result, axes=result.axes).__finalize__(

            self, method=name

        )



    def cummax(self, axis: Axis = 0, skipna: bool = True, *args, **kwargs) -> Self:

        return self._accum_func(

            "cummax", np.maximum.accumulate, axis, skipna, *args, **kwargs

        )



    def cummin(self, axis: Axis = 0, skipna: bool = True, *args, **kwargs) -> Self:

        return self._accum_func(

            "cummin", np.minimum.accumulate, axis, skipna, *args, **kwargs

        )



    def cumsum(self, axis: Axis = 0, skipna: bool = True, *args, **kwargs) -> Self:

        return self._accum_func("cumsum", np.cumsum, axis, skipna, *args, **kwargs)



    def cumprod(self, axis: Axis = 0, skipna: bool = True, *args, **kwargs) -> Self:

        return self._accum_func("cumprod", np.cumprod, axis, skipna, *args, **kwargs)



    @final

    def _stat_function_ddof(

        self,

        name: str,

        func,

        axis: Axis | None = 0,

        skipna: bool = True,

        ddof: int = 1,

        numeric_only: bool = False,

        **kwargs,

    ) -> Series | float:

        nv.validate_stat_ddof_func((), kwargs, fname=name)

        validate_bool_kwarg(skipna, "skipna", none_allowed=False)



        return self._reduce(

            func, name, axis=axis, numeric_only=numeric_only, skipna=skipna, ddof=ddof

        )



    def sem(

        self,

        *,

        axis: Axis | None = 0,

        skipna: bool = True,

        ddof: int = 1,

        numeric_only: bool = False,

        **kwargs,

    ) -> Series | float:

        return self._stat_function_ddof(

            "sem", nanops.nansem, axis, skipna, ddof, numeric_only, **kwargs

        )



    def var(

        self,

        *,

        axis: Axis | None = 0,

        skipna: bool = True,

        ddof: int = 1,

        numeric_only: bool = False,

        **kwargs,

    ) -> Series | float:

        return self._stat_function_ddof(

            "var", nanops.nanvar, axis, skipna, ddof, numeric_only, **kwargs

        )



    def std(

        self,

        *,

        axis: Axis | None = 0,

        skipna: bool = True,

        ddof: int = 1,

        numeric_only: bool = False,

        **kwargs,

    ) -> Series | float:

        return self._stat_function_ddof(

            "std", nanops.nanstd, axis, skipna, ddof, numeric_only, **kwargs

        )



    @final

    def _stat_function(

        self,

        name: str,

        func,

        axis: Axis | None = 0,

        skipna: bool = True,

        numeric_only: bool = False,

        **kwargs,

    ):

        assert name in ["median", "mean", "min", "max", "kurt", "skew"], name

        nv.validate_func(name, (), kwargs)



        validate_bool_kwarg(skipna, "skipna", none_allowed=False)



        return self._reduce(

            func, name=name, axis=axis, skipna=skipna, numeric_only=numeric_only

        )



    def min(

        self,

        *,

        axis: Axis | None = 0,

        skipna: bool = True,

        numeric_only: bool = False,

        **kwargs,

    ):

        return self._stat_function(

            "min",

            nanops.nanmin,

            axis,

            skipna,

            numeric_only,

            **kwargs,

        )



    def max(

        self,

        *,

        axis: Axis | None = 0,

        skipna: bool = True,

        numeric_only: bool = False,

        **kwargs,

    ):

        return self._stat_function(

            "max",

            nanops.nanmax,

            axis,

            skipna,

            numeric_only,

            **kwargs,

        )



    def mean(

        self,

        *,

        axis: Axis | None = 0,

        skipna: bool = True,

        numeric_only: bool = False,

        **kwargs,

    ) -> Series | float:

        return self._stat_function(

            "mean", nanops.nanmean, axis, skipna, numeric_only, **kwargs

        )



    def median(

        self,

        *,

        axis: Axis | None = 0,

        skipna: bool = True,

        numeric_only: bool = False,

        **kwargs,

    ) -> Series | float:

        return self._stat_function(

            "median", nanops.nanmedian, axis, skipna, numeric_only, **kwargs

        )



    def skew(

        self,

        *,

        axis: Axis | None = 0,

        skipna: bool = True,

        numeric_only: bool = False,

        **kwargs,

    ) -> Series | float:

        return self._stat_function(

            "skew", nanops.nanskew, axis, skipna, numeric_only, **kwargs

        )



    def kurt(

        self,

        *,

        axis: Axis | None = 0,

        skipna: bool = True,

        numeric_only: bool = False,

        **kwargs,

    ) -> Series | float:

        return self._stat_function(

            "kurt", nanops.nankurt, axis, skipna, numeric_only, **kwargs

        )



    kurtosis = kurt



    @final

    def _min_count_stat_function(

        self,

        name: str,

        func,

        axis: Axis | None = 0,

        skipna: bool = True,

        numeric_only: bool = False,

        min_count: int = 0,

        **kwargs,

    ):

        assert name in ["sum", "prod"], name

        nv.validate_func(name, (), kwargs)



        validate_bool_kwarg(skipna, "skipna", none_allowed=False)



        return self._reduce(

            func,

            name=name,

            axis=axis,

            skipna=skipna,

            numeric_only=numeric_only,

            min_count=min_count,

        )



    def sum(

        self,

        *,

        axis: Axis | None = 0,

        skipna: bool = True,

        numeric_only: bool = False,

        min_count: int = 0,

        **kwargs,

    ):

        return self._min_count_stat_function(

            "sum", nanops.nansum, axis, skipna, numeric_only, min_count, **kwargs

        )



    def prod(

        self,

        *,

        axis: Axis | None = 0,

        skipna: bool = True,

        numeric_only: bool = False,

        min_count: int = 0,

        **kwargs,

    ):

        return self._min_count_stat_function(

            "prod",

            nanops.nanprod,

            axis,

            skipna,

            numeric_only,

            min_count,

            **kwargs,

        )



    product = prod



    @final

    @doc(Rolling)

    def rolling(

        self,

        window: int | dt.timedelta | str | BaseOffset | BaseIndexer,

        min_periods: int | None = None,

        center: bool = False,

        win_type: str | None = None,

        on: str | None = None,

        closed: IntervalClosedType | None = None,

        step: int | None = None,

        method: str = "single",

    ) -> Window | Rolling:

        if win_type is not None:

            return Window(

                self,

                window=window,

                min_periods=min_periods,

                center=center,

                win_type=win_type,

                on=on,

                closed=closed,

                step=step,

                method=method,

            )



        return Rolling(

            self,

            window=window,

            min_periods=min_periods,

            center=center,

            win_type=win_type,

            on=on,

            closed=closed,

            step=step,

            method=method,

        )



    @final

    @doc(Expanding)

    def expanding(

        self,

        min_periods: int = 1,

        method: Literal["single", "table"] = "single",

    ) -> Expanding:

        return Expanding(self, min_periods=min_periods, method=method)



    @final

    @doc(ExponentialMovingWindow)

    def ewm(

        self,

        com: float | None = None,

        span: float | None = None,

        halflife: float | TimedeltaConvertibleTypes | None = None,

        alpha: float | None = None,

        min_periods: int | None = 0,

        adjust: bool = True,

        ignore_na: bool = False,

        times: np.ndarray | DataFrame | Series | None = None,

        method: Literal["single", "table"] = "single",

    ) -> ExponentialMovingWindow:

        return ExponentialMovingWindow(

            self,

            com=com,

            span=span,

            halflife=halflife,

            alpha=alpha,

            min_periods=min_periods,

            adjust=adjust,

            ignore_na=ignore_na,

            times=times,

            method=method,

        )



                                                                            

                        



    @final

    def _inplace_method(self, other, op) -> Self:

        

        result = op(self, other)



                                                            

                                 

        self._update_inplace(result.reindex_like(self))

        return self



    @final

    def __iadd__(self, other) -> Self:

                                                                      

        return self._inplace_method(other, type(self).__add__)                          



    @final

    def __isub__(self, other) -> Self:

                                                                      

        return self._inplace_method(other, type(self).__sub__)                          



    @final

    def __imul__(self, other) -> Self:

                                                                      

        return self._inplace_method(other, type(self).__mul__)                          



    @final

    def __itruediv__(self, other) -> Self:

                                                                      

        return self._inplace_method(

            other,

            type(self).__truediv__,                          

        )



    @final

    def __ifloordiv__(self, other) -> Self:

                                                                       

        return self._inplace_method(

            other,

            type(self).__floordiv__,                          

        )



    @final

    def __imod__(self, other) -> Self:

                                                                      

        return self._inplace_method(other, type(self).__mod__)                          



    @final

    def __ipow__(self, other) -> Self:

                                                                       

        return self._inplace_method(other, type(self).__pow__)                          



    @final

    def __iand__(self, other) -> Self:

                                                                      

        return self._inplace_method(other, type(self).__and__)                          



    @final

    def __ior__(self, other) -> Self:

        return self._inplace_method(other, type(self).__or__)



    @final

    def __ixor__(self, other) -> Self:

                                                                      

        return self._inplace_method(other, type(self).__xor__)                          



                                                                            

                  



    @final

    def _find_valid_index(self, *, how: str) -> Hashable:

        

        is_valid = self.notna().values

        idxpos = find_valid_index(how=how, is_valid=is_valid)

        if idxpos is None:

            return None

        return self.index[idxpos]



    @final

    @doc(position="first", klass=_shared_doc_kwargs["klass"])

    def first_valid_index(self) -> Hashable:

        

        return self._find_valid_index(how="first")



    @final

    @doc(first_valid_index, position="last", klass=_shared_doc_kwargs["klass"])

    def last_valid_index(self) -> Hashable:

        return self._find_valid_index(how="last")





_num_doc = """
{desc}

Parameters
----------
axis : {axis_descr}
    Axis for the function to be applied on.
    For `Series` this parameter is unused and defaults to 0.

    For DataFrames, specifying ``axis=None`` will apply the aggregation
    across both axes.

    .. versionadded:: 2.0.0

skipna : bool, default True
    Exclude NA/null values when computing the result.
numeric_only : bool, default False
    Include only float, int, boolean columns.

{min_count}\
**kwargs
    Additional keyword arguments to be passed to the function.

Returns
-------
{name1} or scalar\

    Value containing the calculation referenced in the description.\
{see_also}\
{examples}
"""



_sum_prod_doc = """
{desc}

Parameters
----------
axis : {axis_descr}
    Axis for the function to be applied on.
    For `Series` this parameter is unused and defaults to 0.

    .. warning::

        The behavior of DataFrame.{name} with ``axis=None`` is deprecated,
        in a future version this will reduce over both axes and return a scalar
        To retain the old behavior, pass axis=0 (or do not pass axis).

    .. versionadded:: 2.0.0

skipna : bool, default True
    Exclude NA/null values when computing the result.
numeric_only : bool, default False
    Include only float, int, boolean columns. Not implemented for Series.

{min_count}\
**kwargs
    Additional keyword arguments to be passed to the function.

Returns
-------
{name1} or scalar\

    Value containing the calculation referenced in the description.\
{see_also}\
{examples}
"""



_num_ddof_doc = """
{desc}

Parameters
----------
axis : {axis_descr}
    For `Series` this parameter is unused and defaults to 0.

    .. warning::

        The behavior of DataFrame.{name} with ``axis=None`` is deprecated,
        in a future version this will reduce over both axes and return a scalar
        To retain the old behavior, pass axis=0 (or do not pass axis).

skipna : bool, default True
    Exclude NA/null values. If an entire row/column is NA, the result
    will be NA.
ddof : int, default 1
    Delta Degrees of Freedom. The divisor used in calculations is N - ddof,
    where N represents the number of elements.
numeric_only : bool, default False
    Include only float, int, boolean columns. Not implemented for Series.
**kwargs :
    Additional keywords have no effect but might be accepted
    for compatibility with NumPy.

Returns
-------
{name1} or {name2} (if level specified)
    {return_desc}

See Also
--------
{see_also}\
{notes}\
{examples}
"""



_sem_see_also = """\
scipy.stats.sem : Compute standard error of the mean.
{name2}.std : Return sample standard deviation over requested axis.
{name2}.var : Return unbiased variance over requested axis.
{name2}.mean : Return the mean of the values over the requested axis.
{name2}.median : Return the median of the values over the requested axis.
{name2}.mode : Return the mode(s) of the Series."""



_sem_return_desc = """\
Unbiased standard error of the mean over requested axis."""



_std_see_also = """\
numpy.std : Compute the standard deviation along the specified axis.
{name2}.var : Return unbiased variance over requested axis.
{name2}.sem : Return unbiased standard error of the mean over requested axis.
{name2}.mean : Return the mean of the values over the requested axis.
{name2}.median : Return the median of the values over the requested axis.
{name2}.mode : Return the mode(s) of the Series."""



_std_return_desc = """\
Standard deviation over requested axis."""



_std_notes = """

Notes
-----
To have the same behaviour as `numpy.std`, use `ddof=0` (instead of the
default `ddof=1`)"""



_std_examples = """

Examples
--------
>>> df = pd.DataFrame({'person_id': [0, 1, 2, 3],
...                    'age': [21, 25, 62, 43],
...                    'height': [1.61, 1.87, 1.49, 2.01]}
...                   ).set_index('person_id')
>>> df
           age  height
person_id
0           21    1.61
1           25    1.87
2           62    1.49
3           43    2.01

The standard deviation of the columns can be found as follows:

>>> df.std()
age       18.786076
height     0.237417
dtype: float64

Alternatively, `ddof=0` can be set to normalize by N instead of N-1:

>>> df.std(ddof=0)
age       16.269219
height     0.205609
dtype: float64"""



_var_examples = """

Examples
--------
>>> df = pd.DataFrame({'person_id': [0, 1, 2, 3],
...                    'age': [21, 25, 62, 43],
...                    'height': [1.61, 1.87, 1.49, 2.01]}
...                   ).set_index('person_id')
>>> df
           age  height
person_id
0           21    1.61
1           25    1.87
2           62    1.49
3           43    2.01

>>> df.var()
age       352.916667
height      0.056367
dtype: float64

Alternatively, ``ddof=0`` can be set to normalize by N instead of N-1:

>>> df.var(ddof=0)
age       264.687500
height      0.042275
dtype: float64"""



_bool_doc = """
{desc}

Parameters
----------
axis : {{0 or 'index', 1 or 'columns', None}}, default 0
    Indicate which axis or axes should be reduced. For `Series` this parameter
    is unused and defaults to 0.

    * 0 / 'index' : reduce the index, return a Series whose index is the
      original column labels.
    * 1 / 'columns' : reduce the columns, return a Series whose index is the
      original index.
    * None : reduce all axes, return a scalar.

bool_only : bool, default False
    Include only boolean columns. Not implemented for Series.
skipna : bool, default True
    Exclude NA/null values. If the entire row/column is NA and skipna is
    True, then the result will be {empty_value}, as for an empty row/column.
    If skipna is False, then NA are treated as True, because these are not
    equal to zero.
**kwargs : any, default None
    Additional keywords have no effect but might be accepted for
    compatibility with NumPy.

Returns
-------
{name2} or {name1}
    If axis=None, then a scalar boolean is returned.
    Otherwise a Series is returned with index matching the index argument.

{see_also}
{examples}"""



_all_desc = """\
Return whether all elements are True, potentially over an axis.

Returns True unless there at least one element within a series or
along a Dataframe axis that is False or equivalent (e.g. zero or
empty)."""



_all_examples = """\
Examples
--------
**Series**

>>> pd.Series([True, True]).all()
True
>>> pd.Series([True, False]).all()
False
>>> pd.Series([], dtype="float64").all()
True
>>> pd.Series([np.nan]).all()
True
>>> pd.Series([np.nan]).all(skipna=False)
True

**DataFrames**

Create a DataFrame from a dictionary.

>>> df = pd.DataFrame({'col1': [True, True], 'col2': [True, False]})
>>> df
   col1   col2
0  True   True
1  True  False

Default behaviour checks if values in each column all return True.

>>> df.all()
col1     True
col2    False
dtype: bool

Specify ``axis='columns'`` to check if values in each row all return True.

>>> df.all(axis='columns')
0     True
1    False
dtype: bool

Or ``axis=None`` for whether every value is True.

>>> df.all(axis=None)
False
"""



_all_see_also = """\
See Also
--------
Series.all : Return True if all elements are True.
DataFrame.any : Return True if one (or more) elements are True.
"""



_cnum_pd_doc = """
Return cumulative {desc} over a DataFrame or Series axis.

Returns a DataFrame or Series of the same size containing the cumulative
{desc}.

Parameters
----------
axis : {{0 or 'index', 1 or 'columns'}}, default 0
    The index or the name of the axis. 0 is equivalent to None or 'index'.
    For `Series` this parameter is unused and defaults to 0.
skipna : bool, default True
    Exclude NA/null values. If an entire row/column is NA, the result
    will be NA.
numeric_only : bool, default False
    Include only float, int, boolean columns.
*args, **kwargs
    Additional keywords have no effect but might be accepted for
    compatibility with NumPy.

Returns
-------
{name1} or {name2}
    Return cumulative {desc} of {name1} or {name2}.

See Also
--------
core.window.expanding.Expanding.{accum_func_name} : Similar functionality
    but ignores ``NaN`` values.
{name2}.{accum_func_name} : Return the {desc} over
    {name2} axis.
{name2}.cummax : Return cumulative maximum over {name2} axis.
{name2}.cummin : Return cumulative minimum over {name2} axis.
{name2}.cumsum : Return cumulative sum over {name2} axis.
{name2}.cumprod : Return cumulative product over {name2} axis.

{examples}"""



_cnum_series_doc = """
Return cumulative {desc} over a DataFrame or Series axis.

Returns a DataFrame or Series of the same size containing the cumulative
{desc}.

Parameters
----------
axis : {{0 or 'index', 1 or 'columns'}}, default 0
    The index or the name of the axis. 0 is equivalent to None or 'index'.
    For `Series` this parameter is unused and defaults to 0.
skipna : bool, default True
    Exclude NA/null values. If an entire row/column is NA, the result
    will be NA.
*args, **kwargs
    Additional keywords have no effect but might be accepted for
    compatibility with NumPy.

Returns
-------
{name1} or {name2}
    Return cumulative {desc} of {name1} or {name2}.

See Also
--------
core.window.expanding.Expanding.{accum_func_name} : Similar functionality
    but ignores ``NaN`` values.
{name2}.{accum_func_name} : Return the {desc} over
    {name2} axis.
{name2}.cummax : Return cumulative maximum over {name2} axis.
{name2}.cummin : Return cumulative minimum over {name2} axis.
{name2}.cumsum : Return cumulative sum over {name2} axis.
{name2}.cumprod : Return cumulative product over {name2} axis.

{examples}"""



_cummin_examples = """\
Examples
--------
**Series**

>>> s = pd.Series([2, np.nan, 5, -1, 0])
>>> s
0    2.0
1    NaN
2    5.0
3   -1.0
4    0.0
dtype: float64

By default, NA values are ignored.

>>> s.cummin()
0    2.0
1    NaN
2    2.0
3   -1.0
4   -1.0
dtype: float64

To include NA values in the operation, use ``skipna=False``

>>> s.cummin(skipna=False)
0    2.0
1    NaN
2    NaN
3    NaN
4    NaN
dtype: float64

**DataFrame**

>>> df = pd.DataFrame([[2.0, 1.0],
...                    [3.0, np.nan],
...                    [1.0, 0.0]],
...                   columns=list('AB'))
>>> df
     A    B
0  2.0  1.0
1  3.0  NaN
2  1.0  0.0

By default, iterates over rows and finds the minimum
in each column. This is equivalent to ``axis=None`` or ``axis='index'``.

>>> df.cummin()
     A    B
0  2.0  1.0
1  2.0  NaN
2  1.0  0.0

To iterate over columns and find the minimum in each row,
use ``axis=1``

>>> df.cummin(axis=1)
     A    B
0  2.0  1.0
1  3.0  NaN
2  1.0  0.0
"""



_cumsum_examples = """\
Examples
--------
**Series**

>>> s = pd.Series([2, np.nan, 5, -1, 0])
>>> s
0    2.0
1    NaN
2    5.0
3   -1.0
4    0.0
dtype: float64

By default, NA values are ignored.

>>> s.cumsum()
0    2.0
1    NaN
2    7.0
3    6.0
4    6.0
dtype: float64

To include NA values in the operation, use ``skipna=False``

>>> s.cumsum(skipna=False)
0    2.0
1    NaN
2    NaN
3    NaN
4    NaN
dtype: float64

**DataFrame**

>>> df = pd.DataFrame([[2.0, 1.0],
...                    [3.0, np.nan],
...                    [1.0, 0.0]],
...                   columns=list('AB'))
>>> df
     A    B
0  2.0  1.0
1  3.0  NaN
2  1.0  0.0

By default, iterates over rows and finds the sum
in each column. This is equivalent to ``axis=None`` or ``axis='index'``.

>>> df.cumsum()
     A    B
0  2.0  1.0
1  5.0  NaN
2  6.0  1.0

To iterate over columns and find the sum in each row,
use ``axis=1``

>>> df.cumsum(axis=1)
     A    B
0  2.0  3.0
1  3.0  NaN
2  1.0  1.0
"""



_cumprod_examples = """\
Examples
--------
**Series**

>>> s = pd.Series([2, np.nan, 5, -1, 0])
>>> s
0    2.0
1    NaN
2    5.0
3   -1.0
4    0.0
dtype: float64

By default, NA values are ignored.

>>> s.cumprod()
0     2.0
1     NaN
2    10.0
3   -10.0
4    -0.0
dtype: float64

To include NA values in the operation, use ``skipna=False``

>>> s.cumprod(skipna=False)
0    2.0
1    NaN
2    NaN
3    NaN
4    NaN
dtype: float64

**DataFrame**

>>> df = pd.DataFrame([[2.0, 1.0],
...                    [3.0, np.nan],
...                    [1.0, 0.0]],
...                   columns=list('AB'))
>>> df
     A    B
0  2.0  1.0
1  3.0  NaN
2  1.0  0.0

By default, iterates over rows and finds the product
in each column. This is equivalent to ``axis=None`` or ``axis='index'``.

>>> df.cumprod()
     A    B
0  2.0  1.0
1  6.0  NaN
2  6.0  0.0

To iterate over columns and find the product in each row,
use ``axis=1``

>>> df.cumprod(axis=1)
     A    B
0  2.0  2.0
1  3.0  NaN
2  1.0  0.0
"""



_cummax_examples = """\
Examples
--------
**Series**

>>> s = pd.Series([2, np.nan, 5, -1, 0])
>>> s
0    2.0
1    NaN
2    5.0
3   -1.0
4    0.0
dtype: float64

By default, NA values are ignored.

>>> s.cummax()
0    2.0
1    NaN
2    5.0
3    5.0
4    5.0
dtype: float64

To include NA values in the operation, use ``skipna=False``

>>> s.cummax(skipna=False)
0    2.0
1    NaN
2    NaN
3    NaN
4    NaN
dtype: float64

**DataFrame**

>>> df = pd.DataFrame([[2.0, 1.0],
...                    [3.0, np.nan],
...                    [1.0, 0.0]],
...                   columns=list('AB'))
>>> df
     A    B
0  2.0  1.0
1  3.0  NaN
2  1.0  0.0

By default, iterates over rows and finds the maximum
in each column. This is equivalent to ``axis=None`` or ``axis='index'``.

>>> df.cummax()
     A    B
0  2.0  1.0
1  3.0  NaN
2  3.0  1.0

To iterate over columns and find the maximum in each row,
use ``axis=1``

>>> df.cummax(axis=1)
     A    B
0  2.0  2.0
1  3.0  NaN
2  1.0  1.0
"""



_any_see_also = """\
See Also
--------
numpy.any : Numpy version of this method.
Series.any : Return whether any element is True.
Series.all : Return whether all elements are True.
DataFrame.any : Return whether any element is True over requested axis.
DataFrame.all : Return whether all elements are True over requested axis.
"""



_any_desc = """\
Return whether any element is True, potentially over an axis.

Returns False unless there is at least one element within a series or
along a Dataframe axis that is True or equivalent (e.g. non-zero or
non-empty)."""



_any_examples = """\
Examples
--------
**Series**

For Series input, the output is a scalar indicating whether any element
is True.

>>> pd.Series([False, False]).any()
False
>>> pd.Series([True, False]).any()
True
>>> pd.Series([], dtype="float64").any()
False
>>> pd.Series([np.nan]).any()
False
>>> pd.Series([np.nan]).any(skipna=False)
True

**DataFrame**

Whether each column contains at least one True element (the default).

>>> df = pd.DataFrame({"A": [1, 2], "B": [0, 2], "C": [0, 0]})
>>> df
   A  B  C
0  1  0  0
1  2  2  0

>>> df.any()
A     True
B     True
C    False
dtype: bool

Aggregating over the columns.

>>> df = pd.DataFrame({"A": [True, False], "B": [1, 2]})
>>> df
       A  B
0   True  1
1  False  2

>>> df.any(axis='columns')
0    True
1    True
dtype: bool

>>> df = pd.DataFrame({"A": [True, False], "B": [1, 0]})
>>> df
       A  B
0   True  1
1  False  0

>>> df.any(axis='columns')
0    True
1    False
dtype: bool

Aggregating over the entire DataFrame with ``axis=None``.

>>> df.any(axis=None)
True

`any` for an empty DataFrame is an empty Series.

>>> pd.DataFrame([]).any()
Series([], dtype: bool)
"""



_shared_docs["stat_func_example"] = """

Examples
--------
>>> idx = pd.MultiIndex.from_arrays([
...     ['warm', 'warm', 'cold', 'cold'],
...     ['dog', 'falcon', 'fish', 'spider']],
...     names=['blooded', 'animal'])
>>> s = pd.Series([4, 2, 0, 8], name='legs', index=idx)
>>> s
blooded  animal
warm     dog       4
         falcon    2
cold     fish      0
         spider    8
Name: legs, dtype: int64

>>> s.{stat_func}()
{default_output}"""



_sum_examples = _shared_docs["stat_func_example"].format(

    stat_func="sum", verb="Sum", default_output=14, level_output_0=6, level_output_1=8

)



_sum_examples += """

By default, the sum of an empty or all-NA Series is ``0``.

>>> pd.Series([], dtype="float64").sum()  # min_count=0 is the default
0.0

This can be controlled with the ``min_count`` parameter. For example, if
you'd like the sum of an empty series to be NaN, pass ``min_count=1``.

>>> pd.Series([], dtype="float64").sum(min_count=1)
nan

Thanks to the ``skipna`` parameter, ``min_count`` handles all-NA and
empty series identically.

>>> pd.Series([np.nan]).sum()
0.0

>>> pd.Series([np.nan]).sum(min_count=1)
nan"""



_max_examples: str = _shared_docs["stat_func_example"].format(

    stat_func="max", verb="Max", default_output=8, level_output_0=4, level_output_1=8

)



_min_examples: str = _shared_docs["stat_func_example"].format(

    stat_func="min", verb="Min", default_output=0, level_output_0=2, level_output_1=0

)



_skew_see_also = """

See Also
--------
Series.skew : Return unbiased skew over requested axis.
Series.var : Return unbiased variance over requested axis.
Series.std : Return unbiased standard deviation over requested axis."""



_stat_func_see_also = """

See Also
--------
Series.sum : Return the sum.
Series.min : Return the minimum.
Series.max : Return the maximum.
Series.idxmin : Return the index of the minimum.
Series.idxmax : Return the index of the maximum.
DataFrame.sum : Return the sum over the requested axis.
DataFrame.min : Return the minimum over the requested axis.
DataFrame.max : Return the maximum over the requested axis.
DataFrame.idxmin : Return the index of the minimum over the requested axis.
DataFrame.idxmax : Return the index of the maximum over the requested axis."""



_prod_examples = """

Examples
--------
By default, the product of an empty or all-NA Series is ``1``

>>> pd.Series([], dtype="float64").prod()
1.0

This can be controlled with the ``min_count`` parameter

>>> pd.Series([], dtype="float64").prod(min_count=1)
nan

Thanks to the ``skipna`` parameter, ``min_count`` handles all-NA and
empty series identically.

>>> pd.Series([np.nan]).prod()
1.0

>>> pd.Series([np.nan]).prod(min_count=1)
nan"""



_min_count_stub = """\
min_count : int, default 0
    The required number of valid values to perform the operation. If fewer than
    ``min_count`` non-NA values are present the result will be NA.
"""





def make_doc(name: str, ndim: int) -> str:

    

    if ndim == 1:

        name1 = "scalar"

        name2 = "Series"

        axis_descr = "{index (0)}"

    else:

        name1 = "Series"

        name2 = "DataFrame"

        axis_descr = "{index (0), columns (1)}"



    if name == "any":

        base_doc = _bool_doc

        desc = _any_desc

        see_also = _any_see_also

        examples = _any_examples

        kwargs = {"empty_value": "False"}

    elif name == "all":

        base_doc = _bool_doc

        desc = _all_desc

        see_also = _all_see_also

        examples = _all_examples

        kwargs = {"empty_value": "True"}

    elif name == "min":

        base_doc = _num_doc

        desc = (

            "Return the minimum of the values over the requested axis.\n\n"

            "If you want the *index* of the minimum, use ``idxmin``. This is "

            "the equivalent of the ``numpy.ndarray`` method ``argmin``."

        )

        see_also = _stat_func_see_also

        examples = _min_examples

        kwargs = {"min_count": ""}

    elif name == "max":

        base_doc = _num_doc

        desc = (

            "Return the maximum of the values over the requested axis.\n\n"

            "If you want the *index* of the maximum, use ``idxmax``. This is "

            "the equivalent of the ``numpy.ndarray`` method ``argmax``."

        )

        see_also = _stat_func_see_also

        examples = _max_examples

        kwargs = {"min_count": ""}



    elif name == "sum":

        base_doc = _sum_prod_doc

        desc = (

            "Return the sum of the values over the requested axis.\n\n"

            "This is equivalent to the method ``numpy.sum``."

        )

        see_also = _stat_func_see_also

        examples = _sum_examples

        kwargs = {"min_count": _min_count_stub}



    elif name == "prod":

        base_doc = _sum_prod_doc

        desc = "Return the product of the values over the requested axis."

        see_also = _stat_func_see_also

        examples = _prod_examples

        kwargs = {"min_count": _min_count_stub}



    elif name == "median":

        base_doc = _num_doc

        desc = "Return the median of the values over the requested axis."

        see_also = _stat_func_see_also

        examples = """

            Examples
            --------
            >>> s = pd.Series([1, 2, 3])
            >>> s.median()
            2.0

            With a DataFrame

            >>> df = pd.DataFrame({'a': [1, 2], 'b': [2, 3]}, index=['tiger', 'zebra'])
            >>> df
                   a   b
            tiger  1   2
            zebra  2   3
            >>> df.median()
            a   1.5
            b   2.5
            dtype: float64

            Using axis=1

            >>> df.median(axis=1)
            tiger   1.5
            zebra   2.5
            dtype: float64

            In this case, `numeric_only` should be set to `True`
            to avoid getting an error.

            >>> df = pd.DataFrame({'a': [1, 2], 'b': ['T', 'Z']},
            ...                   index=['tiger', 'zebra'])
            >>> df.median(numeric_only=True)
            a   1.5
            dtype: float64"""

        kwargs = {"min_count": ""}



    elif name == "mean":

        base_doc = _num_doc

        desc = "Return the mean of the values over the requested axis."

        see_also = _stat_func_see_also

        examples = """

            Examples
            --------
            >>> s = pd.Series([1, 2, 3])
            >>> s.mean()
            2.0

            With a DataFrame

            >>> df = pd.DataFrame({'a': [1, 2], 'b': [2, 3]}, index=['tiger', 'zebra'])
            >>> df
                   a   b
            tiger  1   2
            zebra  2   3
            >>> df.mean()
            a   1.5
            b   2.5
            dtype: float64

            Using axis=1

            >>> df.mean(axis=1)
            tiger   1.5
            zebra   2.5
            dtype: float64

            In this case, `numeric_only` should be set to `True` to avoid
            getting an error.

            >>> df = pd.DataFrame({'a': [1, 2], 'b': ['T', 'Z']},
            ...                   index=['tiger', 'zebra'])
            >>> df.mean(numeric_only=True)
            a   1.5
            dtype: float64"""

        kwargs = {"min_count": ""}



    elif name == "var":

        base_doc = _num_ddof_doc

        desc = (

            "Return unbiased variance over requested axis.\n\nNormalized by "

            "N-1 by default. This can be changed using the ddof argument."

        )

        examples = _var_examples

        see_also = ""

        kwargs = {"notes": ""}



    elif name == "std":

        base_doc = _num_ddof_doc

        desc = (

            "Return sample standard deviation over requested axis."

            "\n\nNormalized by N-1 by default. This can be changed using the "

            "ddof argument."

        )

        examples = _std_examples

        see_also = _std_see_also.format(name2=name2)

        kwargs = {"notes": "", "return_desc": _std_return_desc}



    elif name == "sem":

        base_doc = _num_ddof_doc

        desc = (

            "Return unbiased standard error of the mean over requested "

            "axis.\n\nNormalized by N-1 by default. This can be changed "

            "using the ddof argument"

        )

        examples = """

            Examples
            --------
            >>> s = pd.Series([1, 2, 3])
            >>> s.sem().round(6)
            0.57735

            With a DataFrame

            >>> df = pd.DataFrame({'a': [1, 2], 'b': [2, 3]}, index=['tiger', 'zebra'])
            >>> df
                   a   b
            tiger  1   2
            zebra  2   3
            >>> df.sem()
            a   0.5
            b   0.5
            dtype: float64

            Using axis=1

            >>> df.sem(axis=1)
            tiger   0.5
            zebra   0.5
            dtype: float64

            In this case, `numeric_only` should be set to `True`
            to avoid getting an error.

            >>> df = pd.DataFrame({'a': [1, 2], 'b': ['T', 'Z']},
            ...                   index=['tiger', 'zebra'])
            >>> df.sem(numeric_only=True)
            a   0.5
            dtype: float64"""

        see_also = _sem_see_also.format(name2=name2)

        kwargs = {"notes": "", "return_desc": _sem_return_desc}



    elif name == "skew":

        base_doc = _num_doc

        desc = "Return unbiased skew over requested axis.\n\nNormalized by N-1."

        see_also = _skew_see_also

        examples = """

            Examples
            --------
            >>> s = pd.Series([1, 2, 3])
            >>> s.skew()
            0.0

            With a DataFrame

            >>> df = pd.DataFrame({'a': [1, 2, 3], 'b': [2, 3, 4], 'c': [1, 3, 5]},
            ...                   index=['tiger', 'zebra', 'cow'])
            >>> df
                    a   b   c
            tiger   1   2   1
            zebra   2   3   3
            cow     3   4   5
            >>> df.skew()
            a   0.0
            b   0.0
            c   0.0
            dtype: float64

            Using axis=1

            >>> df.skew(axis=1)
            tiger   1.732051
            zebra  -1.732051
            cow     0.000000
            dtype: float64

            In this case, `numeric_only` should be set to `True` to avoid
            getting an error.

            >>> df = pd.DataFrame({'a': [1, 2, 3], 'b': ['T', 'Z', 'X']},
            ...                   index=['tiger', 'zebra', 'cow'])
            >>> df.skew(numeric_only=True)
            a   0.0
            dtype: float64"""

        kwargs = {"min_count": ""}



    elif name == "kurt":

        base_doc = _num_doc

        desc = (

            "Return unbiased kurtosis over requested axis.\n\n"

            "Kurtosis obtained using Fisher's definition of\n"

            "kurtosis (kurtosis of normal == 0.0). Normalized "

            "by N-1."

        )

        see_also = ""

        examples = """

            Examples
            --------
            >>> s = pd.Series([1, 2, 2, 3], index=['cat', 'dog', 'dog', 'mouse'])
            >>> s
            cat    1
            dog    2
            dog    2
            mouse  3
            dtype: int64
            >>> s.kurt()
            1.5

            With a DataFrame

            >>> df = pd.DataFrame({'a': [1, 2, 2, 3], 'b': [3, 4, 4, 4]},
            ...                   index=['cat', 'dog', 'dog', 'mouse'])
            >>> df
                   a   b
              cat  1   3
              dog  2   4
              dog  2   4
            mouse  3   4
            >>> df.kurt()
            a   1.5
            b   4.0
            dtype: float64

            With axis=None

            >>> df.kurt(axis=None).round(6)
            -0.988693

            Using axis=1

            >>> df = pd.DataFrame({'a': [1, 2], 'b': [3, 4], 'c': [3, 4], 'd': [1, 2]},
            ...                   index=['cat', 'dog'])
            >>> df.kurt(axis=1)
            cat   -6.0
            dog   -6.0
            dtype: float64"""

        kwargs = {"min_count": ""}



    elif name == "cumsum":

        if ndim == 1:

            base_doc = _cnum_series_doc

        else:

            base_doc = _cnum_pd_doc



        desc = "sum"

        see_also = ""

        examples = _cumsum_examples

        kwargs = {"accum_func_name": "sum"}



    elif name == "cumprod":

        if ndim == 1:

            base_doc = _cnum_series_doc

        else:

            base_doc = _cnum_pd_doc



        desc = "product"

        see_also = ""

        examples = _cumprod_examples

        kwargs = {"accum_func_name": "prod"}



    elif name == "cummin":

        if ndim == 1:

            base_doc = _cnum_series_doc

        else:

            base_doc = _cnum_pd_doc



        desc = "minimum"

        see_also = ""

        examples = _cummin_examples

        kwargs = {"accum_func_name": "min"}



    elif name == "cummax":

        if ndim == 1:

            base_doc = _cnum_series_doc

        else:

            base_doc = _cnum_pd_doc



        desc = "maximum"

        see_also = ""

        examples = _cummax_examples

        kwargs = {"accum_func_name": "max"}



    else:

        raise NotImplementedError



    docstr = base_doc.format(

        desc=desc,

        name=name,

        name1=name1,

        name2=name2,

        axis_descr=axis_descr,

        see_also=see_also,

        examples=examples,

        **kwargs,

    )

    return docstr

