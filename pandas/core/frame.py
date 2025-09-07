



from __future__ import annotations



import collections

from collections import abc

from collections.abc import (

    Callable,

    Hashable,

    Iterable,

    Iterator,

    Mapping,

    Sequence,

)

import functools

from io import StringIO

import itertools

import operator

import sys

from textwrap import dedent

from typing import (

    TYPE_CHECKING,

    Any,

    Literal,

    Self,

    cast,

    overload,

)

import warnings



import numpy as np

from numpy import ma



from pandas._config import get_option



from pandas._libs import (

    algos as libalgos,

    lib,

    properties,

)

from pandas._libs.hashtable import duplicated

from pandas._libs.lib import is_range_indexer

from pandas.compat import PYPY

from pandas.compat._constants import REF_COUNT

from pandas.compat._optional import import_optional_dependency

from pandas.compat.numpy import function as nv

from pandas.errors import (

    ChainedAssignmentError,

    InvalidIndexError,

    Pandas4Warning,

)

from pandas.errors.cow import (

    _chained_assignment_method_msg,

    _chained_assignment_msg,

)

from pandas.util._decorators import (

    Appender,

    Substitution,

    deprecate_nonkeyword_arguments,

    doc,

    set_module,

)

from pandas.util._exceptions import (

    find_stack_level,

)

from pandas.util._validators import (

    validate_ascending,

    validate_bool_kwarg,

    validate_percentile,

)



from pandas.core.dtypes.cast import (

    LossySetitemError,

    can_hold_element,

    construct_1d_arraylike_from_scalar,

    construct_2d_arraylike_from_scalar,

    find_common_type,

    infer_dtype_from_scalar,

    invalidate_string_dtypes,

    maybe_downcast_to_dtype,

)

from pandas.core.dtypes.common import (

    infer_dtype_from_object,

    is_1d_only_ea_dtype,

    is_array_like,

    is_bool_dtype,

    is_dataclass,

    is_dict_like,

    is_float,

    is_float_dtype,

    is_hashable,

    is_integer,

    is_integer_dtype,

    is_iterator,

    is_list_like,

    is_scalar,

    is_sequence,

    needs_i8_conversion,

    pandas_dtype,

)

from pandas.core.dtypes.concat import concat_compat

from pandas.core.dtypes.dtypes import (

    ArrowDtype,

    BaseMaskedDtype,

    ExtensionDtype,

)

from pandas.core.dtypes.generic import (

    ABCIndex,

    ABCSeries,

)

from pandas.core.dtypes.missing import (

    isna,

    notna,

)



from pandas.core import (

    algorithms,

    common as com,

    nanops,

    ops,

    roperator,

)

from pandas.core.accessor import Accessor

from pandas.core.apply import reconstruct_and_relabel_result

from pandas.core.array_algos.take import take_2d_multi

from pandas.core.arraylike import OpsMixin

from pandas.core.arrays import (

    BaseMaskedArray,

    DatetimeArray,

    ExtensionArray,

    PeriodArray,

    TimedeltaArray,

)

from pandas.core.arrays.sparse import SparseFrameAccessor

from pandas.core.construction import (

    ensure_wrapped_if_datetimelike,

    sanitize_array,

    sanitize_masked_array,

)

from pandas.core.generic import (

    NDFrame,

    make_doc,

)

from pandas.core.indexers import check_key_length

from pandas.core.indexes.api import (

    DatetimeIndex,

    Index,

    PeriodIndex,

    default_index,

    ensure_index,

    ensure_index_from_sequences,

)

from pandas.core.indexes.multi import (

    MultiIndex,

    maybe_droplevels,

)

from pandas.core.indexing import (

    check_bool_indexer,

    check_dict_or_set_indexers,

)

from pandas.core.internals import BlockManager

from pandas.core.internals.construction import (

    arrays_to_mgr,

    dataclasses_to_dicts,

    dict_to_mgr,

    ndarray_to_mgr,

    nested_data_to_arrays,

    rec_array_to_mgr,

    reorder_arrays,

    to_arrays,

    treat_as_nested,

)

from pandas.core.methods import selectn

from pandas.core.reshape.melt import melt

from pandas.core.series import Series

from pandas.core.shared_docs import _shared_docs

from pandas.core.sorting import (

    get_group_index,

    lexsort_indexer,

    nargsort,

)



from pandas.io.common import get_handle

from pandas.io.formats import (

    console,

    format as fmt,

)

from pandas.io.formats.info import (

    INFO_DOCSTRING,

    DataFrameInfo,

    frame_sub_kwargs,

)

import pandas.plotting



if TYPE_CHECKING:

    import datetime



    from pandas._libs.internals import BlockValuesRefs

    from pandas._typing import (

        AggFuncType,

        AnyAll,

        AnyArrayLike,

        ArrayLike,

        Axes,

        Axis,

        AxisInt,

        ColspaceArgType,

        CompressionOptions,

        CorrelationMethod,

        DropKeep,

        Dtype,

        DtypeObj,

        FilePath,

        FloatFormatType,

        FormattersType,

        Frequency,

        FromDictOrient,

        HashableT,

        HashableT2,

        IgnoreRaise,

        IndexKeyFunc,

        IndexLabel,

        JoinValidate,

        Level,

        ListLike,

        MergeHow,

        MergeValidate,

        MutableMappingT,

        NaPosition,

        NsmallestNlargestKeep,

        PythonFuncType,

        QuantileInterpolation,

        ReadBuffer,

        ReindexMethod,

        Renamer,

        Scalar,

        SequenceNotStr,

        SortKind,

        StorageOptions,

        Suffixes,

        T,

        ToStataByteorder,

        ToTimestampHow,

        UpdateJoin,

        ValueKeyFunc,

        WriteBuffer,

        XMLParsers,

        npt,

    )



    from pandas.core.groupby.generic import DataFrameGroupBy

    from pandas.core.interchange.dataframe_protocol import DataFrame as DataFrameXchg

    from pandas.core.internals.managers import SingleBlockManager



    from pandas.io.formats.style import Styler



                                                                       

                     



_shared_doc_kwargs = {

    "axes": "index, columns",

    "klass": "DataFrame",

    "axes_single_arg": "{0 or 'index', 1 or 'columns'}",

    "axis": """axis : {0 or 'index', 1 or 'columns'}, default 0
        If 0 or 'index': apply function to each column.
        If 1 or 'columns': apply function to each row.""",

    "inplace": """
    inplace : bool, default False
        Whether to modify the DataFrame rather than creating a new one.""",

    "optional_by": """
by : str or list of str
    Name or list of names to sort by.

    - if `axis` is 0 or `'index'` then `by` may contain index
      levels and/or column labels.
    - if `axis` is 1 or `'columns'` then `by` may contain column
      levels and/or index labels.""",

    "optional_reindex": """
labels : array-like, optional
    New labels / index to conform the axis specified by 'axis' to.
index : array-like, optional
    New labels for the index. Preferably an Index object to avoid
    duplicating data.
columns : array-like, optional
    New labels for the columns. Preferably an Index object to avoid
    duplicating data.
axis : int or str, optional
    Axis to target. Can be either the axis name ('index', 'columns')
    or number (0, 1).""",

}



_merge_doc = """
Merge DataFrame or named Series objects with a database-style join.

A named Series object is treated as a DataFrame with a single named column.

The join is done on columns or indexes. If joining columns on
columns, the DataFrame indexes *will be ignored*. Otherwise if joining indexes
on indexes or indexes on a column or columns, the index will be passed on.
When performing a cross merge, no column specifications to merge on are
allowed.

.. warning::

    If both key columns contain rows where the key is a null value, those
    rows will be matched against each other. This is different from usual SQL
    join behaviour and can lead to unexpected results.

Parameters
----------%s
right : DataFrame or named Series
    Object to merge with.
how : {'left', 'right', 'outer', 'inner', 'cross', 'left_anti', 'right_anti'},
    default 'inner'
    Type of merge to be performed.

    * left: use only keys from left frame, similar to a SQL left outer join;
      preserve key order.
    * right: use only keys from right frame, similar to a SQL right outer join;
      preserve key order.
    * outer: use union of keys from both frames, similar to a SQL full outer
      join; sort keys lexicographically.
    * inner: use intersection of keys from both frames, similar to a SQL inner
      join; preserve the order of the left keys.
    * cross: creates the cartesian product from both frames, preserves the order
      of the left keys.
    * left_anti: use only keys from left frame that are not in right frame, similar
      to SQL left anti join; preserve key order.
    * right_anti: use only keys from right frame that are not in left frame, similar
      to SQL right anti join; preserve key order.
on : Hashable or a sequence of the previous
    Column or index level names to join on. These must be found in both
    DataFrames. If `on` is None and not merging on indexes then this defaults
    to the intersection of the columns in both DataFrames.
left_on : Hashable or a sequence of the previous, or array-like
    Column or index level names to join on in the left DataFrame. Can also
    be an array or list of arrays of the length of the left DataFrame.
    These arrays are treated as if they are columns.
right_on : Hashable or a sequence of the previous, or array-like
    Column or index level names to join on in the right DataFrame. Can also
    be an array or list of arrays of the length of the right DataFrame.
    These arrays are treated as if they are columns.
left_index : bool, default False
    Use the index from the left DataFrame as the join key(s). If it is a
    MultiIndex, the number of keys in the other DataFrame (either the index
    or a number of columns) must match the number of levels.
right_index : bool, default False
    Use the index from the right DataFrame as the join key. Same caveats as
    left_index.
sort : bool, default False
    Sort the join keys lexicographically in the result DataFrame. If False,
    the order of the join keys depends on the join type (how keyword).
suffixes : list-like, default is ("_x", "_y")
    A length-2 sequence where each element is optionally a string
    indicating the suffix to add to overlapping column names in
    `left` and `right` respectively. Pass a value of `None` instead
    of a string to indicate that the column name from `left` or
    `right` should be left as-is, with no suffix. At least one of the
    values must not be None.
copy : bool, default False
    If False, avoid copy if possible.

    .. note::
        The `copy` keyword will change behavior in pandas 3.0.
        `Copy-on-Write
        <https://pandas.pydata.org/docs/dev/user_guide/copy_on_write.html>`__
        will be enabled by default, which means that all methods with a
        `copy` keyword will use a lazy copy mechanism to defer the copy and
        ignore the `copy` keyword. The `copy` keyword will be removed in a
        future version of pandas.

        You can already get the future behavior and improvements through
        enabling copy on write ``pd.options.mode.copy_on_write = True``

    .. deprecated:: 3.0.0
indicator : bool or str, default False
    If True, adds a column to the output DataFrame called "_merge" with
    information on the source of each row. The column can be given a different
    name by providing a string argument. The column will have a Categorical
    type with the value of "left_only" for observations whose merge key only
    appears in the left DataFrame, "right_only" for observations
    whose merge key only appears in the right DataFrame, and "both"
    if the observation's merge key is found in both DataFrames.

validate : str, optional
    If specified, checks if merge is of specified type.

    * "one_to_one" or "1:1": check if merge keys are unique in both
      left and right datasets.
    * "one_to_many" or "1:m": check if merge keys are unique in left
      dataset.
    * "many_to_one" or "m:1": check if merge keys are unique in right
      dataset.
    * "many_to_many" or "m:m": allowed, but does not result in checks.

Returns
-------
DataFrame
    A DataFrame of the two merged objects.

See Also
--------
merge_ordered : Merge with optional filling/interpolation.
merge_asof : Merge on nearest keys.
DataFrame.join : Similar method using indices.

Examples
--------
>>> df1 = pd.DataFrame({'lkey': ['foo', 'bar', 'baz', 'foo'],
...                     'value': [1, 2, 3, 5]})
>>> df2 = pd.DataFrame({'rkey': ['foo', 'bar', 'baz', 'foo'],
...                     'value': [5, 6, 7, 8]})
>>> df1
    lkey value
0   foo      1
1   bar      2
2   baz      3
3   foo      5
>>> df2
    rkey value
0   foo      5
1   bar      6
2   baz      7
3   foo      8

Merge df1 and df2 on the lkey and rkey columns. The value columns have
the default suffixes, _x and _y, appended.

>>> df1.merge(df2, left_on='lkey', right_on='rkey')
  lkey  value_x rkey  value_y
0  foo        1  foo        5
1  foo        1  foo        8
2  bar        2  bar        6
3  baz        3  baz        7
4  foo        5  foo        5
5  foo        5  foo        8

Merge DataFrames df1 and df2 with specified left and right suffixes
appended to any overlapping columns.

>>> df1.merge(df2, left_on='lkey', right_on='rkey',
...           suffixes=('_left', '_right'))
  lkey  value_left rkey  value_right
0  foo           1  foo            5
1  foo           1  foo            8
2  bar           2  bar            6
3  baz           3  baz            7
4  foo           5  foo            5
5  foo           5  foo            8

Merge DataFrames df1 and df2, but raise an exception if the DataFrames have
any overlapping columns.

>>> df1.merge(df2, left_on='lkey', right_on='rkey', suffixes=(False, False))
Traceback (most recent call last):
...
ValueError: columns overlap but no suffix specified:
    Index(['value'], dtype='object')

>>> df1 = pd.DataFrame({'a': ['foo', 'bar'], 'b': [1, 2]})
>>> df2 = pd.DataFrame({'a': ['foo', 'baz'], 'c': [3, 4]})
>>> df1
      a  b
0   foo  1
1   bar  2
>>> df2
      a  c
0   foo  3
1   baz  4

>>> df1.merge(df2, how='inner', on='a')
      a  b  c
0   foo  1  3

>>> df1.merge(df2, how='left', on='a')
      a  b  c
0   foo  1  3.0
1   bar  2  NaN

>>> df1 = pd.DataFrame({'left': ['foo', 'bar']})
>>> df2 = pd.DataFrame({'right': [7, 8]})
>>> df1
    left
0   foo
1   bar
>>> df2
    right
0   7
1   8

>>> df1.merge(df2, how='cross')
   left  right
0   foo      7
1   foo      8
2   bar      7
3   bar      8
"""





                                                                         

                 





@set_module("pandas")

class DataFrame(NDFrame, OpsMixin):

    



    _internal_names_set = {"columns", "index"} | NDFrame._internal_names_set

    _typ = "dataframe"

    _HANDLED_TYPES = (Series, Index, ExtensionArray, np.ndarray)

    _accessors: set[str] = {"sparse"}

    _hidden_attrs: frozenset[str] = NDFrame._hidden_attrs | frozenset([])

    _mgr: BlockManager



                                                                              

                                                                   

    __pandas_priority__ = 4000



    @property

    def _constructor(self) -> type[DataFrame]:

        return DataFrame



    def _constructor_from_mgr(self, mgr, axes) -> DataFrame:

        df = DataFrame._from_mgr(mgr, axes=axes)



        if type(self) is DataFrame:

                                                                           

                                                                              

            return df



        elif type(self).__name__ == "GeoDataFrame":

                                                                           

                                                                               

            return self._constructor(mgr)



                                                                    

                               

        return self._constructor(df)



    _constructor_sliced: Callable[..., Series] = Series



    def _constructor_sliced_from_mgr(self, mgr, axes) -> Series:

        ser = Series._from_mgr(mgr, axes)

        ser._name = None                                               



        if type(self) is DataFrame:

                                                                               

                                                                              

            return ser



                                                                    

                            

        return self._constructor_sliced(ser)



                                                                            

                  



    def __init__(

        self,

        data=None,

        index: Axes | None = None,

        columns: Axes | None = None,

        dtype: Dtype | None = None,

        copy: bool | None = None,

    ) -> None:

        allow_mgr = False

        if dtype is not None:

            dtype = self._validate_dtype(dtype)



        if isinstance(data, DataFrame):

            data = data._mgr

            allow_mgr = True

            if not copy:

                                                                            

                                                              

                data = data.copy(deep=False)



        if isinstance(data, BlockManager):

            if not allow_mgr:

                          

                warnings.warn(

                    f"Passing a {type(data).__name__} to {type(self).__name__} "

                    "is deprecated and will raise in a future version. "

                    "Use public APIs instead.",

                    Pandas4Warning,

                    stacklevel=2,

                )



            data = data.copy(deep=False)

                                                                            

                                                             

            if index is None and columns is None and dtype is None and not copy:

                                   

                NDFrame.__init__(self, data)

                return



                 

        if isinstance(index, set):

            raise ValueError("index cannot be a set")

        if isinstance(columns, set):

            raise ValueError("columns cannot be a set")



        if copy is None:

            if isinstance(data, dict):

                                                      

                copy = True

            elif not isinstance(data, (Index, DataFrame, Series)):

                copy = True

            else:

                copy = False



        if data is None:

            index = index if index is not None else default_index(0)

            columns = columns if columns is not None else default_index(0)

            dtype = dtype if dtype is not None else pandas_dtype(object)

            data = []



        if isinstance(data, BlockManager):

            mgr = self._init_mgr(

                data, axes={"index": index, "columns": columns}, dtype=dtype, copy=copy

            )



        elif isinstance(data, dict):

                                                                             

            mgr = dict_to_mgr(data, index, columns, dtype=dtype, copy=copy)

        elif isinstance(data, ma.MaskedArray):

            from numpy.ma import mrecords



                             

            if isinstance(data, mrecords.MaskedRecords):

                raise TypeError(

                    "MaskedRecords are not supported. Pass "

                    "{name: data[name] for name in data.dtype.names} "

                    "instead"

                )



                            

            data = sanitize_masked_array(data)

            mgr = ndarray_to_mgr(

                data,

                index,

                columns,

                dtype=dtype,

                copy=copy,

            )



        elif isinstance(data, (np.ndarray, Series, Index, ExtensionArray)):

            if data.dtype.names:

                                             

                data = cast(np.ndarray, data)

                mgr = rec_array_to_mgr(

                    data,

                    index,

                    columns,

                    dtype,

                    copy,

                )

            elif isinstance(data, (ABCSeries, ABCIndex)) and data.name is not None:

                                                      

                mgr = dict_to_mgr(

                                                                                     

                                      

                    {data.name: data},

                    index,

                    columns,

                    dtype=dtype,

                    copy=copy,

                )

            else:

                mgr = ndarray_to_mgr(

                    data,

                    index,

                    columns,

                    dtype=dtype,

                    copy=copy,

                )



                                                                     

        elif is_list_like(data):

            if not isinstance(data, abc.Sequence):

                if hasattr(data, "__array__"):

                                                                           

                    data = np.asarray(data)

                else:

                    data = list(data)

            if len(data) > 0:

                if is_dataclass(data[0]):

                    data = dataclasses_to_dicts(data)

                if not isinstance(data, np.ndarray) and treat_as_nested(data):

                                                                              

                    if columns is not None:

                        columns = ensure_index(columns)

                    arrays, columns, index = nested_data_to_arrays(

                                                                                       

                                                                                      

                        data,

                        columns,

                        index,                          

                        dtype,

                    )

                    mgr = arrays_to_mgr(

                        arrays,

                        columns,

                        index,

                        dtype=dtype,

                    )

                else:

                    mgr = ndarray_to_mgr(

                        data,

                        index,

                        columns,

                        dtype=dtype,

                        copy=copy,

                    )

            else:

                mgr = dict_to_mgr(

                    {},

                    index,

                    columns if columns is not None else default_index(0),

                    dtype=dtype,

                )

                            

        else:

            if index is None or columns is None:

                raise ValueError("DataFrame constructor not properly called!")



            index = ensure_index(index)

            columns = ensure_index(columns)



            if not dtype:

                dtype, _ = infer_dtype_from_scalar(data)



                                                  

            if isinstance(dtype, ExtensionDtype):

                                                                 



                values = [

                    construct_1d_arraylike_from_scalar(data, len(index), dtype)

                    for _ in range(len(columns))

                ]

                mgr = arrays_to_mgr(values, columns, index, dtype=None)

            else:

                arr2d = construct_2d_arraylike_from_scalar(

                    data,

                    len(index),

                    len(columns),

                    dtype,

                    copy,

                )



                mgr = ndarray_to_mgr(

                    arr2d,

                    index,

                    columns,

                    dtype=arr2d.dtype,

                    copy=False,

                )



        NDFrame.__init__(self, mgr)



                                                                            



    def __dataframe__(

        self, nan_as_null: bool = False, allow_copy: bool = True

    ) -> DataFrameXchg:

        



        from pandas.core.interchange.dataframe import PandasDataFrameXchg



        return PandasDataFrameXchg(self, allow_copy=allow_copy)



    def __arrow_c_stream__(self, requested_schema=None):

        

        pa = import_optional_dependency("pyarrow", min_version="14.0.0")

        if requested_schema is not None:

            requested_schema = pa.Schema._import_from_c_capsule(requested_schema)

        table = pa.Table.from_pandas(self, schema=requested_schema)

        return table.__arrow_c_stream__()



                                                                            



    @property

    def axes(self) -> list[Index]:

        

        return [self.index, self.columns]



    @property

    def shape(self) -> tuple[int, int]:

        

        return len(self.index), len(self.columns)



    @property

    def _is_homogeneous_type(self) -> bool:

        

                                                                

        return len({block.values.dtype for block in self._mgr.blocks}) <= 1



    @property

    def _can_fast_transpose(self) -> bool:

        

        blocks = self._mgr.blocks

        if len(blocks) != 1:

            return False



        dtype = blocks[0].dtype

                                                                  

        return not is_1d_only_ea_dtype(dtype)



    @property

    def _values(self) -> np.ndarray | DatetimeArray | TimedeltaArray | PeriodArray:

        

        mgr = self._mgr



        blocks = mgr.blocks

        if len(blocks) != 1:

            return ensure_wrapped_if_datetimelike(self.values)



        arr = blocks[0].values

        if arr.ndim == 1:

                                   

            return self.values



                                                                          

        arr = cast("np.ndarray | DatetimeArray | TimedeltaArray | PeriodArray", arr)

        return arr.T



                                                                            

                       



    def _repr_fits_vertical_(self) -> bool:

        

        max_rows = get_option("display.max_rows")

        return len(self) <= max_rows



    def _repr_fits_horizontal_(self) -> bool:

        

        width, height = console.get_console_size()

        max_columns = get_option("display.max_columns")

        nb_columns = len(self.columns)



                            

        if (max_columns and nb_columns > max_columns) or (

            width and nb_columns > (width // 2)

        ):

            return False



                                                                             

              

        if width is None or not console.in_interactive_session():

            return True



        if get_option("display.width") is not None or console.in_ipython_frontend():

                                                               

            max_rows = 1

        else:

            max_rows = get_option("display.max_rows")



                                                                         

                                                                 

                                        

        buf = StringIO()



                                                            

                                                        

        d = self



        if max_rows is not None:                  

                                               

            d = d.iloc[: min(max_rows, len(d))]

        else:

            return True



        d.to_string(buf=buf)

        value = buf.getvalue()

        repr_width = max(len(line) for line in value.split("\n"))



        return repr_width < width



    def _info_repr(self) -> bool:

        

        info_repr_option = get_option("display.large_repr") == "info"

        return info_repr_option and not (

            self._repr_fits_horizontal_() and self._repr_fits_vertical_()

        )



    def __repr__(self) -> str:

        

        if self._info_repr():

            buf = StringIO()

            self.info(buf=buf)

            return buf.getvalue()



        repr_params = fmt.get_dataframe_repr_params()

        return self.to_string(**repr_params)



    def _repr_html_(self) -> str | None:

        

        if self._info_repr():

            buf = StringIO()

            self.info(buf=buf)

                                                                   

            val = buf.getvalue().replace("<", r"&lt;", 1)

            val = val.replace(">", r"&gt;", 1)

            return f"<pre>{val}</pre>"



        if get_option("display.notebook_repr_html"):

            max_rows = get_option("display.max_rows")

            min_rows = get_option("display.min_rows")

            max_cols = get_option("display.max_columns")

            show_dimensions = get_option("display.show_dimensions")

            show_floats = get_option("display.float_format")



            formatter = fmt.DataFrameFormatter(

                self,

                columns=None,

                col_space=None,

                na_rep="NaN",

                formatters=None,

                float_format=show_floats,

                sparsify=None,

                justify=None,

                index_names=True,

                header=True,

                index=True,

                bold_rows=True,

                escape=True,

                max_rows=max_rows,

                min_rows=min_rows,

                max_cols=max_cols,

                show_dimensions=show_dimensions,

                decimal=".",

            )

            return fmt.DataFrameRenderer(formatter).to_html(notebook=True)

        else:

            return None



    @overload

    def to_string(

        self,

        buf: None = ...,

        *,

        columns: Axes | None = ...,

        col_space: int | list[int] | dict[Hashable, int] | None = ...,

        header: bool | SequenceNotStr[str] = ...,

        index: bool = ...,

        na_rep: str = ...,

        formatters: fmt.FormattersType | None = ...,

        float_format: fmt.FloatFormatType | None = ...,

        sparsify: bool | None = ...,

        index_names: bool = ...,

        justify: str | None = ...,

        max_rows: int | None = ...,

        max_cols: int | None = ...,

        show_dimensions: bool = ...,

        decimal: str = ...,

        line_width: int | None = ...,

        min_rows: int | None = ...,

        max_colwidth: int | None = ...,

        encoding: str | None = ...,

    ) -> str: ...



    @overload

    def to_string(

        self,

        buf: FilePath | WriteBuffer[str],

        *,

        columns: Axes | None = ...,

        col_space: int | list[int] | dict[Hashable, int] | None = ...,

        header: bool | SequenceNotStr[str] = ...,

        index: bool = ...,

        na_rep: str = ...,

        formatters: fmt.FormattersType | None = ...,

        float_format: fmt.FloatFormatType | None = ...,

        sparsify: bool | None = ...,

        index_names: bool = ...,

        justify: str | None = ...,

        max_rows: int | None = ...,

        max_cols: int | None = ...,

        show_dimensions: bool = ...,

        decimal: str = ...,

        line_width: int | None = ...,

        min_rows: int | None = ...,

        max_colwidth: int | None = ...,

        encoding: str | None = ...,

    ) -> None: ...



    @Substitution(

        header_type="bool or list of str",

        header="Write out the column names. If a list of columns "

        "is given, it is assumed to be aliases for the "

        "column names",

        col_space_type="int, list or dict of int",

        col_space="The minimum width of each column. If a list of ints is given "

        "every integers corresponds with one column. If a dict is given, the key "

        "references the column, while the value defines the space to use.",

    )

    @Substitution(shared_params=fmt.common_docstring, returns=fmt.return_docstring)

    def to_string(

        self,

        buf: FilePath | WriteBuffer[str] | None = None,

        *,

        columns: Axes | None = None,

        col_space: int | list[int] | dict[Hashable, int] | None = None,

        header: bool | SequenceNotStr[str] = True,

        index: bool = True,

        na_rep: str = "NaN",

        formatters: fmt.FormattersType | None = None,

        float_format: fmt.FloatFormatType | None = None,

        sparsify: bool | None = None,

        index_names: bool = True,

        justify: str | None = None,

        max_rows: int | None = None,

        max_cols: int | None = None,

        show_dimensions: bool = False,

        decimal: str = ".",

        line_width: int | None = None,

        min_rows: int | None = None,

        max_colwidth: int | None = None,

        encoding: str | None = None,

    ) -> str | None:

        

        from pandas import option_context



        with option_context("display.max_colwidth", max_colwidth):

            formatter = fmt.DataFrameFormatter(

                self,

                columns=columns,

                col_space=col_space,

                na_rep=na_rep,

                formatters=formatters,

                float_format=float_format,

                sparsify=sparsify,

                justify=justify,

                index_names=index_names,

                header=header,

                index=index,

                min_rows=min_rows,

                max_rows=max_rows,

                max_cols=max_cols,

                show_dimensions=show_dimensions,

                decimal=decimal,

            )

            return fmt.DataFrameRenderer(formatter).to_string(

                buf=buf,

                encoding=encoding,

                line_width=line_width,

            )



    def _get_values_for_csv(

        self,

        *,

        float_format: FloatFormatType | None,

        date_format: str | None,

        decimal: str,

        na_rep: str,

        quoting,                                 

    ) -> DataFrame:

                               

        mgr = self._mgr.get_values_for_csv(

            float_format=float_format,

            date_format=date_format,

            decimal=decimal,

            na_rep=na_rep,

            quoting=quoting,

        )

        return self._constructor_from_mgr(mgr, axes=mgr.axes)



                                                                            



    @property

    def style(self) -> Styler:

        

                                                                                     

        has_jinja2 = import_optional_dependency("jinja2", errors="ignore")

        if not has_jinja2:

            raise AttributeError("The '.style' accessor requires jinja2")



        from pandas.io.formats.style import Styler



        return Styler(self)



    _shared_docs["items"] = r"""
        Iterate over (column name, Series) pairs.

        Iterates over the DataFrame columns, returning a tuple with
        the column name and the content as a Series.

        Yields
        ------
        label : object
            The column names for the DataFrame being iterated over.
        content : Series
            The column entries belonging to each label, as a Series.

        See Also
        --------
        DataFrame.iterrows : Iterate over DataFrame rows as
            (index, Series) pairs.
        DataFrame.itertuples : Iterate over DataFrame rows as namedtuples
            of the values.

        Examples
        --------
        >>> df = pd.DataFrame({'species': ['bear', 'bear', 'marsupial'],
        ...                   'population': [1864, 22000, 80000]},
        ...                   index=['panda', 'polar', 'koala'])
        >>> df
                species   population
        panda   bear      1864
        polar   bear      22000
        koala   marsupial 80000
        >>> for label, content in df.items():
        ...     print(f'label: {label}')
        ...     print(f'content: {content}', sep='\n')
        ...
        label: species
        content:
        panda         bear
        polar         bear
        koala    marsupial
        Name: species, dtype: object
        label: population
        content:
        panda     1864
        polar    22000
        koala    80000
        Name: population, dtype: int64
        """



    @Appender(_shared_docs["items"])

    def items(self) -> Iterable[tuple[Hashable, Series]]:

        for i, k in enumerate(self.columns):

            yield k, self._ixs(i, axis=1)



    def iterrows(self) -> Iterable[tuple[Hashable, Series]]:

        

        columns = self.columns

        klass = self._constructor_sliced

        for k, v in zip(self.index, self.values):

            s = klass(v, index=columns, name=k).__finalize__(self)

            if self._mgr.is_single_block:

                s._mgr.add_references(self._mgr)

            yield k, s



    def itertuples(

        self, index: bool = True, name: str | None = "Pandas"

    ) -> Iterable[tuple[Any, ...]]:

        

        arrays = []

        fields = list(self.columns)

        if index:

            arrays.append(self.index)

            fields.insert(0, "Index")



                                                                         

        arrays.extend(self.iloc[:, k] for k in range(len(self.columns)))



        if name is not None:

                                                        

                                                                                

            itertuple = collections.namedtuple(                      

                name, fields, rename=True

            )

            return map(itertuple._make, zip(*arrays))



                                    

        return zip(*arrays)



    def __len__(self) -> int:

        

        return len(self.index)



    @overload

    def dot(self, other: Series) -> Series: ...



    @overload

    def dot(self, other: DataFrame | Index | ArrayLike) -> DataFrame: ...



    def dot(self, other: AnyArrayLike | DataFrame) -> DataFrame | Series:

        

        if isinstance(other, (Series, DataFrame)):

            common = self.columns.union(other.index)

            if len(common) > len(self.columns) or len(common) > len(other.index):

                raise ValueError("matrices are not aligned")



            left = self.reindex(columns=common)

            right = other.reindex(index=common)

            lvals = left.values

            rvals = right._values

        else:

            left = self

            lvals = self.values

            rvals = np.asarray(other)

            if lvals.shape[1] != rvals.shape[0]:

                raise ValueError(

                    f"Dot product shape mismatch, {lvals.shape} vs {rvals.shape}"

                )



        if isinstance(other, DataFrame):

            common_type = find_common_type(list(self.dtypes) + list(other.dtypes))

            return self._constructor(

                np.dot(lvals, rvals),

                index=left.index,

                columns=other.columns,

                copy=False,

                dtype=common_type,

            )

        elif isinstance(other, Series):

            common_type = find_common_type(list(self.dtypes) + [other.dtypes])

            return self._constructor_sliced(

                np.dot(lvals, rvals), index=left.index, copy=False, dtype=common_type

            )

        elif isinstance(rvals, (np.ndarray, Index)):

            result = np.dot(lvals, rvals)

            if result.ndim == 2:

                return self._constructor(result, index=left.index, copy=False)

            else:

                return self._constructor_sliced(result, index=left.index, copy=False)

        else:                    

            raise TypeError(f"unsupported type: {type(other)}")



    @overload

    def __matmul__(self, other: Series) -> Series: ...



    @overload

    def __matmul__(self, other: AnyArrayLike | DataFrame) -> DataFrame | Series: ...



    def __matmul__(self, other: AnyArrayLike | DataFrame) -> DataFrame | Series:

        

        return self.dot(other)



    def __rmatmul__(self, other) -> DataFrame:

        

        try:

            return self.T.dot(np.transpose(other)).T

        except ValueError as err:

            if "shape mismatch" not in str(err):

                raise

                                                                 

            msg = f"shapes {np.shape(other)} and {self.shape} not aligned"

            raise ValueError(msg) from err



                                                                            

                                          



    @classmethod

    def from_dict(

        cls,

        data: dict,

        orient: FromDictOrient = "columns",

        dtype: Dtype | None = None,

        columns: Axes | None = None,

    ) -> DataFrame:

        

        index: list | Index | None = None

        orient = orient.lower()                            

        if orient == "index":

            if len(data) > 0:

                                           

                if isinstance(next(iter(data.values())), (Series, dict)):

                    data = _from_nested_dict(data)

                else:

                    index = list(data.keys())

                                                                                  

                                                                      

                    data = list(data.values())                            

        elif orient in ("columns", "tight"):

            if columns is not None:

                raise ValueError(f"cannot use columns parameter with orient='{orient}'")

        else:                    

            raise ValueError(

                f"Expected 'index', 'columns' or 'tight' for orient parameter. "

                f"Got '{orient}' instead"

            )



        if orient != "tight":

            return cls(data, index=index, columns=columns, dtype=dtype)

        else:

            realdata = data["data"]



            def create_index(indexlist, namelist) -> Index:

                index: Index

                if len(namelist) > 1:

                    index = MultiIndex.from_tuples(indexlist, names=namelist)

                else:

                    index = Index(indexlist, name=namelist[0])

                return index



            index = create_index(data["index"], data["index_names"])

            columns = create_index(data["columns"], data["column_names"])

            return cls(realdata, index=index, columns=columns, dtype=dtype)



    def to_numpy(

        self,

        dtype: npt.DTypeLike | None = None,

        copy: bool = False,

        na_value: object = lib.no_default,

    ) -> np.ndarray:

        

        if dtype is not None:

            dtype = np.dtype(dtype)

        result = self._mgr.as_array(dtype=dtype, copy=copy, na_value=na_value)

        if result.dtype is not dtype:

            result = np.asarray(result, dtype=dtype)



        return result



    @overload

    def to_dict(

        self,

        orient: Literal["dict", "list", "series", "split", "tight", "index"] = ...,

        *,

        into: type[MutableMappingT] | MutableMappingT,

        index: bool = ...,

    ) -> MutableMappingT: ...



    @overload

    def to_dict(

        self,

        orient: Literal["records"],

        *,

        into: type[MutableMappingT] | MutableMappingT,

        index: bool = ...,

    ) -> list[MutableMappingT]: ...



    @overload

    def to_dict(

        self,

        orient: Literal["dict", "list", "series", "split", "tight", "index"] = ...,

        *,

        into: type[dict] = ...,

        index: bool = ...,

    ) -> dict: ...



    @overload

    def to_dict(

        self,

        orient: Literal["records"],

        *,

        into: type[dict] = ...,

        index: bool = ...,

    ) -> list[dict]: ...



                                                                             

                                                                                     

    def to_dict(

        self,

        orient: Literal[

            "dict", "list", "series", "split", "tight", "records", "index"

        ] = "dict",

        *,

        into: type[MutableMappingT] | MutableMappingT = dict,                            

        index: bool = True,

    ) -> MutableMappingT | list[MutableMappingT]:

        

        from pandas.core.methods.to_dict import to_dict



        return to_dict(self, orient, into=into, index=index)



    @classmethod

    def from_records(

        cls,

        data,

        index=None,

        exclude=None,

        columns=None,

        coerce_float: bool = False,

        nrows: int | None = None,

    ) -> DataFrame:

        

        if isinstance(data, DataFrame):

            raise TypeError(

                "Passing a DataFrame to DataFrame.from_records is not supported. Use "

                "set_index and/or drop to modify the DataFrame instead.",

            )



        result_index = None



                                                              

        if columns is not None:

            columns = ensure_index(columns)



        def maybe_reorder(

            arrays: list[ArrayLike], arr_columns: Index, columns: Index, index

        ) -> tuple[list[ArrayLike], Index, Index | None]:

            

            if len(arrays):

                length = len(arrays[0])

            else:

                length = 0



            result_index = None

            if len(arrays) == 0 and index is None and length == 0:

                result_index = default_index(0)



            arrays, arr_columns = reorder_arrays(arrays, arr_columns, columns, length)

            return arrays, arr_columns, result_index



        if is_iterator(data):

            if nrows == 0:

                return cls(index=index, columns=columns)



            try:

                first_row = next(data)

            except StopIteration:

                return cls(index=index, columns=columns)



            dtype = None

            if hasattr(first_row, "dtype") and first_row.dtype.names:

                dtype = first_row.dtype



            values = [first_row]



            if nrows is None:

                values += data

            else:

                values.extend(itertools.islice(data, nrows - 1))



            if dtype is not None:

                data = np.array(values, dtype=dtype)

            else:

                data = values



        if isinstance(data, dict):

            if columns is None:

                columns = arr_columns = ensure_index(sorted(data))

                arrays = [data[k] for k in columns]

            else:

                arrays = []

                arr_columns_list = []

                for k, v in data.items():

                    if k in columns:

                        arr_columns_list.append(k)

                        arrays.append(v)



                arr_columns = Index(arr_columns_list)

                arrays, arr_columns, result_index = maybe_reorder(

                    arrays, arr_columns, columns, index

                )



        elif isinstance(data, np.ndarray):

            arrays, columns = to_arrays(data, columns)

            arr_columns = columns

        else:

            arrays, arr_columns = to_arrays(data, columns)

            if coerce_float:

                for i, arr in enumerate(arrays):

                    if arr.dtype == object:

                                                                          

                                                                             

                                            

                        arrays[i] = lib.maybe_convert_objects(

                            arr,                          

                            try_float=True,

                        )



            arr_columns = ensure_index(arr_columns)

            if columns is None:

                columns = arr_columns

            else:

                arrays, arr_columns, result_index = maybe_reorder(

                    arrays, arr_columns, columns, index

                )



        if exclude is None:

            exclude = set()

        else:

            exclude = set(exclude)



        if index is not None:

            if isinstance(index, str) or not hasattr(index, "__iter__"):

                i = columns.get_loc(index)

                exclude.add(index)

                if len(arrays) > 0:

                    result_index = Index(arrays[i], name=index)

                else:

                    result_index = Index([], name=index)

            else:

                try:

                    index_data = [arrays[arr_columns.get_loc(field)] for field in index]

                except (KeyError, TypeError):

                                                     

                    result_index = index

                else:

                    result_index = ensure_index_from_sequences(index_data, names=index)

                    exclude.update(index)



        if any(exclude):

            arr_exclude = (x for x in exclude if x in arr_columns)

            to_remove = {arr_columns.get_loc(col) for col in arr_exclude}                                     

            arrays = [v for i, v in enumerate(arrays) if i not in to_remove]



            columns = columns.drop(exclude)



        mgr = arrays_to_mgr(arrays, columns, result_index)

        df = DataFrame._from_mgr(mgr, axes=mgr.axes)

        if cls is not DataFrame:

            return cls(df, copy=False)

        return df



    def to_records(

        self, index: bool = True, column_dtypes=None, index_dtypes=None

    ) -> np.rec.recarray:

        

        if index:

            ix_vals = [

                np.asarray(self.index.get_level_values(i))

                for i in range(self.index.nlevels)

            ]



            arrays = ix_vals + [

                np.asarray(self.iloc[:, i]) for i in range(len(self.columns))

            ]



            index_names = list(self.index.names)



            if isinstance(self.index, MultiIndex):

                index_names = com.fill_missing_names(index_names)

            elif index_names[0] is None:

                index_names = ["index"]



            names = [str(name) for name in itertools.chain(index_names, self.columns)]

        else:

            arrays = [np.asarray(self.iloc[:, i]) for i in range(len(self.columns))]

            names = [str(c) for c in self.columns]

            index_names = []



        index_len = len(index_names)

        formats = []



        for i, v in enumerate(arrays):

            index_int = i



                                                         

                                                           

                                               

             

                                                     

                                                        

             

                                                        

                                                             

            if index_int < index_len:

                dtype_mapping = index_dtypes

                name = index_names[index_int]

            else:

                index_int -= index_len

                dtype_mapping = column_dtypes

                name = self.columns[index_int]



                                                           

                                                            

                                                            

                                                         

                                               

            if is_dict_like(dtype_mapping):

                if name in dtype_mapping:

                    dtype_mapping = dtype_mapping[name]

                elif index_int in dtype_mapping:

                    dtype_mapping = dtype_mapping[index_int]

                else:

                    dtype_mapping = None



                                                         

                                             

             

                                                    

                                   

            if dtype_mapping is None:

                formats.append(v.dtype)

            elif isinstance(dtype_mapping, (type, np.dtype, str)):

                                                                          

                                                                            

                formats.append(dtype_mapping)                          

            else:

                element = "row" if i < index_len else "column"

                msg = f"Invalid dtype {dtype_mapping} specified for {element} {name}"

                raise ValueError(msg)



        return np.rec.fromarrays(arrays, dtype={"names": names, "formats": formats})



    @classmethod

    def _from_arrays(

        cls,

        arrays,

        columns,

        index,

        dtype: Dtype | None = None,

        verify_integrity: bool = True,

    ) -> Self:

        

        if dtype is not None:

            dtype = pandas_dtype(dtype)



        columns = ensure_index(columns)

        if len(columns) != len(arrays):

            raise ValueError("len(columns) must match len(arrays)")

        mgr = arrays_to_mgr(

            arrays,

            columns,

            index,

            dtype=dtype,

            verify_integrity=verify_integrity,

        )

        return cls._from_mgr(mgr, axes=mgr.axes)



    @doc(

        storage_options=_shared_docs["storage_options"],

        compression_options=_shared_docs["compression_options"] % "path",

    )

    def to_stata(

        self,

        path: FilePath | WriteBuffer[bytes],

        *,

        convert_dates: dict[Hashable, str] | None = None,

        write_index: bool = True,

        byteorder: ToStataByteorder | None = None,

        time_stamp: datetime.datetime | None = None,

        data_label: str | None = None,

        variable_labels: dict[Hashable, str] | None = None,

        version: int | None = 114,

        convert_strl: Sequence[Hashable] | None = None,

        compression: CompressionOptions = "infer",

        storage_options: StorageOptions | None = None,

        value_labels: dict[Hashable, dict[float, str]] | None = None,

    ) -> None:

        

        if version not in (114, 117, 118, 119, None):

            raise ValueError("Only formats 114, 117, 118 and 119 are supported.")

        if version == 114:

            if convert_strl is not None:

                raise ValueError("strl is not supported in format 114")

            from pandas.io.stata import StataWriter as statawriter

        elif version == 117:

                                                                          

                                                                              

            from pandas.io.stata import (                            

                StataWriter117 as statawriter,

            )

        else:                        

                                                                          

                                                                              

            from pandas.io.stata import (                            

                StataWriterUTF8 as statawriter,

            )



        kwargs: dict[str, Any] = {}

        if version is None or version >= 117:

                                                      

            kwargs["convert_strl"] = convert_strl

        if version is None or version >= 118:

                                                                            

            kwargs["version"] = version



        writer = statawriter(

            path,

            self,

            convert_dates=convert_dates,

            byteorder=byteorder,

            time_stamp=time_stamp,

            data_label=data_label,

            write_index=write_index,

            variable_labels=variable_labels,

            compression=compression,

            storage_options=storage_options,

            value_labels=value_labels,

            **kwargs,

        )

        writer.write_file()



    def to_feather(self, path: FilePath | WriteBuffer[bytes], **kwargs) -> None:

        

        from pandas.io.feather_format import to_feather



        to_feather(self, path, **kwargs)



    @overload

    def to_markdown(

        self,

        buf: None = ...,

        *,

        mode: str = ...,

        index: bool = ...,

        storage_options: StorageOptions | None = ...,

        **kwargs,

    ) -> str: ...



    @overload

    def to_markdown(

        self,

        buf: FilePath | WriteBuffer[str],

        *,

        mode: str = ...,

        index: bool = ...,

        storage_options: StorageOptions | None = ...,

        **kwargs,

    ) -> None: ...



    @overload

    def to_markdown(

        self,

        buf: FilePath | WriteBuffer[str] | None,

        *,

        mode: str = ...,

        index: bool = ...,

        storage_options: StorageOptions | None = ...,

        **kwargs,

    ) -> str | None: ...



    def to_markdown(

        self,

        buf: FilePath | WriteBuffer[str] | None = None,

        *,

        mode: str = "wt",

        index: bool = True,

        storage_options: StorageOptions | None = None,

        **kwargs,

    ) -> str | None:

        

        if "showindex" in kwargs:

            raise ValueError("Pass 'index' instead of 'showindex")



        kwargs.setdefault("headers", "keys")

        kwargs.setdefault("tablefmt", "pipe")

        kwargs.setdefault("showindex", index)

        tabulate = import_optional_dependency("tabulate")

        result = tabulate.tabulate(self, **kwargs)

        if buf is None:

            return result



        with get_handle(buf, mode, storage_options=storage_options) as handles:

            handles.handle.write(result)

        return None



    @overload

    def to_parquet(

        self,

        path: None = ...,

        *,

        engine: Literal["auto", "pyarrow", "fastparquet"] = ...,

        compression: str | None = ...,

        index: bool | None = ...,

        partition_cols: list[str] | None = ...,

        storage_options: StorageOptions = ...,

        **kwargs,

    ) -> bytes: ...



    @overload

    def to_parquet(

        self,

        path: FilePath | WriteBuffer[bytes],

        *,

        engine: Literal["auto", "pyarrow", "fastparquet"] = ...,

        compression: str | None = ...,

        index: bool | None = ...,

        partition_cols: list[str] | None = ...,

        storage_options: StorageOptions = ...,

        **kwargs,

    ) -> None: ...



    @doc(storage_options=_shared_docs["storage_options"])

    def to_parquet(

        self,

        path: FilePath | WriteBuffer[bytes] | None = None,

        *,

        engine: Literal["auto", "pyarrow", "fastparquet"] = "auto",

        compression: str | None = "snappy",

        index: bool | None = None,

        partition_cols: list[str] | None = None,

        storage_options: StorageOptions | None = None,

        **kwargs,

    ) -> bytes | None:

        

        from pandas.io.parquet import to_parquet



        return to_parquet(

            self,

            path,

            engine,

            compression=compression,

            index=index,

            partition_cols=partition_cols,

            storage_options=storage_options,

            **kwargs,

        )



    @overload

    def to_orc(

        self,

        path: None = ...,

        *,

        engine: Literal["pyarrow"] = ...,

        index: bool | None = ...,

        engine_kwargs: dict[str, Any] | None = ...,

    ) -> bytes: ...



    @overload

    def to_orc(

        self,

        path: FilePath | WriteBuffer[bytes],

        *,

        engine: Literal["pyarrow"] = ...,

        index: bool | None = ...,

        engine_kwargs: dict[str, Any] | None = ...,

    ) -> None: ...



    @overload

    def to_orc(

        self,

        path: FilePath | WriteBuffer[bytes] | None,

        *,

        engine: Literal["pyarrow"] = ...,

        index: bool | None = ...,

        engine_kwargs: dict[str, Any] | None = ...,

    ) -> bytes | None: ...



    def to_orc(

        self,

        path: FilePath | WriteBuffer[bytes] | None = None,

        *,

        engine: Literal["pyarrow"] = "pyarrow",

        index: bool | None = None,

        engine_kwargs: dict[str, Any] | None = None,

    ) -> bytes | None:

        

        from pandas.io.orc import to_orc



        return to_orc(

            self, path, engine=engine, index=index, engine_kwargs=engine_kwargs

        )



    @overload

    def to_html(

        self,

        buf: FilePath | WriteBuffer[str],

        *,

        columns: Axes | None = ...,

        col_space: ColspaceArgType | None = ...,

        header: bool = ...,

        index: bool = ...,

        na_rep: str = ...,

        formatters: FormattersType | None = ...,

        float_format: FloatFormatType | None = ...,

        sparsify: bool | None = ...,

        index_names: bool = ...,

        justify: str | None = ...,

        max_rows: int | None = ...,

        max_cols: int | None = ...,

        show_dimensions: bool | str = ...,

        decimal: str = ...,

        bold_rows: bool = ...,

        classes: str | list | tuple | None = ...,

        escape: bool = ...,

        notebook: bool = ...,

        border: int | bool | None = ...,

        table_id: str | None = ...,

        render_links: bool = ...,

        encoding: str | None = ...,

    ) -> None: ...



    @overload

    def to_html(

        self,

        buf: None = ...,

        *,

        columns: Axes | None = ...,

        col_space: ColspaceArgType | None = ...,

        header: bool = ...,

        index: bool = ...,

        na_rep: str = ...,

        formatters: FormattersType | None = ...,

        float_format: FloatFormatType | None = ...,

        sparsify: bool | None = ...,

        index_names: bool = ...,

        justify: str | None = ...,

        max_rows: int | None = ...,

        max_cols: int | None = ...,

        show_dimensions: bool | str = ...,

        decimal: str = ...,

        bold_rows: bool = ...,

        classes: str | list | tuple | None = ...,

        escape: bool = ...,

        notebook: bool = ...,

        border: int | bool | None = ...,

        table_id: str | None = ...,

        render_links: bool = ...,

        encoding: str | None = ...,

    ) -> str: ...



    @Substitution(

        header_type="bool",

        header="Whether to print column labels, default True",

        col_space_type="str or int, list or dict of int or str",

        col_space="The minimum width of each column in CSS length "

        "units.  An int is assumed to be px units.",

    )

    @Substitution(shared_params=fmt.common_docstring, returns=fmt.return_docstring)

    def to_html(

        self,

        buf: FilePath | WriteBuffer[str] | None = None,

        *,

        columns: Axes | None = None,

        col_space: ColspaceArgType | None = None,

        header: bool = True,

        index: bool = True,

        na_rep: str = "NaN",

        formatters: FormattersType | None = None,

        float_format: FloatFormatType | None = None,

        sparsify: bool | None = None,

        index_names: bool = True,

        justify: str | None = None,

        max_rows: int | None = None,

        max_cols: int | None = None,

        show_dimensions: bool | str = False,

        decimal: str = ".",

        bold_rows: bool = True,

        classes: str | list | tuple | None = None,

        escape: bool = True,

        notebook: bool = False,

        border: int | bool | None = None,

        table_id: str | None = None,

        render_links: bool = False,

        encoding: str | None = None,

    ) -> str | None:

        

        if justify is not None and justify not in fmt.VALID_JUSTIFY_PARAMETERS:

            raise ValueError("Invalid value for justify parameter")



        formatter = fmt.DataFrameFormatter(

            self,

            columns=columns,

            col_space=col_space,

            na_rep=na_rep,

            header=header,

            index=index,

            formatters=formatters,

            float_format=float_format,

            bold_rows=bold_rows,

            sparsify=sparsify,

            justify=justify,

            index_names=index_names,

            escape=escape,

            decimal=decimal,

            max_rows=max_rows,

            max_cols=max_cols,

            show_dimensions=show_dimensions,

        )

                                                               

        return fmt.DataFrameRenderer(formatter).to_html(

            buf=buf,

            classes=classes,

            notebook=notebook,

            border=border,

            encoding=encoding,

            table_id=table_id,

            render_links=render_links,

        )



    @overload

    def to_xml(

        self,

        path_or_buffer: None = ...,

        *,

        index: bool = ...,

        root_name: str | None = ...,

        row_name: str | None = ...,

        na_rep: str | None = ...,

        attr_cols: list[str] | None = ...,

        elem_cols: list[str] | None = ...,

        namespaces: dict[str | None, str] | None = ...,

        prefix: str | None = ...,

        encoding: str = ...,

        xml_declaration: bool | None = ...,

        pretty_print: bool | None = ...,

        parser: XMLParsers | None = ...,

        stylesheet: FilePath | ReadBuffer[str] | ReadBuffer[bytes] | None = ...,

        compression: CompressionOptions = ...,

        storage_options: StorageOptions | None = ...,

    ) -> str: ...



    @overload

    def to_xml(

        self,

        path_or_buffer: FilePath | WriteBuffer[bytes] | WriteBuffer[str],

        *,

        index: bool = ...,

        root_name: str | None = ...,

        row_name: str | None = ...,

        na_rep: str | None = ...,

        attr_cols: list[str] | None = ...,

        elem_cols: list[str] | None = ...,

        namespaces: dict[str | None, str] | None = ...,

        prefix: str | None = ...,

        encoding: str = ...,

        xml_declaration: bool | None = ...,

        pretty_print: bool | None = ...,

        parser: XMLParsers | None = ...,

        stylesheet: FilePath | ReadBuffer[str] | ReadBuffer[bytes] | None = ...,

        compression: CompressionOptions = ...,

        storage_options: StorageOptions | None = ...,

    ) -> None: ...



    @doc(

        storage_options=_shared_docs["storage_options"],

        compression_options=_shared_docs["compression_options"] % "path_or_buffer",

    )

    def to_xml(

        self,

        path_or_buffer: FilePath | WriteBuffer[bytes] | WriteBuffer[str] | None = None,

        *,

        index: bool = True,

        root_name: str | None = "data",

        row_name: str | None = "row",

        na_rep: str | None = None,

        attr_cols: list[str] | None = None,

        elem_cols: list[str] | None = None,

        namespaces: dict[str | None, str] | None = None,

        prefix: str | None = None,

        encoding: str = "utf-8",

        xml_declaration: bool | None = True,

        pretty_print: bool | None = True,

        parser: XMLParsers | None = "lxml",

        stylesheet: FilePath | ReadBuffer[str] | ReadBuffer[bytes] | None = None,

        compression: CompressionOptions = "infer",

        storage_options: StorageOptions | None = None,

    ) -> str | None:

        



        from pandas.io.formats.xml import (

            EtreeXMLFormatter,

            LxmlXMLFormatter,

        )



        lxml = import_optional_dependency("lxml.etree", errors="ignore")



        TreeBuilder: type[EtreeXMLFormatter | LxmlXMLFormatter]



        if parser == "lxml":

            if lxml is not None:

                TreeBuilder = LxmlXMLFormatter

            else:

                raise ImportError(

                    "lxml not found, please install or use the etree parser."

                )



        elif parser == "etree":

            TreeBuilder = EtreeXMLFormatter



        else:

            raise ValueError("Values for parser can only be lxml or etree.")



        xml_formatter = TreeBuilder(

            self,

            path_or_buffer=path_or_buffer,

            index=index,

            root_name=root_name,

            row_name=row_name,

            na_rep=na_rep,

            attr_cols=attr_cols,

            elem_cols=elem_cols,

            namespaces=namespaces,

            prefix=prefix,

            encoding=encoding,

            xml_declaration=xml_declaration,

            pretty_print=pretty_print,

            stylesheet=stylesheet,

            compression=compression,

            storage_options=storage_options,

        )



        return xml_formatter.write_output()



    def to_iceberg(

        self,

        table_identifier: str,

        catalog_name: str | None = None,

        *,

        catalog_properties: dict[str, Any] | None = None,

        location: str | None = None,

        append: bool = False,

        snapshot_properties: dict[str, str] | None = None,

    ) -> None:

        

        from pandas.io.iceberg import to_iceberg



        to_iceberg(

            self,

            table_identifier,

            catalog_name,

            catalog_properties=catalog_properties,

            location=location,

            append=append,

            snapshot_properties=snapshot_properties,

        )



                                                                            

    @doc(INFO_DOCSTRING, **frame_sub_kwargs)

    def info(

        self,

        verbose: bool | None = None,

        buf: WriteBuffer[str] | None = None,

        max_cols: int | None = None,

        memory_usage: bool | str | None = None,

        show_counts: bool | None = None,

    ) -> None:

        info = DataFrameInfo(

            data=self,

            memory_usage=memory_usage,

        )

        info.render(

            buf=buf,

            max_cols=max_cols,

            verbose=verbose,

            show_counts=show_counts,

        )



    def memory_usage(self, index: bool = True, deep: bool = False) -> Series:

        

        result = self._constructor_sliced(

            [c.memory_usage(index=False, deep=deep) for col, c in self.items()],

            index=self.columns,

            dtype=np.intp,

        )

        if index:

            index_memory_usage = self._constructor_sliced(

                self.index.memory_usage(deep=deep), index=["Index"]

            )

            result = index_memory_usage._append_internal(result)

        return result



    def transpose(

        self,

        *args,

        copy: bool | lib.NoDefault = lib.no_default,

    ) -> DataFrame:

        

        self._check_copy_deprecation(copy)

        nv.validate_transpose(args, {})

                            



        first_dtype = self.dtypes.iloc[0] if len(self.columns) else None



        if self._can_fast_transpose:

                                                                                

            new_vals = self._values.T



            result = self._constructor(

                new_vals,

                index=self.columns,

                columns=self.index,

                copy=False,

                dtype=new_vals.dtype,

            )

            if len(self) > 0:

                result._mgr.add_references(self._mgr)



        elif (

            self._is_homogeneous_type

            and first_dtype is not None

            and isinstance(first_dtype, ExtensionDtype)

        ):

            new_values: list

            if isinstance(first_dtype, BaseMaskedDtype):

                                                                                     

                from pandas.core.arrays.masked import (

                    transpose_homogeneous_masked_arrays,

                )



                new_values = transpose_homogeneous_masked_arrays(

                    cast(Sequence[BaseMaskedArray], self._iter_column_arrays())

                )

            elif isinstance(first_dtype, ArrowDtype):

                                                                                 

                from pandas.core.arrays.arrow.array import (

                    ArrowExtensionArray,

                    transpose_homogeneous_pyarrow,

                )



                new_values = transpose_homogeneous_pyarrow(

                    cast(Sequence[ArrowExtensionArray], self._iter_column_arrays())

                )

            else:

                                                                                        

                arr_typ = first_dtype.construct_array_type()

                values = self.values

                new_values = [

                    arr_typ._from_sequence(row, dtype=first_dtype) for row in values

                ]



            result = type(self)._from_arrays(

                new_values,

                index=self.columns,

                columns=self.index,

                verify_integrity=False,

            )



        else:

            new_arr = self.values.T

            result = self._constructor(

                new_arr,

                index=self.columns,

                columns=self.index,

                dtype=new_arr.dtype,

                                                              

                copy=False,

            )



        return result.__finalize__(self, method="transpose")



    @property

    def T(self) -> DataFrame:

        

        return self.transpose()



                                                                            

                      



    def _ixs(self, i: int, axis: AxisInt = 0) -> Series:

        

              

        if axis == 0:

            new_mgr = self._mgr.fast_xs(i)



            result = self._constructor_sliced_from_mgr(new_mgr, axes=new_mgr.axes)

            result._name = self.index[i]

            return result.__finalize__(self)



              

        else:

            col_mgr = self._mgr.iget(i)

            return self._box_col_values(col_mgr, i)



    def _get_column_array(self, i: int) -> ArrayLike:

        

        return self._mgr.iget_values(i)



    def _iter_column_arrays(self) -> Iterator[ArrayLike]:

        

        for i in range(len(self.columns)):

            yield self._get_column_array(i)



    def __getitem__(self, key):

        check_dict_or_set_indexers(key)

        key = lib.item_from_zerodim(key)

        key = com.apply_if_callable(key, self)



        if is_hashable(key) and not is_iterator(key) and not isinstance(key, slice):

                                                                         

                                                                                     



                                               

            is_mi = isinstance(self.columns, MultiIndex)

                                                           

                                                                      

            if not is_mi and (

                (self.columns.is_unique and key in self.columns)

                or key in self.columns.drop_duplicates(keep=False)

            ):

                return self._get_item(key)



            elif is_mi and self.columns.is_unique and key in self.columns:

                return self._getitem_multilevel(key)



                                        

        if isinstance(key, slice):

            return self._getitem_slice(key)



                                           

        if isinstance(key, DataFrame):

            return self.where(key)



                                            

        if com.is_bool_indexer(key):

            return self._getitem_bool_array(key)



                                                                               

                                                                    

        is_single_key = isinstance(key, tuple) or not is_list_like(key)



        if is_single_key:

            if self.columns.nlevels > 1:

                return self._getitem_multilevel(key)

            indexer = self.columns.get_loc(key)

            if is_integer(indexer):

                indexer = [indexer]

        else:

            if is_iterator(key):

                key = list(key)

            indexer = self.columns._get_indexer_strict(key, "columns")[1]



                                                 

        if getattr(indexer, "dtype", None) == bool:

            indexer = np.where(indexer)[0]



        if isinstance(indexer, slice):

            return self._slice(indexer, axis=1)



        data = self.take(indexer, axis=1)



        if is_single_key:

                                                                              

                                                                            

                                                                          

                                                                              

            if data.shape[1] == 1 and not isinstance(self.columns, MultiIndex):

                                                                   

                return data._get_item(key)



        return data



    def _getitem_bool_array(self, key):

                                                              

                                                                 

                                                                         

                                                                        

                                          

        if isinstance(key, Series) and not key.index.equals(self.index):

            warnings.warn(

                "Boolean Series key will be reindexed to match DataFrame index.",

                UserWarning,

                stacklevel=find_stack_level(),

            )

        elif len(key) != len(self.index):

            raise ValueError(

                f"Item wrong length {len(key)} instead of {len(self.index)}."

            )



                                                                      

                                              

        key = check_bool_indexer(self.index, key)



        if key.all():

            return self.copy(deep=False)



        indexer = key.nonzero()[0]

        return self.take(indexer, axis=0)



    def _getitem_multilevel(self, key):

                                      

        loc = self.columns.get_loc(key)

        if isinstance(loc, (slice, np.ndarray)):

            new_columns = self.columns[loc]

            result_columns = maybe_droplevels(new_columns, key)

            result = self.iloc[:, loc]

            result.columns = result_columns



                                                                         

                                                                            

                                                                         

                                                                          

                                                                       

                                                 

            if len(result.columns) == 1:

                                                                  

                                                                                   

                top = result.columns[0]

                if isinstance(top, tuple):

                    top = top[0]

                if top == "":

                    result = result[""]

                    if isinstance(result, Series):

                        result = self._constructor_sliced(

                            result, index=self.index, name=key

                        )



            return result

        else:

                                                                   

            return self._ixs(loc, axis=1)



    def _get_value(self, index, col, takeable: bool = False) -> Scalar:

        

        if takeable:

            series = self._ixs(col, axis=1)

            return series._values[index]



        series = self._get_item(col)



        if not isinstance(self.index, MultiIndex):

                                                                                    

                                                                               

                                                        

            row = self.index.get_loc(index)

            return series._values[row]



                                                                         

                                                                         

        loc = self.index._engine.get_loc(index)

        return series._values[loc]



    def isetitem(self, loc, value) -> None:

        

        if isinstance(value, DataFrame):

            if is_integer(loc):

                loc = [loc]



            if len(loc) != len(value.columns):

                raise ValueError(

                    f"Got {len(loc)} positions but value has {len(value.columns)} "

                    f"columns."

                )



            for i, idx in enumerate(loc):

                arraylike, refs = self._sanitize_column(value.iloc[:, i])

                self._iset_item_mgr(idx, arraylike, inplace=False, refs=refs)

            return



        arraylike, refs = self._sanitize_column(value)

        self._iset_item_mgr(loc, arraylike, inplace=False, refs=refs)



    def __setitem__(self, key, value) -> None:

        

        if not PYPY:

            if sys.getrefcount(self) <= 3:

                warnings.warn(

                    _chained_assignment_msg, ChainedAssignmentError, stacklevel=2

                )



        key = com.apply_if_callable(key, self)



                                      

        if isinstance(key, slice):

            slc = self.index._convert_slice_indexer(key, kind="getitem")

            return self._setitem_slice(slc, value)



        if isinstance(key, DataFrame) or getattr(key, "ndim", None) == 2:

            self._setitem_frame(key, value)

        elif isinstance(key, (Series, np.ndarray, list, Index)):

            self._setitem_array(key, value)

        elif isinstance(value, DataFrame):

            self._set_item_frame_value(key, value)

        elif (

            is_list_like(value)

            and not self.columns.is_unique

            and 1 < len(self.columns.get_indexer_for([key])) == len(value)

        ):

                                         

            self._setitem_array([key], value)

        else:

                        

            self._set_item(key, value)



    def _setitem_slice(self, key: slice, value) -> None:

                                                                  

                                                                   

                                          

        self.iloc[key] = value



    def _setitem_array(self, key, value) -> None:

                                                              

        if com.is_bool_indexer(key):

                                                 

            if len(key) != len(self.index):

                raise ValueError(

                    f"Item wrong length {len(key)} instead of {len(self.index)}!"

                )

            key = check_bool_indexer(self.index, key)

            indexer = key.nonzero()[0]

            if isinstance(value, DataFrame):

                                                            

                value = value.reindex(self.index.take(indexer))

            self.iloc[indexer] = value



        else:

                                                                   

                                                    



            if isinstance(value, DataFrame):

                check_key_length(self.columns, key, value)

                for k1, k2 in zip(key, value.columns):

                    self[k1] = value[k2]



            elif not is_list_like(value):

                for col in key:

                    self[col] = value



            elif isinstance(value, np.ndarray) and value.ndim == 2:

                self._iset_not_inplace(key, value)



            elif np.ndim(value) > 1:

                               

                value = DataFrame(value).values

                self._setitem_array(key, value)



            else:

                self._iset_not_inplace(key, value)



    def _iset_not_inplace(self, key, value) -> None:

                                                                           

                                                                           

                                                                

                                                                           

                                                             



        def igetitem(obj, i: int):

                                                                   

                                                         

            if isinstance(obj, np.ndarray):

                return obj[..., i]

            else:

                return obj[i]



        if self.columns.is_unique:

            if np.shape(value)[-1] != len(key):

                raise ValueError("Columns must be same length as key")



            for i, col in enumerate(key):

                self[col] = igetitem(value, i)



        else:

            ilocs = self.columns.get_indexer_non_unique(key)[0]

            if (ilocs < 0).any():

                                                 

                raise NotImplementedError



            if np.shape(value)[-1] != len(ilocs):

                raise ValueError("Columns must be same length as key")



            assert np.ndim(value) <= 2



            orig_columns = self.columns



                                                                       

                                                        

            try:

                self.columns = Index(range(len(self.columns)))

                for i, iloc in enumerate(ilocs):

                    self[iloc] = igetitem(value, i)

            finally:

                self.columns = orig_columns



    def _setitem_frame(self, key, value) -> None:

                                                            

                          

        if isinstance(key, np.ndarray):

            if key.shape != self.shape:

                raise ValueError("Array conditional must be same shape as self")

            key = self._constructor(key, **self._construct_axes_dict(), copy=False)



        if key.size and not all(is_bool_dtype(blk.dtype) for blk in key._mgr.blocks):

            raise TypeError(

                "Must pass DataFrame or 2-d ndarray with boolean values only"

            )



        self._where(-key, value, inplace=True)



    def _set_item_frame_value(self, key, value: DataFrame) -> None:

        self._ensure_valid_index(value)



                       

        if key in self.columns:

            loc = self.columns.get_loc(key)

            cols = self.columns[loc]

            len_cols = 1 if is_scalar(cols) or isinstance(cols, tuple) else len(cols)

            if len_cols != len(value.columns):

                raise ValueError("Columns must be same length as key")



                                                           

                                                         

            if isinstance(self.columns, MultiIndex) and isinstance(

                loc, (slice, Series, np.ndarray, Index)

            ):

                cols_droplevel = maybe_droplevels(cols, key)

                if len(cols_droplevel) and not cols_droplevel.equals(value.columns):

                    value = value.reindex(cols_droplevel, axis=1)



                for col, col_droplevel in zip(cols, cols_droplevel):

                    self[col] = value[col_droplevel]

                return



            if is_scalar(cols):

                self[cols] = value[value.columns[0]]

                return



            locs: np.ndarray | list

            if isinstance(loc, slice):

                locs = np.arange(loc.start, loc.stop, loc.step)

            elif is_scalar(loc):

                locs = [loc]

            else:

                locs = loc.nonzero()[0]



            return self.isetitem(locs, value)



        if len(value.columns) > 1:

            raise ValueError(

                "Cannot set a DataFrame with multiple columns to the single "

                f"column {key}"

            )

        elif len(value.columns) == 0:

            raise ValueError(

                f"Cannot set a DataFrame without columns to the column {key}"

            )



        self[key] = value[value.columns[0]]



    def _iset_item_mgr(

        self,

        loc: int | slice | np.ndarray,

        value,

        inplace: bool = False,

        refs: BlockValuesRefs | None = None,

    ) -> None:

                                                                                  

        self._mgr.iset(loc, value, inplace=inplace, refs=refs)



    def _set_item_mgr(

        self, key, value: ArrayLike, refs: BlockValuesRefs | None = None

    ) -> None:

        try:

            loc = self._info_axis.get_loc(key)

        except KeyError:

                                                          

            self._mgr.insert(len(self._info_axis), key, value, refs)

        else:

            self._iset_item_mgr(loc, value, refs=refs)



    def _iset_item(self, loc: int, value: Series, inplace: bool = True) -> None:

                                                                           

                                 

        self._iset_item_mgr(loc, value._values, inplace=inplace, refs=value._references)



    def _set_item(self, key, value) -> None:

        

        value, refs = self._sanitize_column(value)



        if (

            key in self.columns

            and value.ndim == 1

            and not isinstance(value.dtype, ExtensionDtype)

        ):

                                                            

            if not self.columns.is_unique or isinstance(self.columns, MultiIndex):

                existing_piece = self[key]

                if isinstance(existing_piece, DataFrame):

                    value = np.tile(value, (len(existing_piece.columns), 1)).T

                    refs = None



        self._set_item_mgr(key, value, refs)



    def _set_value(

        self, index: IndexLabel, col, value: Scalar, takeable: bool = False

    ) -> None:

        

        try:

            if takeable:

                icol = col

                iindex = cast(int, index)

            else:

                icol = self.columns.get_loc(col)

                iindex = self.index.get_loc(index)

            self._mgr.column_setitem(icol, iindex, value, inplace_only=True)



        except (KeyError, TypeError, ValueError, LossySetitemError):

                                                                             

                                                        

                                                                         

                                               

                                                                

            if takeable:

                self.iloc[index, col] = value

            else:

                self.loc[index, col] = value



        except InvalidIndexError as ii_err:

                                                                       

                                                        

            raise InvalidIndexError(

                f"You can only assign a scalar value not a {type(value)}"

            ) from ii_err



    def _ensure_valid_index(self, value) -> None:

        

                                                            

        if not len(self.index) and is_list_like(value) and len(value):

            if not isinstance(value, DataFrame):

                try:

                    value = Series(value)

                except (ValueError, NotImplementedError, TypeError) as err:

                    raise ValueError(

                        "Cannot set a frame with no defined index "

                        "and a value that cannot be converted to a Series"

                    ) from err



                                            

            index_copy = value.index.copy()

            if self.index.name is not None:

                index_copy.name = self.index.name



            self._mgr = self._mgr.reindex_axis(index_copy, axis=1, fill_value=np.nan)



    def _box_col_values(self, values: SingleBlockManager, loc: int) -> Series:

        

                                                                     

                                                      

        name = self.columns[loc]

                                                                   

        obj = self._constructor_sliced_from_mgr(values, axes=values.axes)

        obj._name = name

        return obj.__finalize__(self)



    def _get_item(self, item: Hashable) -> Series:

        loc = self.columns.get_loc(item)

        return self._ixs(loc, axis=1)



                                                                            

              



    @overload

    def query(

        self,

        expr: str,

        *,

        parser: Literal["pandas", "python"] = ...,

        engine: Literal["python", "numexpr"] | None = ...,

        local_dict: dict[str, Any] | None = ...,

        global_dict: dict[str, Any] | None = ...,

        resolvers: list[Mapping] | None = ...,

        level: int = ...,

        inplace: Literal[False] = ...,

    ) -> DataFrame: ...



    @overload

    def query(

        self,

        expr: str,

        *,

        parser: Literal["pandas", "python"] = ...,

        engine: Literal["python", "numexpr"] | None = ...,

        local_dict: dict[str, Any] | None = ...,

        global_dict: dict[str, Any] | None = ...,

        resolvers: list[Mapping] | None = ...,

        level: int = ...,

        inplace: Literal[True],

    ) -> None: ...



    @overload

    def query(

        self,

        expr: str,

        *,

        parser: Literal["pandas", "python"] = ...,

        engine: Literal["python", "numexpr"] | None = ...,

        local_dict: dict[str, Any] | None = ...,

        global_dict: dict[str, Any] | None = ...,

        resolvers: list[Mapping] | None = ...,

        level: int = ...,

        inplace: bool = ...,

    ) -> DataFrame | None: ...



    def query(

        self,

        expr: str,

        *,

        parser: Literal["pandas", "python"] = "pandas",

        engine: Literal["python", "numexpr"] | None = None,

        local_dict: dict[str, Any] | None = None,

        global_dict: dict[str, Any] | None = None,

        resolvers: list[Mapping] | None = None,

        level: int = 0,

        inplace: bool = False,

    ) -> DataFrame | None:

        

        inplace = validate_bool_kwarg(inplace, "inplace")

        if not isinstance(expr, str):

            msg = f"expr must be a string to be evaluated, {type(expr)} given"

            raise ValueError(msg)



        res = self.eval(

            expr,

            level=level + 1,

            parser=parser,

            target=None,

            engine=engine,

            local_dict=local_dict,

            global_dict=global_dict,

            resolvers=resolvers or (),

        )



        try:

            result = self.loc[res]

        except ValueError:

                                                                               

                         

            result = self[res]



        if inplace:

            self._update_inplace(result)

            return None

        else:

            return result



    @overload

    def eval(self, expr: str, *, inplace: Literal[False] = ..., **kwargs) -> Any: ...



    @overload

    def eval(self, expr: str, *, inplace: Literal[True], **kwargs) -> None: ...



    def eval(self, expr: str, *, inplace: bool = False, **kwargs) -> Any | None:

        

        from pandas.core.computation.eval import eval as _eval



        inplace = validate_bool_kwarg(inplace, "inplace")

        kwargs["level"] = kwargs.pop("level", 0) + 1

        index_resolvers = self._get_index_resolvers()

        column_resolvers = self._get_cleaned_column_resolvers()

        resolvers = column_resolvers, index_resolvers

        if "target" not in kwargs:

            kwargs["target"] = self

        kwargs["resolvers"] = tuple(kwargs.get("resolvers", ())) + resolvers



        return _eval(expr, inplace=inplace, **kwargs)



    def select_dtypes(self, include=None, exclude=None) -> DataFrame:

        

        if not is_list_like(include):

            include = (include,) if include is not None else ()

        if not is_list_like(exclude):

            exclude = (exclude,) if exclude is not None else ()



        selection = (frozenset(include), frozenset(exclude))



        if not any(selection):

            raise ValueError("at least one of include or exclude must be nonempty")



                                                                           

        def check_int_infer_dtype(dtypes):

            converted_dtypes: list[type] = []

            for dtype in dtypes:

                                                                                      

                                                                

                if (isinstance(dtype, str) and dtype == "int") or (dtype is int):

                    converted_dtypes.append(np.int32)

                    converted_dtypes.append(np.int64)

                elif dtype == "float" or dtype is float:

                                                                                        

                    converted_dtypes.extend([np.float64, np.float32])

                else:

                    converted_dtypes.append(infer_dtype_from_object(dtype))

            return frozenset(converted_dtypes)



        include = check_int_infer_dtype(include)

        exclude = check_int_infer_dtype(exclude)



        for dtypes in (include, exclude):

            invalidate_string_dtypes(dtypes)



                                         

        if not include.isdisjoint(exclude):

            raise ValueError(f"include and exclude overlap on {(include & exclude)}")



        def dtype_predicate(dtype: DtypeObj, dtypes_set) -> bool:

                                                                               

            dtype = dtype if not isinstance(dtype, ArrowDtype) else dtype.numpy_dtype

            return issubclass(dtype.type, tuple(dtypes_set)) or (

                np.number in dtypes_set

                and getattr(dtype, "_is_numeric", False)

                and not is_bool_dtype(dtype)

            )



        def predicate(arr: ArrayLike) -> bool:

            dtype = arr.dtype

            if include:

                if not dtype_predicate(dtype, include):

                    return False



            if exclude:

                if dtype_predicate(dtype, exclude):

                    return False



            return True



        mgr = self._mgr._get_data_subset(predicate).copy(deep=False)

        return self._constructor_from_mgr(mgr, axes=mgr.axes).__finalize__(self)



    def insert(

        self,

        loc: int,

        column: Hashable,

        value: object,

        allow_duplicates: bool | lib.NoDefault = lib.no_default,

    ) -> None:

        

        if allow_duplicates is lib.no_default:

            allow_duplicates = False

        if allow_duplicates and not self.flags.allows_duplicate_labels:

            raise ValueError(

                "Cannot specify 'allow_duplicates=True' when "

                "'self.flags.allows_duplicate_labels' is False."

            )

        if not allow_duplicates and column in self.columns:

                                                        

            raise ValueError(f"cannot insert {column}, already exists")

        if not is_integer(loc):

            raise TypeError("loc must be int")

                                                          

        loc = int(loc)

        if isinstance(value, DataFrame) and len(value.columns) > 1:

            raise ValueError(

                f"Expected a one-dimensional object, got a DataFrame with "

                f"{len(value.columns)} columns instead."

            )

        elif isinstance(value, DataFrame):

            value = value.iloc[:, 0]



        value, refs = self._sanitize_column(value)

        self._mgr.insert(loc, column, value, refs=refs)



    def assign(self, **kwargs) -> DataFrame:

        

        data = self.copy(deep=False)



        for k, v in kwargs.items():

            data[k] = com.apply_if_callable(v, data)

        return data



    def _sanitize_column(self, value) -> tuple[ArrayLike, BlockValuesRefs | None]:

        

        self._ensure_valid_index(value)



                                                                   

        assert not isinstance(value, DataFrame)

        if is_dict_like(value):

            if not isinstance(value, Series):

                value = Series(value)

            return _reindex_for_setitem(value, self.index)



        if is_list_like(value):

            com.require_length_match(value, self.index)

        return sanitize_array(value, self.index, copy=True, allow_2d=True), None



    @property

    def _series(self):

        return {item: self._ixs(idx, axis=1) for idx, item in enumerate(self.columns)}



                                                                            

                              



    def _reindex_multi(self, axes: dict[str, Index], fill_value) -> DataFrame:

        



        new_index, row_indexer = self.index.reindex(axes["index"])

        new_columns, col_indexer = self.columns.reindex(axes["columns"])



        if row_indexer is not None and col_indexer is not None:

                                                                       

                                

                                                                              

                                                                             

                                       

            indexer = row_indexer, col_indexer

            new_values = take_2d_multi(self.values, indexer, fill_value=fill_value)

            return self._constructor(

                new_values, index=new_index, columns=new_columns, copy=False

            )

        else:

            return self._reindex_with_indexers(

                {0: [new_index, row_indexer], 1: [new_columns, col_indexer]},

                fill_value=fill_value,

            )



    @Appender(

        """
        Examples
        --------
        >>> df = pd.DataFrame({"A": [1, 2, 3], "B": [4, 5, 6]})

        Change the row labels.

        >>> df.set_axis(['a', 'b', 'c'], axis='index')
           A  B
        a  1  4
        b  2  5
        c  3  6

        Change the column labels.

        >>> df.set_axis(['I', 'II'], axis='columns')
           I  II
        0  1   4
        1  2   5
        2  3   6
        """

    )

    @Substitution(

        klass=_shared_doc_kwargs["klass"],

        axes_single_arg=_shared_doc_kwargs["axes_single_arg"],

        extended_summary_sub=" column or",

        axis_description_sub=", and 1 identifies the columns",

        see_also_sub=" or columns",

    )

    @Appender(NDFrame.set_axis.__doc__)

    def set_axis(

        self,

        labels,

        *,

        axis: Axis = 0,

        copy: bool | lib.NoDefault = lib.no_default,

    ) -> DataFrame:

        return super().set_axis(labels, axis=axis, copy=copy)



    @doc(

        NDFrame.reindex,

        klass=_shared_doc_kwargs["klass"],

        optional_reindex=_shared_doc_kwargs["optional_reindex"],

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

    ) -> DataFrame:

        return super().reindex(

            labels=labels,

            index=index,

            columns=columns,

            axis=axis,

            method=method,

            level=level,

            fill_value=fill_value,

            limit=limit,

            tolerance=tolerance,

            copy=copy,

        )



    @overload

    def drop(

        self,

        labels: IndexLabel | ListLike = ...,

        *,

        axis: Axis = ...,

        index: IndexLabel | ListLike = ...,

        columns: IndexLabel | ListLike = ...,

        level: Level = ...,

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

        level: Level = ...,

        inplace: Literal[False] = ...,

        errors: IgnoreRaise = ...,

    ) -> DataFrame: ...



    @overload

    def drop(

        self,

        labels: IndexLabel | ListLike = ...,

        *,

        axis: Axis = ...,

        index: IndexLabel | ListLike = ...,

        columns: IndexLabel | ListLike = ...,

        level: Level = ...,

        inplace: bool = ...,

        errors: IgnoreRaise = ...,

    ) -> DataFrame | None: ...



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

    ) -> DataFrame | None:

        

        return super().drop(

            labels=labels,

            axis=axis,

            index=index,

            columns=columns,

            level=level,

            inplace=inplace,

            errors=errors,

        )



    @overload

    def rename(

        self,

        mapper: Renamer | None = ...,

        *,

        index: Renamer | None = ...,

        columns: Renamer | None = ...,

        axis: Axis | None = ...,

        copy: bool | lib.NoDefault = lib.no_default,

        inplace: Literal[True],

        level: Level = ...,

        errors: IgnoreRaise = ...,

    ) -> None: ...



    @overload

    def rename(

        self,

        mapper: Renamer | None = ...,

        *,

        index: Renamer | None = ...,

        columns: Renamer | None = ...,

        axis: Axis | None = ...,

        copy: bool | lib.NoDefault = lib.no_default,

        inplace: Literal[False] = ...,

        level: Level = ...,

        errors: IgnoreRaise = ...,

    ) -> DataFrame: ...



    @overload

    def rename(

        self,

        mapper: Renamer | None = ...,

        *,

        index: Renamer | None = ...,

        columns: Renamer | None = ...,

        axis: Axis | None = ...,

        copy: bool | lib.NoDefault = lib.no_default,

        inplace: bool = ...,

        level: Level = ...,

        errors: IgnoreRaise = ...,

    ) -> DataFrame | None: ...



    def rename(

        self,

        mapper: Renamer | None = None,

        *,

        index: Renamer | None = None,

        columns: Renamer | None = None,

        axis: Axis | None = None,

        copy: bool | lib.NoDefault = lib.no_default,

        inplace: bool = False,

        level: Level | None = None,

        errors: IgnoreRaise = "ignore",

    ) -> DataFrame | None:

        

        self._check_copy_deprecation(copy)

        return super()._rename(

            mapper=mapper,

            index=index,

            columns=columns,

            axis=axis,

            inplace=inplace,

            level=level,

            errors=errors,

        )



    def pop(self, item: Hashable) -> Series:

        

        return super().pop(item=item)



    @overload

    def _replace_columnwise(

        self, mapping: dict[Hashable, tuple[Any, Any]], inplace: Literal[True], regex

    ) -> None: ...



    @overload

    def _replace_columnwise(

        self, mapping: dict[Hashable, tuple[Any, Any]], inplace: Literal[False], regex

    ) -> Self: ...



    def _replace_columnwise(

        self, mapping: dict[Hashable, tuple[Any, Any]], inplace: bool, regex

    ) -> Self | None:

        

                             

        res = self if inplace else self.copy(deep=False)

        ax = self.columns



        for i, ax_value in enumerate(ax):

            if ax_value in mapping:

                ser = self.iloc[:, i]



                target, value = mapping[ax_value]

                newobj = ser.replace(target, value, regex=regex)



                res._iset_item(i, newobj, inplace=inplace)



        if inplace:

            return None

        return res.__finalize__(self)



    @doc(NDFrame.shift, klass=_shared_doc_kwargs["klass"])

    def shift(

        self,

        periods: int | Sequence[int] = 1,

        freq: Frequency | None = None,

        axis: Axis = 0,

        fill_value: Hashable = lib.no_default,

        suffix: str | None = None,

    ) -> DataFrame:

        if freq is not None and fill_value is not lib.no_default:

                      

            raise ValueError(

                "Passing a 'freq' together with a 'fill_value' is not allowed."

            )



        if self.empty and freq is None:

            return self.copy()



        axis = self._get_axis_number(axis)



        if is_list_like(periods):

            periods = cast(Sequence, periods)

            if axis == 1:

                raise ValueError(

                    "If `periods` contains multiple shifts, `axis` cannot be 1."

                )

            if len(periods) == 0:

                raise ValueError("If `periods` is an iterable, it cannot be empty.")

            from pandas.core.reshape.concat import concat



            shifted_dataframes = []

            for period in periods:

                if not is_integer(period):

                    raise TypeError(

                        f"Periods must be integer, but {period} is {type(period)}."

                    )

                period = cast(int, period)

                shifted_dataframes.append(

                    super()

                    .shift(periods=period, freq=freq, axis=axis, fill_value=fill_value)

                    .add_suffix(f"{suffix}_{period}" if suffix else f"_{period}")

                )

            return concat(shifted_dataframes, axis=1)

        elif suffix:

            raise ValueError("Cannot specify `suffix` if `periods` is an int.")

        periods = cast(int, periods)



        ncols = len(self.columns)

        if axis == 1 and periods != 0 and ncols > 0 and freq is None:

            if fill_value is lib.no_default:

                                                                      



                                                                                    

                label = self.columns[0]



                if periods > 0:

                    result = self.iloc[:, :-periods]

                    for col in range(min(ncols, abs(periods))):

                                                                                  

                                                                    

                        filler = self.iloc[:, 0].shift(len(self))

                        result.insert(0, label, filler, allow_duplicates=True)

                else:

                    result = self.iloc[:, -periods:]

                    for col in range(min(ncols, abs(periods))):

                                                                    

                        filler = self.iloc[:, -1].shift(len(self))

                        result.insert(

                            len(result.columns), label, filler, allow_duplicates=True

                        )



                result.columns = self.columns.copy()

                return result

            elif len(self._mgr.blocks) > 1 or (

                                                                     

                                                                         

                                                                  

                                                                 

                not can_hold_element(self._mgr.blocks[0].values, fill_value)

            ):

                                                                     

                                                                     

                nper = abs(periods)

                nper = min(nper, ncols)

                if periods > 0:

                    indexer = np.array(

                        [-1] * nper + list(range(ncols - periods)), dtype=np.intp

                    )

                else:

                    indexer = np.array(

                        list(range(nper, ncols)) + [-1] * nper, dtype=np.intp

                    )

                mgr = self._mgr.reindex_indexer(

                    self.columns,

                    indexer,

                    axis=0,

                    fill_value=fill_value,

                    allow_dups=True,

                )

                res_df = self._constructor_from_mgr(mgr, axes=mgr.axes)

                return res_df.__finalize__(self, method="shift")

            else:

                return self.T.shift(periods=periods, fill_value=fill_value).T



        return super().shift(

            periods=periods, freq=freq, axis=axis, fill_value=fill_value

        )



    @overload

    def set_index(

        self,

        keys,

        *,

        drop: bool = ...,

        append: bool = ...,

        inplace: Literal[False] = ...,

        verify_integrity: bool = ...,

    ) -> DataFrame: ...



    @overload

    def set_index(

        self,

        keys,

        *,

        drop: bool = ...,

        append: bool = ...,

        inplace: Literal[True],

        verify_integrity: bool = ...,

    ) -> None: ...



    def set_index(

        self,

        keys,

        *,

        drop: bool = True,

        append: bool = False,

        inplace: bool = False,

        verify_integrity: bool = False,

    ) -> DataFrame | None:

        

        inplace = validate_bool_kwarg(inplace, "inplace")

        self._check_inplace_and_allows_duplicate_labels(inplace)

        if not isinstance(keys, list):

            keys = [keys]



        err_msg = (

            'The parameter "keys" may be a column key, one-dimensional '

            "array, or a list containing only valid column keys and "

            "one-dimensional arrays."

        )



        missing: list[Hashable] = []

        for col in keys:

            if isinstance(col, (Index, Series, np.ndarray, list, abc.Iterator)):

                                                                     

                                                       

                if getattr(col, "ndim", 1) != 1:

                    raise ValueError(err_msg)

            else:

                                                                   

                try:

                    found = col in self.columns

                except TypeError as err:

                    raise TypeError(

                        f"{err_msg}. Received column of type {type(col)}"

                    ) from err

                else:

                    if not found:

                        missing.append(col)



        if missing:

            raise KeyError(f"None of {missing} are in the columns")



        if inplace:

            frame = self

        else:

            frame = self.copy(deep=False)



        arrays: list[Index] = []

        names: list[Hashable] = []

        if append:

            names = list(self.index.names)

            if isinstance(self.index, MultiIndex):

                arrays.extend(

                    self.index._get_level_values(i) for i in range(self.index.nlevels)

                )

            else:

                arrays.append(self.index)



        to_remove: set[Hashable] = set()

        for col in keys:

            if isinstance(col, MultiIndex):

                arrays.extend(col._get_level_values(n) for n in range(col.nlevels))

                names.extend(col.names)

            elif isinstance(col, (Index, Series)):

                                                              



                                                                               

                                                           

                arrays.append(col)                          

                names.append(col.name)

            elif isinstance(col, (list, np.ndarray)):

                                                                               

                                                               

                arrays.append(col)                          

                names.append(None)

            elif isinstance(col, abc.Iterator):

                                                                               

                                               

                arrays.append(list(col))                          

                names.append(None)

                                                       

            else:

                arrays.append(frame[col])

                names.append(col)

                if drop:

                    to_remove.add(col)



            if len(arrays[-1]) != len(self):

                                                                             

                                                                               

                raise ValueError(

                    f"Length mismatch: Expected {len(self)} rows, "

                    f"received array of length {len(arrays[-1])}"

                )



        index = ensure_index_from_sequences(arrays, names)



        if verify_integrity and not index.is_unique:

            duplicates = index[index.duplicated()].unique()

            raise ValueError(f"Index has duplicate keys: {duplicates}")



                                                                             

        for c in to_remove:

            del frame[c]



                               

        index._cleanup()



        frame.index = index



        if not inplace:

            return frame

        return None



    @overload

    def reset_index(

        self,

        level: IndexLabel = ...,

        *,

        drop: bool = ...,

        inplace: Literal[False] = ...,

        col_level: Hashable = ...,

        col_fill: Hashable = ...,

        allow_duplicates: bool | lib.NoDefault = ...,

        names: Hashable | Sequence[Hashable] | None = None,

    ) -> DataFrame: ...



    @overload

    def reset_index(

        self,

        level: IndexLabel = ...,

        *,

        drop: bool = ...,

        inplace: Literal[True],

        col_level: Hashable = ...,

        col_fill: Hashable = ...,

        allow_duplicates: bool | lib.NoDefault = ...,

        names: Hashable | Sequence[Hashable] | None = None,

    ) -> None: ...



    @overload

    def reset_index(

        self,

        level: IndexLabel = ...,

        *,

        drop: bool = ...,

        inplace: bool = ...,

        col_level: Hashable = ...,

        col_fill: Hashable = ...,

        allow_duplicates: bool | lib.NoDefault = ...,

        names: Hashable | Sequence[Hashable] | None = None,

    ) -> DataFrame | None: ...



    def reset_index(

        self,

        level: IndexLabel | None = None,

        *,

        drop: bool = False,

        inplace: bool = False,

        col_level: Hashable = 0,

        col_fill: Hashable = "",

        allow_duplicates: bool | lib.NoDefault = lib.no_default,

        names: Hashable | Sequence[Hashable] | None = None,

    ) -> DataFrame | None:

        

        inplace = validate_bool_kwarg(inplace, "inplace")

        self._check_inplace_and_allows_duplicate_labels(inplace)

        if inplace:

            new_obj = self

        else:

            new_obj = self.copy(deep=False)

        if allow_duplicates is not lib.no_default:

            allow_duplicates = validate_bool_kwarg(allow_duplicates, "allow_duplicates")



        new_index = default_index(len(new_obj))

        if level is not None:

            if not isinstance(level, (tuple, list)):

                level = [level]

            level = [self.index._get_level_number(lev) for lev in level]

            if len(level) < self.index.nlevels:

                new_index = self.index.droplevel(level)



        if not drop:

            to_insert: Iterable[tuple[Any, Any | None]]



            default = "index" if "index" not in self else "level_0"

            names = self.index._get_default_index_names(names, default)



            if isinstance(self.index, MultiIndex):

                to_insert = zip(reversed(self.index.levels), reversed(self.index.codes))

            else:

                to_insert = ((self.index, None),)



            multi_col = isinstance(self.columns, MultiIndex)

            for j, (lev, lab) in enumerate(to_insert, start=1):

                i = self.index.nlevels - j

                if level is not None and i not in level:

                    continue

                name = names[i]

                if multi_col:

                    col_name = list(name) if isinstance(name, tuple) else [name]

                    if col_fill is None:

                        if len(col_name) not in (1, self.columns.nlevels):

                            raise ValueError(

                                "col_fill=None is incompatible "

                                f"with incomplete column name {name}"

                            )

                        col_fill = col_name[0]



                    lev_num = self.columns._get_level_number(col_level)

                    name_lst = [col_fill] * lev_num + col_name

                    missing = self.columns.nlevels - len(name_lst)

                    name_lst += [col_fill] * missing

                    name = tuple(name_lst)



                                                            

                level_values = lev._values

                if level_values.dtype == np.object_:

                    level_values = lib.maybe_convert_objects(level_values)



                if lab is not None:

                                                                          

                    level_values = algorithms.take(

                        level_values, lab, allow_fill=True, fill_value=lev._na_value

                    )



                new_obj.insert(

                    0,

                    name,

                    level_values,

                    allow_duplicates=allow_duplicates,

                )



        new_obj.index = new_index

        if not inplace:

            return new_obj



        return None



                                                                            

                                     



    @doc(NDFrame.isna, klass=_shared_doc_kwargs["klass"])

    def isna(self) -> DataFrame:

        res_mgr = self._mgr.isna(func=isna)

        result = self._constructor_from_mgr(res_mgr, axes=res_mgr.axes)

        return result.__finalize__(self, method="isna")



    @doc(NDFrame.isna, klass=_shared_doc_kwargs["klass"])

    def isnull(self) -> DataFrame:

        

        return self.isna()



    @doc(NDFrame.notna, klass=_shared_doc_kwargs["klass"])

    def notna(self) -> DataFrame:

        return ~self.isna()



    @doc(NDFrame.notna, klass=_shared_doc_kwargs["klass"])

    def notnull(self) -> DataFrame:

        

        return ~self.isna()



    @overload

    def dropna(

        self,

        *,

        axis: Axis = ...,

        how: AnyAll | lib.NoDefault = ...,

        thresh: int | lib.NoDefault = ...,

        subset: IndexLabel = ...,

        inplace: Literal[False] = ...,

        ignore_index: bool = ...,

    ) -> DataFrame: ...



    @overload

    def dropna(

        self,

        *,

        axis: Axis = ...,

        how: AnyAll | lib.NoDefault = ...,

        thresh: int | lib.NoDefault = ...,

        subset: IndexLabel = ...,

        inplace: Literal[True],

        ignore_index: bool = ...,

    ) -> None: ...



    def dropna(

        self,

        *,

        axis: Axis = 0,

        how: AnyAll | lib.NoDefault = lib.no_default,

        thresh: int | lib.NoDefault = lib.no_default,

        subset: IndexLabel | AnyArrayLike | None = None,

        inplace: bool = False,

        ignore_index: bool = False,

    ) -> DataFrame | None:

        

        if (how is not lib.no_default) and (thresh is not lib.no_default):

            raise TypeError(

                "You cannot set both the how and thresh arguments at the same time."

            )



        if how is lib.no_default:

            how = "any"



        inplace = validate_bool_kwarg(inplace, "inplace")

        if isinstance(axis, (tuple, list)):

                     

            raise TypeError("supplying multiple axes to axis is no longer supported.")



        axis = self._get_axis_number(axis)

        agg_axis = 1 - axis



        agg_obj = self

        if subset is not None:

                                     

            if not is_list_like(subset):

                subset = [cast(Hashable, subset)]

            ax = self._get_axis(agg_axis)

            indices = ax.get_indexer_for(subset)

            check = indices == -1

            if check.any():

                raise KeyError(np.array(subset)[check].tolist())

            agg_obj = self.take(indices, axis=agg_axis)



        if thresh is not lib.no_default:

            count = agg_obj.count(axis=agg_axis)

            mask = count >= thresh

        elif how == "any":

                                                                                    

            mask = notna(agg_obj).all(axis=agg_axis, bool_only=False)

        elif how == "all":

                                                                

            mask = notna(agg_obj).any(axis=agg_axis, bool_only=False)

        else:

            raise ValueError(f"invalid how option: {how}")



        if np.all(mask):

            result = self.copy(deep=False)

        else:

            result = self.loc(axis=axis)[mask]



        if ignore_index:

            result.index = default_index(len(result))



        if not inplace:

            return result

        self._update_inplace(result)

        return None



    @overload

    def drop_duplicates(

        self,

        subset: Hashable | Iterable[Hashable] | None = ...,

        *,

        keep: DropKeep = ...,

        inplace: Literal[True],

        ignore_index: bool = ...,

    ) -> None: ...



    @overload

    def drop_duplicates(

        self,

        subset: Hashable | Iterable[Hashable] | None = ...,

        *,

        keep: DropKeep = ...,

        inplace: Literal[False] = ...,

        ignore_index: bool = ...,

    ) -> DataFrame: ...



    @overload

    def drop_duplicates(

        self,

        subset: Hashable | Iterable[Hashable] | None = ...,

        *,

        keep: DropKeep = ...,

        inplace: bool = ...,

        ignore_index: bool = ...,

    ) -> DataFrame | None: ...



    def drop_duplicates(

        self,

        subset: Hashable | Iterable[Hashable] | None = None,

        *,

        keep: DropKeep = "first",

        inplace: bool = False,

        ignore_index: bool = False,

    ) -> DataFrame | None:

        

        if self.empty:

            return self.copy(deep=False)



        inplace = validate_bool_kwarg(inplace, "inplace")

        ignore_index = validate_bool_kwarg(ignore_index, "ignore_index")



        result = self[-self.duplicated(subset, keep=keep)]

        if ignore_index:

            result.index = default_index(len(result))



        if inplace:

            self._update_inplace(result)

            return None

        else:

            return result



    def duplicated(

        self,

        subset: Hashable | Iterable[Hashable] | None = None,

        keep: DropKeep = "first",

    ) -> Series:

        



        if self.empty:

            return self._constructor_sliced(dtype=bool)



        def f(vals) -> tuple[np.ndarray, int]:

            labels, shape = algorithms.factorize(vals, size_hint=len(self))

            return labels.astype("i8"), len(shape)



        if subset is None:

            subset = self.columns

        elif (

            not np.iterable(subset)

            or isinstance(subset, str)

            or (isinstance(subset, tuple) and subset in self.columns)

        ):

            subset = (subset,)



                                                                     

        subset = cast(Sequence, subset)



                                                                     

                                                                               

                                 

        diff = set(subset) - set(self.columns)

        if diff:

            raise KeyError(Index(diff))



        if len(subset) == 1 and self.columns.is_unique:

                                                                

            result = self[next(iter(subset))].duplicated(keep)

            result.name = None

        else:

            vals = (col.values for name, col in self.items() if name in subset)

            labels, shape = map(list, zip(*map(f, vals)))



            ids = get_group_index(labels, tuple(shape), sort=False, xnull=False)

            result = self._constructor_sliced(duplicated(ids, keep), index=self.index)

        return result.__finalize__(self, method="duplicated")



                                                                            

             

                                                                             

    @overload                          

    def sort_values(

        self,

        by: IndexLabel,

        *,

        axis: Axis = ...,

        ascending=...,

        inplace: Literal[False] = ...,

        kind: SortKind = ...,

        na_position: NaPosition = ...,

        ignore_index: bool = ...,

        key: ValueKeyFunc = ...,

    ) -> DataFrame: ...



    @overload

    def sort_values(

        self,

        by: IndexLabel,

        *,

        axis: Axis = ...,

        ascending=...,

        inplace: Literal[True],

        kind: SortKind = ...,

        na_position: str = ...,

        ignore_index: bool = ...,

        key: ValueKeyFunc = ...,

    ) -> None: ...



    def sort_values(

        self,

        by: IndexLabel,

        *,

        axis: Axis = 0,

        ascending: bool | list[bool] | tuple[bool, ...] = True,

        inplace: bool = False,

        kind: SortKind = "quicksort",

        na_position: str = "last",

        ignore_index: bool = False,

        key: ValueKeyFunc | None = None,

    ) -> DataFrame | None:

        

        inplace = validate_bool_kwarg(inplace, "inplace")

        axis = self._get_axis_number(axis)

        ascending = validate_ascending(ascending)

        if not isinstance(by, list):

            by = [by]

                                                                                     

                          

        if is_sequence(ascending) and (

            len(by) != len(ascending)                          

        ):

                                                                           

                                            

            raise ValueError(

                f"Length of ascending ({len(ascending)})"                          

                f" != length of by ({len(by)})"

            )

        if len(by) > 1:

            keys = (self._get_label_or_level_values(x, axis=axis) for x in by)



                                                                    

            if key is not None:

                keys_data = [Series(k, name=name) for (k, name) in zip(keys, by)]

            else:

                                                                   

                                                                              

                                             

                keys_data = list(keys)                          



            indexer = lexsort_indexer(

                keys_data, orders=ascending, na_position=na_position, key=key

            )

        elif by:

                          



            k = self._get_label_or_level_values(by[0], axis=axis)



                                                                   

            if key is not None:

                                                                              

                                                        

                k = Series(k, name=by[0])                            



            if isinstance(ascending, (tuple, list)):

                ascending = ascending[0]



            indexer = nargsort(

                k, kind=kind, ascending=ascending, na_position=na_position, key=key

            )

        else:

            if inplace:

                return self._update_inplace(self)

            else:

                return self.copy(deep=False)



        if is_range_indexer(indexer, len(indexer)):

            result = self.copy(deep=False)

            if ignore_index:

                result.index = default_index(len(result))



            if inplace:

                return self._update_inplace(result)

            else:

                return result



        new_data = self._mgr.take(

            indexer, axis=self._get_block_manager_axis(axis), verify=False

        )



        if ignore_index:

            new_data.set_axis(

                self._get_block_manager_axis(axis), default_index(len(indexer))

            )



        result = self._constructor_from_mgr(new_data, axes=new_data.axes)

        if inplace:

            return self._update_inplace(result)

        else:

            return result.__finalize__(self, method="sort_values")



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

    ) -> DataFrame: ...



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

    ) -> DataFrame | None: ...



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

    ) -> DataFrame | None:

        

        return super().sort_index(

            axis=axis,

            level=level,

            ascending=ascending,

            inplace=inplace,

            kind=kind,

            na_position=na_position,

            sort_remaining=sort_remaining,

            ignore_index=ignore_index,

            key=key,

        )



    def value_counts(

        self,

        subset: IndexLabel | None = None,

        normalize: bool = False,

        sort: bool = True,

        ascending: bool = False,

        dropna: bool = True,

    ) -> Series:

        

        if subset is None:

            subset = self.columns.tolist()



        name = "proportion" if normalize else "count"

        counts = self.groupby(

            subset, sort=False, dropna=dropna, observed=False

        )._grouper.size()

        counts.name = name



        if sort:

            counts = counts.sort_values(ascending=ascending)

        if normalize:

            counts /= counts.sum()



                                                                      

        if is_list_like(subset) and len(subset) == 1:                          

            counts.index = MultiIndex.from_arrays(

                [counts.index], names=[counts.index.name]

            )



        return counts



    def nlargest(

        self, n: int, columns: IndexLabel, keep: NsmallestNlargestKeep = "first"

    ) -> DataFrame:

        

        return selectn.SelectNFrame(self, n=n, keep=keep, columns=columns).nlargest()



    def nsmallest(

        self, n: int, columns: IndexLabel, keep: NsmallestNlargestKeep = "first"

    ) -> DataFrame:

        

        return selectn.SelectNFrame(self, n=n, keep=keep, columns=columns).nsmallest()



    def swaplevel(self, i: Axis = -2, j: Axis = -1, axis: Axis = 0) -> DataFrame:

        

        result = self.copy(deep=False)



        axis = self._get_axis_number(axis)



        if not isinstance(result._get_axis(axis), MultiIndex):                    

            raise TypeError("Can only swap levels on a hierarchical axis.")



        if axis == 0:

            assert isinstance(result.index, MultiIndex)

            result.index = result.index.swaplevel(i, j)

        else:

            assert isinstance(result.columns, MultiIndex)

            result.columns = result.columns.swaplevel(i, j)

        return result



    def reorder_levels(self, order: Sequence[int | str], axis: Axis = 0) -> DataFrame:

        

        axis = self._get_axis_number(axis)

        if not isinstance(self._get_axis(axis), MultiIndex):                    

            raise TypeError("Can only reorder levels on a hierarchical axis.")



        result = self.copy(deep=False)



        if axis == 0:

            assert isinstance(result.index, MultiIndex)

            result.index = result.index.reorder_levels(order)

        else:

            assert isinstance(result.columns, MultiIndex)

            result.columns = result.columns.reorder_levels(order)

        return result



                                                                            

                        



    def _cmp_method(self, other, op):

        axis: Literal[1] = 1                                       



        self, other = self._align_for_op(other, axis, flex=False, level=None)



                                                          

        new_data = self._dispatch_frame_op(other, op, axis=axis)

        return self._construct_result(new_data, other=other)



    def _arith_method(self, other, op):

        if self._should_reindex_frame_op(other, op, 1, None, None):

            return self._arith_method_with_reindex(other, op)



        axis: Literal[1] = 1                                       

        other = ops.maybe_prepare_scalar_for_op(other, (self.shape[axis],))



        self, other = self._align_for_op(other, axis, flex=True, level=None)



        with np.errstate(all="ignore"):

            new_data = self._dispatch_frame_op(other, op, axis=axis)

        return self._construct_result(new_data, other=other)



    _logical_method = _arith_method



    def _dispatch_frame_op(

        self, right, func: Callable, axis: AxisInt | None = None

    ) -> DataFrame:

        

                                                                              

        array_op = ops.get_array_op(func)



        right = lib.item_from_zerodim(right)

        if not is_list_like(right):

                                                                   

            bm = self._mgr.apply(array_op, right=right)

            return self._constructor_from_mgr(bm, axes=bm.axes)



        elif isinstance(right, DataFrame):

            assert self.index.equals(right.index)

            assert self.columns.equals(right.columns)

                                                                             

                                                            

                                               



                                                                       

            bm = self._mgr.operate_blockwise(

                right._mgr,

                array_op,

            )

            return self._constructor_from_mgr(bm, axes=bm.axes)



        elif isinstance(right, Series) and axis == 1:

                                                        

            assert right.index.equals(self.columns)



            right = right._values

                                                                         

            assert not isinstance(right, np.ndarray)



            arrays = [

                array_op(_left, _right)

                for _left, _right in zip(self._iter_column_arrays(), right)

            ]



        elif isinstance(right, Series):

            assert right.index.equals(self.index)

            right = right._values



            arrays = [array_op(left, right) for left in self._iter_column_arrays()]



        else:

            raise NotImplementedError(right)



        return type(self)._from_arrays(

            arrays, self.columns, self.index, verify_integrity=False

        )



    def _combine_frame(self, other: DataFrame, func, fill_value=None):

                                                           



        if fill_value is None:

                                                                          

                                                            

            _arith_op = func



        else:



            def _arith_op(left, right):

                                                                        

                                                         

                                                                 

                left, right = ops.fill_binop(left, right, fill_value)

                return func(left, right)



        new_data = self._dispatch_frame_op(other, _arith_op)

        return new_data



    def _arith_method_with_reindex(self, right: DataFrame, op) -> DataFrame:

        

        left = self



                                                  

        cols, lcol_indexer, rcol_indexer = left.columns.join(

            right.columns, how="inner", return_indexers=True

        )



        new_left = left if lcol_indexer is None else left.iloc[:, lcol_indexer]

        new_right = right if rcol_indexer is None else right.iloc[:, rcol_indexer]



                                                  

        if isinstance(cols, MultiIndex):

                                                                                    

                           

            new_left = new_left.copy(deep=False)

            new_right = new_right.copy(deep=False)

            new_left.columns = cols

            new_right.columns = cols



        result = op(new_left, new_right)



                                                                        

                                                                        

        join_columns = left.columns.join(right.columns, how="outer")



        if result.columns.has_duplicates:

                                                     

                                                               

            indexer, _ = result.columns.get_indexer_non_unique(join_columns)

            indexer = algorithms.unique1d(indexer)

            result = result._reindex_with_indexers(

                {1: [join_columns, indexer]}, allow_dups=True

            )

        else:

            result = result.reindex(join_columns, axis=1)



        return result



    def _should_reindex_frame_op(self, right, op, axis: int, fill_value, level) -> bool:

        

        if op is operator.pow or op is roperator.rpow:

                                                                               

            return False



        if not isinstance(right, DataFrame):

            return False



        if (

            (

                isinstance(self.columns, MultiIndex)

                or isinstance(right.columns, MultiIndex)

            )

            and not self.columns.equals(right.columns)

            and fill_value is None

        ):

                                                                      

                                                              

            return True



        if fill_value is None and level is None and axis == 1:

                                                          



                                                                                  

            left_uniques = self.columns.unique()

            right_uniques = right.columns.unique()

            cols = left_uniques.intersection(right_uniques)

            if len(cols) and not (

                len(cols) == len(left_uniques) and len(cols) == len(right_uniques)

            ):

                                                                          

                return True



        return False



    def _align_for_op(

        self,

        other,

        axis: AxisInt,

        flex: bool | None = False,

        level: Level | None = None,

    ):

        

        left, right = self, other



        def to_series(right):

            msg = (

                "Unable to coerce to Series, "

                "length must be {req_len}: given {given_len}"

            )



                                                                                

                                    

            dtype = None

            if getattr(right, "dtype", None) == object:

                                                                                    

                                        

                dtype = object



            if axis == 0:

                if len(left.index) != len(right):

                    raise ValueError(

                        msg.format(req_len=len(left.index), given_len=len(right))

                    )

                right = left._constructor_sliced(right, index=left.index, dtype=dtype)

            else:

                if len(left.columns) != len(right):

                    raise ValueError(

                        msg.format(req_len=len(left.columns), given_len=len(right))

                    )

                right = left._constructor_sliced(right, index=left.columns, dtype=dtype)

            return right



        if isinstance(right, np.ndarray):

            if right.ndim == 1:

                right = to_series(right)



            elif right.ndim == 2:

                                                                          

                                                                         

                dtype = None

                if right.dtype == object:

                                                                                        

                                            

                    dtype = object



                if right.shape == left.shape:

                    right = left._constructor(

                        right, index=left.index, columns=left.columns, dtype=dtype

                    )



                elif right.shape[0] == left.shape[0] and right.shape[1] == 1:

                                              

                    right = np.broadcast_to(right, left.shape)

                    right = left._constructor(

                        right, index=left.index, columns=left.columns, dtype=dtype

                    )



                elif right.shape[1] == left.shape[1] and right.shape[0] == 1:

                                          

                    right = to_series(right[0, :])



                else:

                    raise ValueError(

                        "Unable to coerce to DataFrame, shape "

                        f"must be {left.shape}: given {right.shape}"

                    )



            elif right.ndim > 2:

                raise ValueError(

                    "Unable to coerce to Series/DataFrame, "

                    f"dimension must be <= 2: {right.shape}"

                )



        elif is_list_like(right) and not isinstance(right, (Series, DataFrame)):

                                                                                 

            if any(is_array_like(el) for el in right):

                raise ValueError(

                    f"Unable to coerce list of {type(right[0])} to Series/DataFrame"

                )

                      

            right = to_series(right)



        if flex is not None and isinstance(right, DataFrame):

            if not left._indexed_same(right):

                if flex:

                    left, right = left.align(right, join="outer", level=level)

                else:

                    raise ValueError(

                        "Can only compare identically-labeled (both index and columns) "

                        "DataFrame objects"

                    )

        elif isinstance(right, Series):

                                                            

            axis = axis if axis is not None else 1

            if not flex:

                if not left.axes[axis].equals(right.index):

                    raise ValueError(

                        "Operands are not aligned. Do "

                        "`left, right = left.align(right, axis=1)` "

                        "before operating."

                    )



            left, right = left.align(

                right,

                join="outer",

                axis=axis,

                level=level,

            )

            right = left._maybe_align_series_as_frame(right, axis)

        return left, right



    def _maybe_align_series_as_frame(self, series: Series, axis: AxisInt):

        

        rvalues = series._values

        if not isinstance(rvalues, np.ndarray):

                                                             

            if rvalues.dtype in ("datetime64[ns]", "timedelta64[ns]"):

                                                           

                rvalues = np.asarray(rvalues)

            else:

                return series



        if axis == 0:

            rvalues = rvalues.reshape(-1, 1)

        else:

            rvalues = rvalues.reshape(1, -1)



        rvalues = np.broadcast_to(rvalues, self.shape)

                                             

        return self._constructor(

            rvalues,

            index=self.index,

            columns=self.columns,

            dtype=rvalues.dtype,

        ).__finalize__(series)



    def _flex_arith_method(

        self, other, op, *, axis: Axis = "columns", level=None, fill_value=None

    ):

        axis = self._get_axis_number(axis) if axis is not None else 1



        if self._should_reindex_frame_op(other, op, axis, fill_value, level):

            return self._arith_method_with_reindex(other, op)



        if isinstance(other, Series) and fill_value is not None:

                                                                      

                                         

            raise NotImplementedError(f"fill_value {fill_value} not supported.")



        other = ops.maybe_prepare_scalar_for_op(other, self.shape)

        self, other = self._align_for_op(other, axis, flex=True, level=level)



        with np.errstate(all="ignore"):

            if isinstance(other, DataFrame):

                                   

                new_data = self._combine_frame(other, op, fill_value)



            elif isinstance(other, Series):

                new_data = self._dispatch_frame_op(other, op, axis=axis)

            else:

                                                                   

                if fill_value is not None:

                    self = self.fillna(fill_value)



                new_data = self._dispatch_frame_op(other, op)



        return self._construct_result(new_data, other=other)



    def _construct_result(self, result, other) -> DataFrame:

        

        out = self._constructor(result, copy=False).__finalize__(self)

                                                                       

                                  

        out.columns = self.columns

        out.index = self.index

        out = out.__finalize__(other)

        return out



    def __divmod__(self, other) -> tuple[DataFrame, DataFrame]:

                                                     

        div = self // other

        mod = self - div * other

        return div, mod



    def __rdivmod__(self, other) -> tuple[DataFrame, DataFrame]:

                                                     

        div = other // self

        mod = other - div * self

        return div, mod



    def _flex_cmp_method(self, other, op, *, axis: Axis = "columns", level=None):

        axis = self._get_axis_number(axis) if axis is not None else 1



        self, other = self._align_for_op(other, axis, flex=True, level=level)



        new_data = self._dispatch_frame_op(other, op, axis=axis)

        return self._construct_result(new_data, other=other)



    @Appender(ops.make_flex_doc("eq", "dataframe"))

    def eq(self, other, axis: Axis = "columns", level=None) -> DataFrame:

        return self._flex_cmp_method(other, operator.eq, axis=axis, level=level)



    @Appender(ops.make_flex_doc("ne", "dataframe"))

    def ne(self, other, axis: Axis = "columns", level=None) -> DataFrame:

        return self._flex_cmp_method(other, operator.ne, axis=axis, level=level)



    @Appender(ops.make_flex_doc("le", "dataframe"))

    def le(self, other, axis: Axis = "columns", level=None) -> DataFrame:

        return self._flex_cmp_method(other, operator.le, axis=axis, level=level)



    @Appender(ops.make_flex_doc("lt", "dataframe"))

    def lt(self, other, axis: Axis = "columns", level=None) -> DataFrame:

        return self._flex_cmp_method(other, operator.lt, axis=axis, level=level)



    @Appender(ops.make_flex_doc("ge", "dataframe"))

    def ge(self, other, axis: Axis = "columns", level=None) -> DataFrame:

        return self._flex_cmp_method(other, operator.ge, axis=axis, level=level)



    @Appender(ops.make_flex_doc("gt", "dataframe"))

    def gt(self, other, axis: Axis = "columns", level=None) -> DataFrame:

        return self._flex_cmp_method(other, operator.gt, axis=axis, level=level)



    @Appender(ops.make_flex_doc("add", "dataframe"))

    def add(

        self, other, axis: Axis = "columns", level=None, fill_value=None

    ) -> DataFrame:

        return self._flex_arith_method(

            other, operator.add, level=level, fill_value=fill_value, axis=axis

        )



    @Appender(ops.make_flex_doc("radd", "dataframe"))

    def radd(

        self, other, axis: Axis = "columns", level=None, fill_value=None

    ) -> DataFrame:

        return self._flex_arith_method(

            other, roperator.radd, level=level, fill_value=fill_value, axis=axis

        )



    @Appender(ops.make_flex_doc("sub", "dataframe"))

    def sub(

        self, other, axis: Axis = "columns", level=None, fill_value=None

    ) -> DataFrame:

        return self._flex_arith_method(

            other, operator.sub, level=level, fill_value=fill_value, axis=axis

        )



    subtract = sub



    @Appender(ops.make_flex_doc("rsub", "dataframe"))

    def rsub(

        self, other, axis: Axis = "columns", level=None, fill_value=None

    ) -> DataFrame:

        return self._flex_arith_method(

            other, roperator.rsub, level=level, fill_value=fill_value, axis=axis

        )



    @Appender(ops.make_flex_doc("mul", "dataframe"))

    def mul(

        self, other, axis: Axis = "columns", level=None, fill_value=None

    ) -> DataFrame:

        return self._flex_arith_method(

            other, operator.mul, level=level, fill_value=fill_value, axis=axis

        )



    multiply = mul



    @Appender(ops.make_flex_doc("rmul", "dataframe"))

    def rmul(

        self, other, axis: Axis = "columns", level=None, fill_value=None

    ) -> DataFrame:

        return self._flex_arith_method(

            other, roperator.rmul, level=level, fill_value=fill_value, axis=axis

        )



    @Appender(ops.make_flex_doc("truediv", "dataframe"))

    def truediv(

        self, other, axis: Axis = "columns", level=None, fill_value=None

    ) -> DataFrame:

        return self._flex_arith_method(

            other, operator.truediv, level=level, fill_value=fill_value, axis=axis

        )



    div = truediv

    divide = truediv



    @Appender(ops.make_flex_doc("rtruediv", "dataframe"))

    def rtruediv(

        self, other, axis: Axis = "columns", level=None, fill_value=None

    ) -> DataFrame:

        return self._flex_arith_method(

            other, roperator.rtruediv, level=level, fill_value=fill_value, axis=axis

        )



    rdiv = rtruediv



    @Appender(ops.make_flex_doc("floordiv", "dataframe"))

    def floordiv(

        self, other, axis: Axis = "columns", level=None, fill_value=None

    ) -> DataFrame:

        return self._flex_arith_method(

            other, operator.floordiv, level=level, fill_value=fill_value, axis=axis

        )



    @Appender(ops.make_flex_doc("rfloordiv", "dataframe"))

    def rfloordiv(

        self, other, axis: Axis = "columns", level=None, fill_value=None

    ) -> DataFrame:

        return self._flex_arith_method(

            other, roperator.rfloordiv, level=level, fill_value=fill_value, axis=axis

        )



    @Appender(ops.make_flex_doc("mod", "dataframe"))

    def mod(

        self, other, axis: Axis = "columns", level=None, fill_value=None

    ) -> DataFrame:

        return self._flex_arith_method(

            other, operator.mod, level=level, fill_value=fill_value, axis=axis

        )



    @Appender(ops.make_flex_doc("rmod", "dataframe"))

    def rmod(

        self, other, axis: Axis = "columns", level=None, fill_value=None

    ) -> DataFrame:

        return self._flex_arith_method(

            other, roperator.rmod, level=level, fill_value=fill_value, axis=axis

        )



    @Appender(ops.make_flex_doc("pow", "dataframe"))

    def pow(

        self, other, axis: Axis = "columns", level=None, fill_value=None

    ) -> DataFrame:

        return self._flex_arith_method(

            other, operator.pow, level=level, fill_value=fill_value, axis=axis

        )



    @Appender(ops.make_flex_doc("rpow", "dataframe"))

    def rpow(

        self, other, axis: Axis = "columns", level=None, fill_value=None

    ) -> DataFrame:

        return self._flex_arith_method(

            other, roperator.rpow, level=level, fill_value=fill_value, axis=axis

        )



                                                                            

                         



    @doc(

        _shared_docs["compare"],

        dedent(

            """
        Returns
        -------
        DataFrame
            DataFrame that shows the differences stacked side by side.

            The resulting index will be a MultiIndex with 'self' and 'other'
            stacked alternately at the inner level.

        Raises
        ------
        ValueError
            When the two DataFrames don't have identical labels or shape.

        See Also
        --------
        Series.compare : Compare with another Series and show differences.
        DataFrame.equals : Test whether two objects contain the same elements.

        Notes
        -----
        Matching NaNs will not appear as a difference.

        Can only compare identically-labeled
        (i.e. same shape, identical row and column labels) DataFrames

        Examples
        --------
        >>> df = pd.DataFrame(
        ...     {{
        ...         "col1": ["a", "a", "b", "b", "a"],
        ...         "col2": [1.0, 2.0, 3.0, np.nan, 5.0],
        ...         "col3": [1.0, 2.0, 3.0, 4.0, 5.0]
        ...     }},
        ...     columns=["col1", "col2", "col3"],
        ... )
        >>> df
          col1  col2  col3
        0    a   1.0   1.0
        1    a   2.0   2.0
        2    b   3.0   3.0
        3    b   NaN   4.0
        4    a   5.0   5.0

        >>> df2 = df.copy()
        >>> df2.loc[0, 'col1'] = 'c'
        >>> df2.loc[2, 'col3'] = 4.0
        >>> df2
          col1  col2  col3
        0    c   1.0   1.0
        1    a   2.0   2.0
        2    b   3.0   4.0
        3    b   NaN   4.0
        4    a   5.0   5.0

        Align the differences on columns

        >>> df.compare(df2)
          col1       col3
          self other self other
        0    a     c  NaN   NaN
        2  NaN   NaN  3.0   4.0

        Assign result_names

        >>> df.compare(df2, result_names=("left", "right"))
          col1       col3
          left right left right
        0    a     c  NaN   NaN
        2  NaN   NaN  3.0   4.0

        Stack the differences on rows

        >>> df.compare(df2, align_axis=0)
                col1  col3
        0 self     a   NaN
          other    c   NaN
        2 self   NaN   3.0
          other  NaN   4.0

        Keep the equal values

        >>> df.compare(df2, keep_equal=True)
          col1       col3
          self other self other
        0    a     c  1.0   1.0
        2    b     b  3.0   4.0

        Keep all original rows and columns

        >>> df.compare(df2, keep_shape=True)
          col1       col2       col3
          self other self other self other
        0    a     c  NaN   NaN  NaN   NaN
        1  NaN   NaN  NaN   NaN  NaN   NaN
        2  NaN   NaN  NaN   NaN  3.0   4.0
        3  NaN   NaN  NaN   NaN  NaN   NaN
        4  NaN   NaN  NaN   NaN  NaN   NaN

        Keep all original rows and columns and also all original values

        >>> df.compare(df2, keep_shape=True, keep_equal=True)
          col1       col2       col3
          self other self other self other
        0    a     c  1.0   1.0  1.0   1.0
        1    a     a  2.0   2.0  2.0   2.0
        2    b     b  3.0   3.0  3.0   4.0
        3    b     b  NaN   NaN  4.0   4.0
        4    a     a  5.0   5.0  5.0   5.0
        """

        ),

        klass=_shared_doc_kwargs["klass"],

    )

    def compare(

        self,

        other: DataFrame,

        align_axis: Axis = 1,

        keep_shape: bool = False,

        keep_equal: bool = False,

        result_names: Suffixes = ("self", "other"),

    ) -> DataFrame:

        return super().compare(

            other=other,

            align_axis=align_axis,

            keep_shape=keep_shape,

            keep_equal=keep_equal,

            result_names=result_names,

        )



    def combine(

        self,

        other: DataFrame,

        func: Callable[[Series, Series], Series | Hashable],

        fill_value=None,

        overwrite: bool = True,

    ) -> DataFrame:

        

        other_idxlen = len(other.index)                    

        other_columns = other.columns



        this, other = self.align(other)

        new_index = this.index



        if other.empty and len(new_index) == len(self.index):

            return self.copy()



        if self.empty and len(other) == other_idxlen:

            return other.copy()



                               

        new_columns = self.columns.union(other_columns, sort=False)

        do_fill = fill_value is not None

        result = {}

        for col in new_columns:

            series = this[col]

            other_series = other[col]



            this_dtype = series.dtype

            other_dtype = other_series.dtype



            this_mask = isna(series)

            other_mask = isna(other_series)



                                                   

                                                                    

            if not overwrite and other_mask.all():

                result[col] = this[col].copy()

                continue



            if do_fill:

                series = series.copy()

                other_series = other_series.copy()

                series[this_mask] = fill_value

                other_series[other_mask] = fill_value



            if col not in self.columns:

                                                                         

                                                                          

                new_dtype = other_dtype

                try:

                    series = series.astype(new_dtype)

                except ValueError:

                                                     

                    pass

            else:

                                                               

                new_dtype = find_common_type([this_dtype, other_dtype])

                series = series.astype(new_dtype)

                other_series = other_series.astype(new_dtype)



            arr = func(series, other_series)

            if isinstance(new_dtype, np.dtype):

                                                                                

                                                                  

                                                                                 

                                                                        

                arr = maybe_downcast_to_dtype(                               

                    arr, new_dtype

                )



            result[col] = arr



                                      

        frame_result = self._constructor(result, index=new_index, columns=new_columns)

        return frame_result.__finalize__(self, method="combine")



    def combine_first(self, other: DataFrame) -> DataFrame:

        

        from pandas.core.computation import expressions



        def combiner(x: Series, y: Series):

            mask = x.isna()._values



            x_values = x._values

            y_values = y._values



                                                                           

                                   

            if y.name not in self.columns:

                return y_values



            return expressions.where(mask, y_values, x_values)



        if len(other) == 0:

            combined = self.reindex(

                self.columns.append(other.columns.difference(self.columns)), axis=1

            )

            combined = combined.astype(other.dtypes)

        else:

            combined = self.combine(other, combiner, overwrite=False)



        dtypes = {

            col: find_common_type([self.dtypes[col], other.dtypes[col]])

            for col in self.columns.intersection(other.columns)

            if combined.dtypes[col] != self.dtypes[col]

        }



        if dtypes:

            combined = combined.astype(dtypes)



        return combined.__finalize__(self, method="combine_first")



    def update(

        self,

        other,

        join: UpdateJoin = "left",

        overwrite: bool = True,

        filter_func=None,

        errors: IgnoreRaise = "ignore",

    ) -> None:

        

        if not PYPY:

            if sys.getrefcount(self) <= REF_COUNT:

                warnings.warn(

                    _chained_assignment_method_msg,

                    ChainedAssignmentError,

                    stacklevel=2,

                )



                                   

        if join != "left":                    

            raise NotImplementedError("Only left join is supported")

        if errors not in ["ignore", "raise"]:

            raise ValueError("The parameter errors must be either 'ignore' or 'raise'")



        if not isinstance(other, DataFrame):

            other = DataFrame(other)



        if other.index.has_duplicates:

            raise ValueError("Update not allowed with duplicate indexes on other.")



        index_intersection = other.index.intersection(self.index)

        if index_intersection.empty:

            raise ValueError(

                "Update not allowed when the index on `other` has no intersection "

                "with this dataframe."

            )



        other = other.reindex(index_intersection)

        this_data = self.loc[index_intersection]



        for col in self.columns.intersection(other.columns):

            this = this_data[col]

            that = other[col]



            if filter_func is not None:

                mask = ~filter_func(this) | isna(that)

            else:

                if errors == "raise":

                    mask_this = notna(that)

                    mask_that = notna(this)

                    if any(mask_this & mask_that):

                        raise ValueError("Data overlaps.")



                if overwrite:

                    mask = isna(that)

                else:

                    mask = notna(this)



                                                   

            if mask.all():

                continue



            self.loc[index_intersection, col] = this.where(mask, that)



                                                                            

                    

    @Appender(

        dedent(

            """
        Examples
        --------
        >>> df = pd.DataFrame({'Animal': ['Falcon', 'Falcon',
        ...                               'Parrot', 'Parrot'],
        ...                    'Max Speed': [380., 370., 24., 26.]})
        >>> df
           Animal  Max Speed
        0  Falcon      380.0
        1  Falcon      370.0
        2  Parrot       24.0
        3  Parrot       26.0
        >>> df.groupby(['Animal']).mean()
                Max Speed
        Animal
        Falcon      375.0
        Parrot       25.0

        **Hierarchical Indexes**

        We can groupby different levels of a hierarchical index
        using the `level` parameter:

        >>> arrays = [['Falcon', 'Falcon', 'Parrot', 'Parrot'],
        ...           ['Captive', 'Wild', 'Captive', 'Wild']]
        >>> index = pd.MultiIndex.from_arrays(arrays, names=('Animal', 'Type'))
        >>> df = pd.DataFrame({'Max Speed': [390., 350., 30., 20.]},
        ...                   index=index)
        >>> df
                        Max Speed
        Animal Type
        Falcon Captive      390.0
               Wild         350.0
        Parrot Captive       30.0
               Wild          20.0
        >>> df.groupby(level=0).mean()
                Max Speed
        Animal
        Falcon      370.0
        Parrot       25.0
        >>> df.groupby(level="Type").mean()
                 Max Speed
        Type
        Captive      210.0
        Wild         185.0

        We can also choose to include NA in group keys or not by setting
        `dropna` parameter, the default setting is `True`.

        >>> arr = [[1, 2, 3], [1, None, 4], [2, 1, 3], [1, 2, 2]]
        >>> df = pd.DataFrame(arr, columns=["a", "b", "c"])

        >>> df.groupby(by=["b"]).sum()
            a   c
        b
        1.0 2   3
        2.0 2   5

        >>> df.groupby(by=["b"], dropna=False).sum()
            a   c
        b
        1.0 2   3
        2.0 2   5
        NaN 1   4

        >>> arr = [["a", 12, 12], [None, 12.3, 33.], ["b", 12.3, 123], ["a", 1, 1]]
        >>> df = pd.DataFrame(arr, columns=["a", "b", "c"])

        >>> df.groupby(by="a").sum()
            b     c
        a
        a   13.0   13.0
        b   12.3  123.0

        >>> df.groupby(by="a", dropna=False).sum()
            b     c
        a
        a   13.0   13.0
        b   12.3  123.0
        NaN 12.3   33.0

        When using ``.apply()``, use ``group_keys`` to include or exclude the
        group keys. The ``group_keys`` argument defaults to ``True`` (include).

        >>> df = pd.DataFrame({'Animal': ['Falcon', 'Falcon',
        ...                               'Parrot', 'Parrot'],
        ...                    'Max Speed': [380., 370., 24., 26.]})
        >>> df.groupby("Animal", group_keys=True)[['Max Speed']].apply(lambda x: x)
                  Max Speed
        Animal
        Falcon 0      380.0
               1      370.0
        Parrot 2       24.0
               3       26.0

        >>> df.groupby("Animal", group_keys=False)[['Max Speed']].apply(lambda x: x)
           Max Speed
        0      380.0
        1      370.0
        2       24.0
        3       26.0
        """

        )

    )

    @Appender(_shared_docs["groupby"] % _shared_doc_kwargs)

    def groupby(

        self,

        by=None,

        level: IndexLabel | None = None,

        as_index: bool = True,

        sort: bool = True,

        group_keys: bool = True,

        observed: bool = True,

        dropna: bool = True,

    ) -> DataFrameGroupBy:

        from pandas.core.groupby.generic import DataFrameGroupBy



        if level is None and by is None:

            raise TypeError("You have to supply one of 'by' and 'level'")



        return DataFrameGroupBy(

            obj=self,

            keys=by,

            level=level,

            as_index=as_index,

            sort=sort,

            group_keys=group_keys,

            observed=observed,

            dropna=dropna,

        )



    _shared_docs["pivot"] = """
        Return reshaped DataFrame organized by given index / column values.

        Reshape data (produce a "pivot" table) based on column values. Uses
        unique values from specified `index` / `columns` to form axes of the
        resulting DataFrame. This function does not support data
        aggregation, multiple values will result in a MultiIndex in the
        columns. See the :ref:`User Guide <reshaping>` for more on reshaping.

        Parameters
        ----------%s
        columns : Hashable or a sequence of the previous
            Column to use to make new frame's columns.
        index : Hashable or a sequence of the previous, optional
            Column to use to make new frame's index. If not given, uses existing index.
        values : Hashable or a sequence of the previous, optional
            Column(s) to use for populating new frame's values. If not
            specified, all remaining columns will be used and the result will
            have hierarchically indexed columns.

        Returns
        -------
        DataFrame
            Returns reshaped DataFrame.

        Raises
        ------
        ValueError:
            When there are any `index`, `columns` combinations with multiple
            values. `DataFrame.pivot_table` when you need to aggregate.

        See Also
        --------
        DataFrame.pivot_table : Generalization of pivot that can handle
            duplicate values for one index/column pair.
        DataFrame.unstack : Pivot based on the index values instead of a
            column.
        wide_to_long : Wide panel to long format. Less flexible but more
            user-friendly than melt.

        Notes
        -----
        For finer-tuned control, see hierarchical indexing documentation along
        with the related stack/unstack methods.

        Reference :ref:`the user guide <reshaping.pivot>` for more examples.

        Examples
        --------
        >>> df = pd.DataFrame({'foo': ['one', 'one', 'one', 'two', 'two',
        ...                            'two'],
        ...                    'bar': ['A', 'B', 'C', 'A', 'B', 'C'],
        ...                    'baz': [1, 2, 3, 4, 5, 6],
        ...                    'zoo': ['x', 'y', 'z', 'q', 'w', 't']})
        >>> df
            foo   bar  baz  zoo
        0   one   A    1    x
        1   one   B    2    y
        2   one   C    3    z
        3   two   A    4    q
        4   two   B    5    w
        5   two   C    6    t

        >>> df.pivot(index='foo', columns='bar', values='baz')
        bar  A   B   C
        foo
        one  1   2   3
        two  4   5   6

        >>> df.pivot(index='foo', columns='bar')['baz']
        bar  A   B   C
        foo
        one  1   2   3
        two  4   5   6

        >>> df.pivot(index='foo', columns='bar', values=['baz', 'zoo'])
              baz       zoo
        bar   A  B  C   A  B  C
        foo
        one   1  2  3   x  y  z
        two   4  5  6   q  w  t

        You could also assign a list of column names or a list of index names.

        >>> df = pd.DataFrame({
        ...                   "lev1": [1, 1, 1, 2, 2, 2],
        ...                   "lev2": [1, 1, 2, 1, 1, 2],
        ...                   "lev3": [1, 2, 1, 2, 1, 2],
        ...                   "lev4": [1, 2, 3, 4, 5, 6],
        ...                   "values": [0, 1, 2, 3, 4, 5]})
        >>> df
            lev1 lev2 lev3 lev4 values
        0   1    1    1    1    0
        1   1    1    2    2    1
        2   1    2    1    3    2
        3   2    1    2    4    3
        4   2    1    1    5    4
        5   2    2    2    6    5

        >>> df.pivot(index="lev1", columns=["lev2", "lev3"], values="values")
        lev2    1         2
        lev3    1    2    1    2
        lev1
        1     0.0  1.0  2.0  NaN
        2     4.0  3.0  NaN  5.0

        >>> df.pivot(index=["lev1", "lev2"], columns=["lev3"], values="values")
              lev3    1    2
        lev1  lev2
           1     1  0.0  1.0
                 2  2.0  NaN
           2     1  4.0  3.0
                 2  NaN  5.0

        A ValueError is raised if there are any duplicates.

        >>> df = pd.DataFrame({"foo": ['one', 'one', 'two', 'two'],
        ...                    "bar": ['A', 'A', 'B', 'C'],
        ...                    "baz": [1, 2, 3, 4]})
        >>> df
           foo bar  baz
        0  one   A    1
        1  one   A    2
        2  two   B    3
        3  two   C    4

        Notice that the first two rows are the same for our `index`
        and `columns` arguments.

        >>> df.pivot(index='foo', columns='bar', values='baz')
        Traceback (most recent call last):
           ...
        ValueError: Index contains duplicate entries, cannot reshape
        """



    @Substitution("")

    @Appender(_shared_docs["pivot"])

    def pivot(

        self, *, columns, index=lib.no_default, values=lib.no_default

    ) -> DataFrame:

        from pandas.core.reshape.pivot import pivot



        return pivot(self, index=index, columns=columns, values=values)



    _shared_docs["pivot_table"] = """
        Create a spreadsheet-style pivot table as a DataFrame.

        The levels in the pivot table will be stored in MultiIndex objects
        (hierarchical indexes) on the index and columns of the result DataFrame.

        Parameters
        ----------%s
        values : list-like or scalar, optional
            Column or columns to aggregate.
        index : column, Grouper, array, or sequence of the previous
            Keys to group by on the pivot table index. If a list is passed,
            it can contain any of the other types (except list). If an array is
            passed, it must be the same length as the data and will be used in
            the same manner as column values.
        columns : column, Grouper, array, or sequence of the previous
            Keys to group by on the pivot table column. If a list is passed,
            it can contain any of the other types (except list). If an array is
            passed, it must be the same length as the data and will be used in
            the same manner as column values.
        aggfunc : function, list of functions, dict, default "mean"
            If a list of functions is passed, the resulting pivot table will have
            hierarchical columns whose top level are the function names
            (inferred from the function objects themselves).
            If a dict is passed, the key is column to aggregate and the value is
            function or list of functions. If ``margin=True``, aggfunc will be
            used to calculate the partial aggregates.
        fill_value : scalar, default None
            Value to replace missing values with (in the resulting pivot table,
            after aggregation).
        margins : bool, default False
            If ``margins=True``, special ``All`` columns and rows
            will be added with partial group aggregates across the categories
            on the rows and columns.
        dropna : bool, default True
            Do not include columns whose entries are all NaN. If True,

            * rows with an NA value in any column will be omitted before computing
              margins,
            * index/column keys containing NA values will be dropped (see ``dropna``
              parameter in :meth:`DataFrame.groupby`).

        margins_name : str, default 'All'
            Name of the row / column that will contain the totals
            when margins is True.
        observed : bool, default False
            This only applies if any of the groupers are Categoricals.
            If True: only show observed values for categorical groupers.
            If False: show all values for categorical groupers.

            .. versionchanged:: 3.0.0

                The default value is now ``True``.

        sort : bool, default True
            Specifies if the result should be sorted.

            .. versionadded:: 1.3.0

        **kwargs : dict
            Optional keyword arguments to pass to ``aggfunc``.

            .. versionadded:: 3.0.0

        Returns
        -------
        DataFrame
            An Excel style pivot table.

        See Also
        --------
        DataFrame.pivot : Pivot without aggregation that can handle
            non-numeric data.
        DataFrame.melt: Unpivot a DataFrame from wide to long format,
            optionally leaving identifiers set.
        wide_to_long : Wide panel to long format. Less flexible but more
            user-friendly than melt.

        Notes
        -----
        Reference :ref:`the user guide <reshaping.pivot>` for more examples.

        Examples
        --------
        >>> df = pd.DataFrame({"A": ["foo", "foo", "foo", "foo", "foo",
        ...                          "bar", "bar", "bar", "bar"],
        ...                    "B": ["one", "one", "one", "two", "two",
        ...                          "one", "one", "two", "two"],
        ...                    "C": ["small", "large", "large", "small",
        ...                          "small", "large", "small", "small",
        ...                          "large"],
        ...                    "D": [1, 2, 2, 3, 3, 4, 5, 6, 7],
        ...                    "E": [2, 4, 5, 5, 6, 6, 8, 9, 9]})
        >>> df
             A    B      C  D  E
        0  foo  one  small  1  2
        1  foo  one  large  2  4
        2  foo  one  large  2  5
        3  foo  two  small  3  5
        4  foo  two  small  3  6
        5  bar  one  large  4  6
        6  bar  one  small  5  8
        7  bar  two  small  6  9
        8  bar  two  large  7  9

        This first example aggregates values by taking the sum.

        >>> table = pd.pivot_table(df, values='D', index=['A', 'B'],
        ...                        columns=['C'], aggfunc="sum")
        >>> table
        C        large  small
        A   B
        bar one    4.0    5.0
            two    7.0    6.0
        foo one    4.0    1.0
            two    NaN    6.0

        We can also fill missing values using the `fill_value` parameter.

        >>> table = pd.pivot_table(df, values='D', index=['A', 'B'],
        ...                        columns=['C'], aggfunc="sum", fill_value=0)
        >>> table
        C        large  small
        A   B
        bar one      4      5
            two      7      6
        foo one      4      1
            two      0      6

        The next example aggregates by taking the mean across multiple columns.

        >>> table = pd.pivot_table(df, values=['D', 'E'], index=['A', 'C'],
        ...                        aggfunc={'D': "mean", 'E': "mean"})
        >>> table
                        D         E
        A   C
        bar large  5.500000  7.500000
            small  5.500000  8.500000
        foo large  2.000000  4.500000
            small  2.333333  4.333333

        We can also calculate multiple types of aggregations for any given
        value column.

        >>> table = pd.pivot_table(df, values=['D', 'E'], index=['A', 'C'],
        ...                        aggfunc={'D': "mean",
        ...                                 'E': ["min", "max", "mean"]})
        >>> table
                          D   E
                       mean max      mean  min
        A   C
        bar large  5.500000   9  7.500000    6
            small  5.500000   9  8.500000    8
        foo large  2.000000   5  4.500000    4
            small  2.333333   6  4.333333    2
        """



    @Substitution("")

    @Appender(_shared_docs["pivot_table"])

    def pivot_table(

        self,

        values=None,

        index=None,

        columns=None,

        aggfunc: AggFuncType = "mean",

        fill_value=None,

        margins: bool = False,

        dropna: bool = True,

        margins_name: Level = "All",

        observed: bool = True,

        sort: bool = True,

        **kwargs,

    ) -> DataFrame:

        from pandas.core.reshape.pivot import pivot_table



        return pivot_table(

            self,

            values=values,

            index=index,

            columns=columns,

            aggfunc=aggfunc,

            fill_value=fill_value,

            margins=margins,

            dropna=dropna,

            margins_name=margins_name,

            observed=observed,

            sort=sort,

            **kwargs,

        )



    def stack(

        self,

        level: IndexLabel = -1,

        dropna: bool | lib.NoDefault = lib.no_default,

        sort: bool | lib.NoDefault = lib.no_default,

        future_stack: bool = True,

    ):

        

        if not future_stack:

            from pandas.core.reshape.reshape import (

                stack,

                stack_multiple,

            )



            warnings.warn(

                "The previous implementation of stack is deprecated and will be "

                "removed in a future version of pandas. See the What's New notes "

                "for pandas 2.1.0 for details. Do not specify the future_stack "

                "argument to adopt the new implementation and silence this warning.",

                Pandas4Warning,

                stacklevel=find_stack_level(),

            )



            if dropna is lib.no_default:

                dropna = True

            if sort is lib.no_default:

                sort = True



            if isinstance(level, (tuple, list)):

                result = stack_multiple(self, level, dropna=dropna, sort=sort)

            else:

                result = stack(self, level, dropna=dropna, sort=sort)

        else:

            from pandas.core.reshape.reshape import stack_v3



            if dropna is not lib.no_default:

                raise ValueError(

                    "dropna must be unspecified as the new "

                    "implementation does not introduce rows of NA values. This "

                    "argument will be removed in a future version of pandas."

                )



            if sort is not lib.no_default:

                raise ValueError(

                    "Cannot specify sort, this argument will be "

                    "removed in a future version of pandas. Sort the result using "

                    ".sort_index instead."

                )



            if (

                isinstance(level, (tuple, list))

                and not all(lev in self.columns.names for lev in level)

                and not all(isinstance(lev, int) for lev in level)

            ):

                raise ValueError(

                    "level should contain all level names or all level "

                    "numbers, not a mixture of the two."

                )



            if not isinstance(level, (tuple, list)):

                level = [level]

            level = [self.columns._get_level_number(lev) for lev in level]

            result = stack_v3(self, level)



        return result.__finalize__(self, method="stack")



    def explode(

        self,

        column: IndexLabel,

        ignore_index: bool = False,

    ) -> DataFrame:

        

        if not self.columns.is_unique:

            duplicate_cols = self.columns[self.columns.duplicated()].tolist()

            raise ValueError(

                f"DataFrame columns must be unique. Duplicate columns: {duplicate_cols}"

            )



        columns: list[Hashable]

        if is_scalar(column) or isinstance(column, tuple):

            columns = [column]

        elif isinstance(column, list) and all(

            is_scalar(c) or isinstance(c, tuple) for c in column

        ):

            if not column:

                raise ValueError("column must be nonempty")

            if len(column) > len(set(column)):

                raise ValueError("column must be unique")

            columns = column

        else:

            raise ValueError("column must be a scalar, tuple, or list thereof")



        df = self.reset_index(drop=True)

        if len(columns) == 1:

            result = df[columns[0]].explode()

        else:

            mylen = lambda x: len(x) if (is_list_like(x) and len(x) > 0) else 1

            counts0 = self[columns[0]].apply(mylen)

            for c in columns[1:]:

                if not all(counts0 == self[c].apply(mylen)):

                    raise ValueError("columns must have matching element counts")

            result = DataFrame({c: df[c].explode() for c in columns})

        result = df.drop(columns, axis=1).join(result)

        if ignore_index:

            result.index = default_index(len(result))

        else:

            result.index = self.index.take(result.index)

        result = result.reindex(columns=self.columns)



        return result.__finalize__(self, method="explode")



    def unstack(

        self, level: IndexLabel = -1, fill_value=None, sort: bool = True

    ) -> DataFrame | Series:

        

        from pandas.core.reshape.reshape import unstack



        result = unstack(self, level, fill_value, sort)



        return result.__finalize__(self, method="unstack")



    def melt(

        self,

        id_vars=None,

        value_vars=None,

        var_name=None,

        value_name: Hashable = "value",

        col_level: Level | None = None,

        ignore_index: bool = True,

    ) -> DataFrame:

        

        return melt(

            self,

            id_vars=id_vars,

            value_vars=value_vars,

            var_name=var_name,

            value_name=value_name,

            col_level=col_level,

            ignore_index=ignore_index,

        ).__finalize__(self, method="melt")



                                                                            

                         



    @doc(

        Series.diff,

        klass="DataFrame",

        extra_params="axis : {0 or 'index', 1 or 'columns'}, default 0\n    "

        "Take difference over rows (0) or columns (1).\n",

        other_klass="Series",

        examples=dedent(

            """
        Difference with previous row

        >>> df = pd.DataFrame({'a': [1, 2, 3, 4, 5, 6],
        ...                    'b': [1, 1, 2, 3, 5, 8],
        ...                    'c': [1, 4, 9, 16, 25, 36]})
        >>> df
           a  b   c
        0  1  1   1
        1  2  1   4
        2  3  2   9
        3  4  3  16
        4  5  5  25
        5  6  8  36

        >>> df.diff()
             a    b     c
        0  NaN  NaN   NaN
        1  1.0  0.0   3.0
        2  1.0  1.0   5.0
        3  1.0  1.0   7.0
        4  1.0  2.0   9.0
        5  1.0  3.0  11.0

        Difference with previous column

        >>> df.diff(axis=1)
            a  b   c
        0 NaN  0   0
        1 NaN -1   3
        2 NaN -1   7
        3 NaN -1  13
        4 NaN  0  20
        5 NaN  2  28

        Difference with 3rd previous row

        >>> df.diff(periods=3)
             a    b     c
        0  NaN  NaN   NaN
        1  NaN  NaN   NaN
        2  NaN  NaN   NaN
        3  3.0  2.0  15.0
        4  3.0  4.0  21.0
        5  3.0  6.0  27.0

        Difference with following row

        >>> df.diff(periods=-1)
             a    b     c
        0 -1.0  0.0  -3.0
        1 -1.0 -1.0  -5.0
        2 -1.0 -1.0  -7.0
        3 -1.0 -2.0  -9.0
        4 -1.0 -3.0 -11.0
        5  NaN  NaN   NaN

        Overflow in input dtype

        >>> df = pd.DataFrame({'a': [1, 0]}, dtype=np.uint8)
        >>> df.diff()
               a
        0    NaN
        1  255.0"""

        ),

    )

    def diff(self, periods: int = 1, axis: Axis = 0) -> DataFrame:

        if not lib.is_integer(periods):

            if not (is_float(periods) and periods.is_integer()):

                raise ValueError("periods must be an integer")

            periods = int(periods)



        axis = self._get_axis_number(axis)

        if axis == 1:

            if periods != 0:

                                                                                

                                                                            

                                                           

                return self - self.shift(periods, axis=axis)

                                                                     

            axis = 0



        new_data = self._mgr.diff(n=periods)

        res_df = self._constructor_from_mgr(new_data, axes=new_data.axes)

        return res_df.__finalize__(self, "diff")



                                                                            

                          



    def _gotitem(

        self,

        key: IndexLabel,

        ndim: int,

        subset: DataFrame | Series | None = None,

    ) -> DataFrame | Series:

        

        if subset is None:

            subset = self

        elif subset.ndim == 1:             

            return subset



                                      

        return subset[key]



    _agg_see_also_doc = dedent(

        """
    See Also
    --------
    DataFrame.apply : Perform any type of operations.
    DataFrame.transform : Perform transformation type operations.
    DataFrame.groupby : Perform operations over groups.
    DataFrame.resample : Perform operations over resampled bins.
    DataFrame.rolling : Perform operations over rolling window.
    DataFrame.expanding : Perform operations over expanding window.
    core.window.ewm.ExponentialMovingWindow : Perform operation over exponential
        weighted window.
    """

    )



    _agg_examples_doc = dedent(

        """
    Examples
    --------
    >>> df = pd.DataFrame([[1, 2, 3],
    ...                    [4, 5, 6],
    ...                    [7, 8, 9],
    ...                    [np.nan, np.nan, np.nan]],
    ...                   columns=['A', 'B', 'C'])

    Aggregate these functions over the rows.

    >>> df.agg(['sum', 'min'])
            A     B     C
    sum  12.0  15.0  18.0
    min   1.0   2.0   3.0

    Different aggregations per column.

    >>> df.agg({'A' : ['sum', 'min'], 'B' : ['min', 'max']})
            A    B
    sum  12.0  NaN
    min   1.0  2.0
    max   NaN  8.0

    Aggregate different functions over the columns and rename the index of the resulting
    DataFrame.

    >>> df.agg(x=('A', 'max'), y=('B', 'min'), z=('C', 'mean'))
         A    B    C
    x  7.0  NaN  NaN
    y  NaN  2.0  NaN
    z  NaN  NaN  6.0

    Aggregate over the columns.

    >>> df.agg("mean", axis="columns")
    0    2.0
    1    5.0
    2    8.0
    3    NaN
    dtype: float64
    """

    )



    @doc(

        _shared_docs["aggregate"],

        klass=_shared_doc_kwargs["klass"],

        axis=_shared_doc_kwargs["axis"],

        see_also=_agg_see_also_doc,

        examples=_agg_examples_doc,

    )

    def aggregate(self, func=None, axis: Axis = 0, *args, **kwargs):

        from pandas.core.apply import frame_apply



        axis = self._get_axis_number(axis)



        op = frame_apply(self, func=func, axis=axis, args=args, kwargs=kwargs)

        result = op.agg()

        result = reconstruct_and_relabel_result(result, func, **kwargs)

        return result



    agg = aggregate



    @doc(

        _shared_docs["transform"],

        klass=_shared_doc_kwargs["klass"],

        axis=_shared_doc_kwargs["axis"],

    )

    def transform(

        self, func: AggFuncType, axis: Axis = 0, *args, **kwargs

    ) -> DataFrame:

        from pandas.core.apply import frame_apply



        op = frame_apply(self, func=func, axis=axis, args=args, kwargs=kwargs)

        result = op.transform()

        assert isinstance(result, DataFrame)

        return result



    def apply(

        self,

        func: AggFuncType,

        axis: Axis = 0,

        raw: bool = False,

        result_type: Literal["expand", "reduce", "broadcast"] | None = None,

        args=(),

        by_row: Literal[False, "compat"] = "compat",

        engine: Callable | None | Literal["python", "numba"] = None,

        engine_kwargs: dict[str, bool] | None = None,

        **kwargs,

    ):

        

        if engine is None or isinstance(engine, str):

            from pandas.core.apply import frame_apply



            if engine is None:

                engine = "python"



            if engine not in ["python", "numba"]:

                raise ValueError(f"Unknown engine '{engine}'")



            op = frame_apply(

                self,

                func=func,

                axis=axis,

                raw=raw,

                result_type=result_type,

                by_row=by_row,

                engine=engine,

                engine_kwargs=engine_kwargs,

                args=args,

                kwargs=kwargs,

            )

            return op.apply().__finalize__(self, method="apply")

        elif hasattr(engine, "__pandas_udf__"):

            if result_type is not None:

                raise NotImplementedError(

                    f"{result_type=} only implemented for the default engine"

                )



            agg_axis = self._get_agg_axis(self._get_axis_number(axis))



                               

            if not all(self.shape):

                func = cast(Callable, func)

                try:

                    if axis == 0:

                        r = func(Series([], dtype=np.float64), *args, **kwargs)

                    else:

                        r = func(

                            Series(index=self.columns, dtype=np.float64),

                            *args,

                            **kwargs,

                        )

                except Exception:

                    pass

                else:

                    if not isinstance(r, Series):

                        if len(agg_axis):

                            r = func(Series([], dtype=np.float64), *args, **kwargs)

                        else:

                            r = np.nan



                        return self._constructor_sliced(r, index=agg_axis)

                return self.copy()



            data: DataFrame | np.ndarray = self

            if raw:

                                                                        

                                                          

                                                                         

                                     

                data = self.values

            result = engine.__pandas_udf__.apply(

                data=data,

                func=func,

                args=args,

                kwargs=kwargs,

                decorator=engine,

                axis=axis,

            )

            if raw:

                if result.ndim == 2:

                    return self._constructor(

                        result, index=self.index, columns=self.columns

                    )

                else:

                    return self._constructor_sliced(result, index=agg_axis)

            return result

        else:

            raise ValueError(f"Unknown engine {engine}")



    def map(

        self, func: PythonFuncType, na_action: Literal["ignore"] | None = None, **kwargs

    ) -> DataFrame:

        

        if na_action not in {"ignore", None}:

            raise ValueError(f"na_action must be 'ignore' or None. Got {na_action!r}")



        if self.empty:

            return self.copy()



        func = functools.partial(func, **kwargs)



        def infer(x):

            return x._map_values(func, na_action=na_action)



        return self.apply(infer).__finalize__(self, "map")



                                                                            

                               



    def _append_internal(

        self,

        other,

        ignore_index: bool = False,

        verify_integrity: bool = False,

        sort: bool = False,

    ) -> DataFrame:

        if isinstance(other, (Series, dict)):

            if isinstance(other, dict):

                if not ignore_index:

                    raise TypeError("Can only append a dict if ignore_index=True")

                other = Series(other)

            if other.name is None and not ignore_index:

                raise TypeError(

                    "Can only append a Series if ignore_index=True "

                    "or if the Series has a name"

                )



            index = Index(

                [other.name],

                name=(

                    self.index.names

                    if isinstance(self.index, MultiIndex)

                    else self.index.name

                ),

            )

            row_df = other.to_frame().T

                                         

                                                                 

            other = row_df.infer_objects().rename_axis(index.names)

        elif isinstance(other, list):

            if not other:

                pass

            elif not isinstance(other[0], DataFrame):

                other = DataFrame(other)

                if self.index.name is not None and not ignore_index:

                    other.index.name = self.index.name



        from pandas.core.reshape.concat import concat



        if isinstance(other, (list, tuple)):

            to_concat = [self, *other]

        else:

            to_concat = [self, other]



        result = concat(

            to_concat,

            ignore_index=ignore_index,

            verify_integrity=verify_integrity,

            sort=sort,

        )

        return result.__finalize__(self, method="append")



    def join(

        self,

        other: DataFrame | Series | Iterable[DataFrame | Series],

        on: IndexLabel | None = None,

        how: MergeHow = "left",

        lsuffix: str = "",

        rsuffix: str = "",

        sort: bool = False,

        validate: JoinValidate | None = None,

    ) -> DataFrame:

        

        from pandas.core.reshape.concat import concat

        from pandas.core.reshape.merge import merge



        if isinstance(other, Series):

            if other.name is None:

                raise ValueError("Other Series must have a name")

            other = DataFrame({other.name: other})



        if isinstance(other, DataFrame):

            if how == "cross":

                return merge(

                    self,

                    other,

                    how=how,

                    on=on,

                    suffixes=(lsuffix, rsuffix),

                    sort=sort,

                    validate=validate,

                )

            return merge(

                self,

                other,

                left_on=on,

                how=how,

                left_index=on is None,

                right_index=True,

                suffixes=(lsuffix, rsuffix),

                sort=sort,

                validate=validate,

            )

        else:

            if on is not None:

                raise ValueError(

                    "Joining multiple DataFrames only supported for joining on index"

                )



            if rsuffix or lsuffix:

                raise ValueError(

                    "Suffixes not supported when joining multiple DataFrames"

                )



                                      

                                                                                    

                                                                                

                                                                           

            frames = [cast("DataFrame | Series", self)] + list(other)



            can_concat = all(df.index.is_unique for df in frames)



                                            

            if can_concat:

                if how == "left":

                    res = concat(

                        frames, axis=1, join="outer", verify_integrity=True, sort=sort

                    )

                    return res.reindex(self.index)

                else:

                    return concat(

                        frames, axis=1, join=how, verify_integrity=True, sort=sort

                    )



            joined = frames[0]



            for frame in frames[1:]:

                joined = merge(

                    joined,

                    frame,

                    how=how,

                    left_index=True,

                    right_index=True,

                    validate=validate,

                )



            return joined



    @Substitution("")

    @Appender(_merge_doc, indents=2)

    def merge(

        self,

        right: DataFrame | Series,

        how: MergeHow = "inner",

        on: IndexLabel | AnyArrayLike | None = None,

        left_on: IndexLabel | AnyArrayLike | None = None,

        right_on: IndexLabel | AnyArrayLike | None = None,

        left_index: bool = False,

        right_index: bool = False,

        sort: bool = False,

        suffixes: Suffixes = ("_x", "_y"),

        copy: bool | lib.NoDefault = lib.no_default,

        indicator: str | bool = False,

        validate: MergeValidate | None = None,

    ) -> DataFrame:

        self._check_copy_deprecation(copy)



        from pandas.core.reshape.merge import merge



        return merge(

            self,

            right,

            how=how,

            on=on,

            left_on=left_on,

            right_on=right_on,

            left_index=left_index,

            right_index=right_index,

            sort=sort,

            suffixes=suffixes,

            indicator=indicator,

            validate=validate,

        )



    def round(

        self, decimals: int | dict[IndexLabel, int] | Series = 0, *args, **kwargs

    ) -> DataFrame:

        

        from pandas.core.reshape.concat import concat



        def _dict_round(df: DataFrame, decimals) -> Iterator[Series]:

            for col, vals in df.items():

                try:

                    yield _series_round(vals, decimals[col])

                except KeyError:

                    yield vals



        def _series_round(ser: Series, decimals: int) -> Series:

            if is_integer_dtype(ser.dtype) or is_float_dtype(ser.dtype):

                return ser.round(decimals)

            return ser



        nv.validate_round(args, kwargs)



        if isinstance(decimals, (dict, Series)):

            if isinstance(decimals, Series) and not decimals.index.is_unique:

                raise ValueError("Index of decimals must be unique")

            if is_dict_like(decimals) and not all(

                is_integer(value) for _, value in decimals.items()

            ):

                raise TypeError("Values in decimals must be integers")

            new_cols = list(_dict_round(self, decimals))

        elif is_integer(decimals):

                                     

                                                                                   

                                                             

            new_mgr = self._mgr.round(

                decimals=decimals,                          

            )

            return self._constructor_from_mgr(new_mgr, axes=new_mgr.axes).__finalize__(

                self, method="round"

            )

        else:

            raise TypeError("decimals must be an integer, a dict-like or a Series")



        if new_cols is not None and len(new_cols) > 0:

            return self._constructor(

                concat(new_cols, axis=1), index=self.index, columns=self.columns

            ).__finalize__(self, method="round")

        else:

            return self.copy(deep=False)



                                                                            

                               



    def corr(

        self,

        method: CorrelationMethod = "pearson",

        min_periods: int = 1,

        numeric_only: bool = False,

    ) -> DataFrame:

                      

        data = self._get_numeric_data() if numeric_only else self

        cols = data.columns

        idx = cols.copy()

        mat = data.to_numpy(dtype=float, na_value=np.nan, copy=False)



        if method == "pearson":

            correl = libalgos.nancorr(mat, minp=min_periods)

        elif method == "spearman":

            correl = libalgos.nancorr_spearman(mat, minp=min_periods)

        elif method == "kendall" or callable(method):

            if min_periods is None:

                min_periods = 1

            mat = mat.T

            corrf = nanops.get_corr_func(method)

            K = len(cols)

            correl = np.empty((K, K), dtype=float)

            mask = np.isfinite(mat)

            for i, ac in enumerate(mat):

                for j, bc in enumerate(mat):

                    if i > j:

                        continue



                    valid = mask[i] & mask[j]

                    if valid.sum() < min_periods:

                        c = np.nan

                    elif i == j:

                        c = 1.0

                    elif not valid.all():

                        c = corrf(ac[valid], bc[valid])

                    else:

                        c = corrf(ac, bc)

                    correl[i, j] = c

                    correl[j, i] = c

        else:

            raise ValueError(

                "method must be either 'pearson', "

                "'spearman', 'kendall', or a callable, "

                f"'{method}' was supplied"

            )



        result = self._constructor(correl, index=idx, columns=cols, copy=False)

        return result.__finalize__(self, method="corr")



    def cov(

        self,

        min_periods: int | None = None,

        ddof: int | None = 1,

        numeric_only: bool = False,

    ) -> DataFrame:

        

        data = self._get_numeric_data() if numeric_only else self

        if any(blk.dtype.kind in "mM" for blk in self._mgr.blocks):

            msg = (

                "DataFrame contains columns with dtype datetime64 "

                "or timedelta64, which are not supported for cov."

            )

            raise TypeError(msg)

        cols = data.columns

        idx = cols.copy()

        mat = data.to_numpy(dtype=float, na_value=np.nan, copy=False)



        if notna(mat).all():

            if min_periods is not None and min_periods > len(mat):

                base_cov = np.empty((mat.shape[1], mat.shape[1]))

                base_cov.fill(np.nan)

            else:

                base_cov = np.cov(mat.T, ddof=ddof)

            base_cov = base_cov.reshape((len(cols), len(cols)))

        else:

            base_cov = libalgos.nancorr(mat, cov=True, minp=min_periods)



        result = self._constructor(base_cov, index=idx, columns=cols, copy=False)

        return result.__finalize__(self, method="cov")



    def corrwith(

        self,

        other: DataFrame | Series,

        axis: Axis = 0,

        drop: bool = False,

        method: CorrelationMethod = "pearson",

        numeric_only: bool = False,

        min_periods: int | None = None,

    ) -> Series:

        

        axis = self._get_axis_number(axis)

        this = self._get_numeric_data() if numeric_only else self



        if isinstance(other, Series):

            return this.apply(

                lambda x: other.corr(x, method=method, min_periods=min_periods),

                axis=axis,

            )



        if numeric_only:

            other = other._get_numeric_data()

        left, right = this.align(other, join="inner")



        if axis == 1:

            left = left.T

            right = right.T



        if method == "pearson":

                                 

            left = left + right * 0

            right = right + left * 0



                           

            ldem = left - left.mean(numeric_only=numeric_only)

            rdem = right - right.mean(numeric_only=numeric_only)



            num = (ldem * rdem).sum()

            dom = (

                (left.count() - 1)

                * left.std(numeric_only=numeric_only)

                * right.std(numeric_only=numeric_only)

            )



            correl = num / dom



        elif method in ["kendall", "spearman"] or callable(method):



            def c(x):

                return nanops.nancorr(x[0], x[1], method=method)



            correl = self._constructor_sliced(

                map(c, zip(left.values.T, right.values.T)),

                index=left.columns,

                copy=False,

            )



        else:

            raise ValueError(

                f"Invalid method {method} was passed, "

                "valid methods are: 'pearson', 'kendall', "

                "'spearman', or callable"

            )



        if not drop:

                                                           

                                                        

            raxis: AxisInt = 1 if axis == 0 else 0

            result_index = this._get_axis(raxis).union(other._get_axis(raxis))

            idx_diff = result_index.difference(correl.index)



            if len(idx_diff) > 0:

                correl = correl._append_internal(

                    Series([np.nan] * len(idx_diff), index=idx_diff)

                )



        return correl



                                                                            

                                



    def count(self, axis: Axis = 0, numeric_only: bool = False) -> Series:

        

        axis = self._get_axis_number(axis)



        if numeric_only:

            frame = self._get_numeric_data()

        else:

            frame = self



                 

        if len(frame._get_axis(axis)) == 0:

            result = self._constructor_sliced(0, index=frame._get_agg_axis(axis))

        else:

            result = notna(frame).sum(axis=axis)



        return result.astype("int64").__finalize__(self, method="count")



    def _reduce(

        self,

        op,

        name: str,

        *,

        axis: Axis = 0,

        skipna: bool = True,

        numeric_only: bool = False,

        filter_type=None,

        **kwds,

    ):

        assert filter_type is None or filter_type == "bool", filter_type

        out_dtype = "bool" if filter_type == "bool" else None



        if axis is not None:

            axis = self._get_axis_number(axis)



        def func(values: np.ndarray):

                                                                       

            return op(values, axis=axis, skipna=skipna, **kwds)



        def blk_func(values, axis: Axis = 1):

            if isinstance(values, ExtensionArray):

                if not is_1d_only_ea_dtype(values.dtype):

                    return values._reduce(name, axis=1, skipna=skipna, **kwds)

                return values._reduce(name, skipna=skipna, keepdims=True, **kwds)

            else:

                return op(values, axis=axis, skipna=skipna, **kwds)



        def _get_data() -> DataFrame:

            if filter_type is None:

                data = self._get_numeric_data()

            else:

                                    

                assert filter_type == "bool"

                data = self._get_bool_data()

            return data



                                    

        df = self

        if numeric_only:

            df = _get_data()

        if axis is None:

            dtype = find_common_type([block.values.dtype for block in df._mgr.blocks])

            if isinstance(dtype, ExtensionDtype):

                df = df.astype(dtype)

                arr = concat_compat(list(df._iter_column_arrays()))

                return arr._reduce(name, skipna=skipna, keepdims=False, **kwds)

            return func(df.values)

        elif axis == 1:

            if len(df.index) == 0:

                                                                                  

                                                                              

                                                                       

                result = df._reduce(

                    op,

                    name,

                    axis=0,

                    skipna=skipna,

                    numeric_only=False,

                    filter_type=filter_type,

                    **kwds,

                ).iloc[:0]

                result.index = df.index

                return result



                                                                   

            if df.shape[1] and name != "kurt":

                dtype = find_common_type(

                    [block.values.dtype for block in df._mgr.blocks]

                )

                if isinstance(dtype, ExtensionDtype):

                                                                        

                                                                                  

                                                                                     

                                                                                   

                                                                                     

                                  

                    name = {"argmax": "idxmax", "argmin": "idxmin"}.get(name, name)

                    df = df.astype(dtype)

                    arr = concat_compat(list(df._iter_column_arrays()))

                    nrows, ncols = df.shape

                    row_index = np.tile(np.arange(nrows), ncols)

                    col_index = np.repeat(np.arange(ncols), nrows)

                    ser = Series(arr, index=col_index, copy=False)

                    if name == "all":

                                                                     

                                                              

                                                                               

                        skipna = True

                    result = ser.groupby(row_index).agg(name, **kwds, skipna=skipna)

                    result.index = df.index

                    return result



            df = df.T



                                                                     

                                                           

        res = df._mgr.reduce(blk_func)

        out = df._constructor_from_mgr(res, axes=res.axes).iloc[0]

        if out_dtype is not None and out.dtype != "boolean":

            out = out.astype(out_dtype)

        elif (df._mgr.get_dtypes() == object).any() and name not in ["any", "all"]:

            out = out.astype(object)

        elif len(self) == 0 and out.dtype == object and name in ("sum", "prod"):

                                                                  

                                                       

            out = out.astype(np.float64)



        return out



    def _reduce_axis1(self, name: str, func, skipna: bool) -> Series:

        

        if name == "all":

            result = np.ones(len(self), dtype=bool)

            ufunc = np.logical_and

        elif name == "any":

            result = np.zeros(len(self), dtype=bool)

                                                     

                                                                            

                                                              

                                                                     

                              

            ufunc = np.logical_or                            

        else:

            raise NotImplementedError(name)



        for blocks in self._mgr.blocks:

            middle = func(blocks.values, axis=0, skipna=skipna)

            result = ufunc(result, middle)



        res_ser = self._constructor_sliced(result, index=self.index, copy=False)

        return res_ser



                                                                     

    @overload                          

    def any(

        self,

        *,

        axis: Axis = ...,

        bool_only: bool = ...,

        skipna: bool = ...,

        **kwargs,

    ) -> Series: ...



    @overload

    def any(

        self,

        *,

        axis: None,

        bool_only: bool = ...,

        skipna: bool = ...,

        **kwargs,

    ) -> bool: ...



    @overload

    def any(

        self,

        *,

        axis: Axis | None,

        bool_only: bool = ...,

        skipna: bool = ...,

        **kwargs,

    ) -> Series | bool: ...



    @doc(make_doc("any", ndim=1))

    def any(

        self,

        *,

        axis: Axis | None = 0,

        bool_only: bool = False,

        skipna: bool = True,

        **kwargs,

    ) -> Series | bool:

        result = self._logical_func(

            "any", nanops.nanany, axis, bool_only, skipna, **kwargs

        )

        if isinstance(result, Series):

            result = result.__finalize__(self, method="any")

        return result



    @overload

    def all(

        self,

        *,

        axis: Axis = ...,

        bool_only: bool = ...,

        skipna: bool = ...,

        **kwargs,

    ) -> Series: ...



    @overload

    def all(

        self,

        *,

        axis: None,

        bool_only: bool = ...,

        skipna: bool = ...,

        **kwargs,

    ) -> bool: ...



    @overload

    def all(

        self,

        *,

        axis: Axis | None,

        bool_only: bool = ...,

        skipna: bool = ...,

        **kwargs,

    ) -> Series | bool: ...



    @deprecate_nonkeyword_arguments(Pandas4Warning, allowed_args=["self"], name="all")

    @doc(make_doc("all", ndim=1))

    def all(

        self,

        axis: Axis | None = 0,

        bool_only: bool = False,

        skipna: bool = True,

        **kwargs,

    ) -> Series | bool:

        result = self._logical_func(

            "all", nanops.nanall, axis, bool_only, skipna, **kwargs

        )

        if isinstance(result, Series):

            result = result.__finalize__(self, method="all")

        return result



                                                                     

    @overload                          

    def min(

        self,

        *,

        axis: Axis = ...,

        skipna: bool = ...,

        numeric_only: bool = ...,

        **kwargs,

    ) -> Series: ...



    @overload

    def min(

        self,

        *,

        axis: None,

        skipna: bool = ...,

        numeric_only: bool = ...,

        **kwargs,

    ) -> Any: ...



    @overload

    def min(

        self,

        *,

        axis: Axis | None,

        skipna: bool = ...,

        numeric_only: bool = ...,

        **kwargs,

    ) -> Series | Any: ...



    @deprecate_nonkeyword_arguments(Pandas4Warning, allowed_args=["self"], name="min")

    @doc(make_doc("min", ndim=2))

    def min(

        self,

        axis: Axis | None = 0,

        skipna: bool = True,

        numeric_only: bool = False,

        **kwargs,

    ) -> Series | Any:

        result = super().min(

            axis=axis, skipna=skipna, numeric_only=numeric_only, **kwargs

        )

        if isinstance(result, Series):

            result = result.__finalize__(self, method="min")

        return result



                                                                     

    @overload                          

    def max(

        self,

        *,

        axis: Axis = ...,

        skipna: bool = ...,

        numeric_only: bool = ...,

        **kwargs,

    ) -> Series: ...



    @overload

    def max(

        self,

        *,

        axis: None,

        skipna: bool = ...,

        numeric_only: bool = ...,

        **kwargs,

    ) -> Any: ...



    @overload

    def max(

        self,

        *,

        axis: Axis | None,

        skipna: bool = ...,

        numeric_only: bool = ...,

        **kwargs,

    ) -> Series | Any: ...



    @deprecate_nonkeyword_arguments(Pandas4Warning, allowed_args=["self"], name="max")

    @doc(make_doc("max", ndim=2))

    def max(

        self,

        axis: Axis | None = 0,

        skipna: bool = True,

        numeric_only: bool = False,

        **kwargs,

    ) -> Series | Any:

        result = super().max(

            axis=axis, skipna=skipna, numeric_only=numeric_only, **kwargs

        )

        if isinstance(result, Series):

            result = result.__finalize__(self, method="max")

        return result



    @deprecate_nonkeyword_arguments(Pandas4Warning, allowed_args=["self"], name="sum")

    def sum(

        self,

        axis: Axis | None = 0,

        skipna: bool = True,

        numeric_only: bool = False,

        min_count: int = 0,

        **kwargs,

    ) -> Series:

        

        result = super().sum(

            axis=axis,

            skipna=skipna,

            numeric_only=numeric_only,

            min_count=min_count,

            **kwargs,

        )

        if isinstance(result, Series):

            result = result.__finalize__(self, method="sum")

        return result



    @deprecate_nonkeyword_arguments(Pandas4Warning, allowed_args=["self"], name="prod")

    def prod(

        self,

        axis: Axis | None = 0,

        skipna: bool = True,

        numeric_only: bool = False,

        min_count: int = 0,

        **kwargs,

    ) -> Series:

        

        result = super().prod(

            axis=axis,

            skipna=skipna,

            numeric_only=numeric_only,

            min_count=min_count,

            **kwargs,

        )

        if isinstance(result, Series):

            result = result.__finalize__(self, method="prod")

        return result



                                                                      

    @overload                          

    def mean(

        self,

        *,

        axis: Axis = ...,

        skipna: bool = ...,

        numeric_only: bool = ...,

        **kwargs,

    ) -> Series: ...



    @overload

    def mean(

        self,

        *,

        axis: None,

        skipna: bool = ...,

        numeric_only: bool = ...,

        **kwargs,

    ) -> Any: ...



    @overload

    def mean(

        self,

        *,

        axis: Axis | None,

        skipna: bool = ...,

        numeric_only: bool = ...,

        **kwargs,

    ) -> Series | Any: ...



    @deprecate_nonkeyword_arguments(Pandas4Warning, allowed_args=["self"], name="mean")

    @doc(make_doc("mean", ndim=2))

    def mean(

        self,

        axis: Axis | None = 0,

        skipna: bool = True,

        numeric_only: bool = False,

        **kwargs,

    ) -> Series | Any:

        result = super().mean(

            axis=axis, skipna=skipna, numeric_only=numeric_only, **kwargs

        )

        if isinstance(result, Series):

            result = result.__finalize__(self, method="mean")

        return result



                                                                        

    @overload                          

    def median(

        self,

        *,

        axis: Axis = ...,

        skipna: bool = ...,

        numeric_only: bool = ...,

        **kwargs,

    ) -> Series: ...



    @overload

    def median(

        self,

        *,

        axis: None,

        skipna: bool = ...,

        numeric_only: bool = ...,

        **kwargs,

    ) -> Any: ...



    @overload

    def median(

        self,

        *,

        axis: Axis | None,

        skipna: bool = ...,

        numeric_only: bool = ...,

        **kwargs,

    ) -> Series | Any: ...



    @deprecate_nonkeyword_arguments(

        Pandas4Warning, allowed_args=["self"], name="median"

    )

    @doc(make_doc("median", ndim=2))

    def median(

        self,

        axis: Axis | None = 0,

        skipna: bool = True,

        numeric_only: bool = False,

        **kwargs,

    ) -> Series | Any:

        result = super().median(

            axis=axis, skipna=skipna, numeric_only=numeric_only, **kwargs

        )

        if isinstance(result, Series):

            result = result.__finalize__(self, method="median")

        return result



                                                                     

    @overload                          

    def sem(

        self,

        *,

        axis: Axis = ...,

        skipna: bool = ...,

        ddof: int = ...,

        numeric_only: bool = ...,

        **kwargs,

    ) -> Series: ...



    @overload

    def sem(

        self,

        *,

        axis: None,

        skipna: bool = ...,

        ddof: int = ...,

        numeric_only: bool = ...,

        **kwargs,

    ) -> Any: ...



    @overload

    def sem(

        self,

        *,

        axis: Axis | None,

        skipna: bool = ...,

        ddof: int = ...,

        numeric_only: bool = ...,

        **kwargs,

    ) -> Series | Any: ...



    @deprecate_nonkeyword_arguments(Pandas4Warning, allowed_args=["self"], name="sem")

    def sem(

        self,

        axis: Axis | None = 0,

        skipna: bool = True,

        ddof: int = 1,

        numeric_only: bool = False,

        **kwargs,

    ) -> Series | Any:

        

        result = super().sem(

            axis=axis, skipna=skipna, ddof=ddof, numeric_only=numeric_only, **kwargs

        )

        if isinstance(result, Series):

            result = result.__finalize__(self, method="sem")

        return result



                                                                     

    @overload                          

    def var(

        self,

        *,

        axis: Axis = ...,

        skipna: bool = ...,

        ddof: int = ...,

        numeric_only: bool = ...,

        **kwargs,

    ) -> Series: ...



    @overload

    def var(

        self,

        *,

        axis: None,

        skipna: bool = ...,

        ddof: int = ...,

        numeric_only: bool = ...,

        **kwargs,

    ) -> Any: ...



    @overload

    def var(

        self,

        *,

        axis: Axis | None,

        skipna: bool = ...,

        ddof: int = ...,

        numeric_only: bool = ...,

        **kwargs,

    ) -> Series | Any: ...



    @deprecate_nonkeyword_arguments(Pandas4Warning, allowed_args=["self"], name="var")

    def var(

        self,

        axis: Axis | None = 0,

        skipna: bool = True,

        ddof: int = 1,

        numeric_only: bool = False,

        **kwargs,

    ) -> Series | Any:

        

        result = super().var(

            axis=axis, skipna=skipna, ddof=ddof, numeric_only=numeric_only, **kwargs

        )

        if isinstance(result, Series):

            result = result.__finalize__(self, method="var")

        return result



                                                                     

    @overload                          

    def std(

        self,

        *,

        axis: Axis = ...,

        skipna: bool = ...,

        ddof: int = ...,

        numeric_only: bool = ...,

        **kwargs,

    ) -> Series: ...



    @overload

    def std(

        self,

        *,

        axis: None,

        skipna: bool = ...,

        ddof: int = ...,

        numeric_only: bool = ...,

        **kwargs,

    ) -> Any: ...



    @overload

    def std(

        self,

        *,

        axis: Axis | None,

        skipna: bool = ...,

        ddof: int = ...,

        numeric_only: bool = ...,

        **kwargs,

    ) -> Series | Any: ...



    @deprecate_nonkeyword_arguments(Pandas4Warning, allowed_args=["self"], name="std")

    def std(

        self,

        axis: Axis | None = 0,

        skipna: bool = True,

        ddof: int = 1,

        numeric_only: bool = False,

        **kwargs,

    ) -> Series | Any:

        

        result = super().std(

            axis=axis, skipna=skipna, ddof=ddof, numeric_only=numeric_only, **kwargs

        )

        if isinstance(result, Series):

            result = result.__finalize__(self, method="std")

        return result



                                                                      

    @overload                          

    def skew(

        self,

        *,

        axis: Axis = ...,

        skipna: bool = ...,

        numeric_only: bool = ...,

        **kwargs,

    ) -> Series: ...



    @overload

    def skew(

        self,

        *,

        axis: None,

        skipna: bool = ...,

        numeric_only: bool = ...,

        **kwargs,

    ) -> Any: ...



    @overload

    def skew(

        self,

        *,

        axis: Axis | None,

        skipna: bool = ...,

        numeric_only: bool = ...,

        **kwargs,

    ) -> Series | Any: ...



    @deprecate_nonkeyword_arguments(Pandas4Warning, allowed_args=["self"], name="skew")

    def skew(

        self,

        axis: Axis | None = 0,

        skipna: bool = True,

        numeric_only: bool = False,

        **kwargs,

    ) -> Series | Any:

        

        result = super().skew(

            axis=axis, skipna=skipna, numeric_only=numeric_only, **kwargs

        )

        if isinstance(result, Series):

            result = result.__finalize__(self, method="skew")

        return result



                                                                      

    @overload                          

    def kurt(

        self,

        *,

        axis: Axis = ...,

        skipna: bool = ...,

        numeric_only: bool = ...,

        **kwargs,

    ) -> Series: ...



    @overload

    def kurt(

        self,

        *,

        axis: None,

        skipna: bool = ...,

        numeric_only: bool = ...,

        **kwargs,

    ) -> Any: ...



    @overload

    def kurt(

        self,

        *,

        axis: Axis | None,

        skipna: bool = ...,

        numeric_only: bool = ...,

        **kwargs,

    ) -> Series | Any: ...



    @deprecate_nonkeyword_arguments(Pandas4Warning, allowed_args=["self"], name="kurt")

    def kurt(

        self,

        axis: Axis | None = 0,

        skipna: bool = True,

        numeric_only: bool = False,

        **kwargs,

    ) -> Series | Any:

        

        result = super().kurt(

            axis=axis, skipna=skipna, numeric_only=numeric_only, **kwargs

        )

        if isinstance(result, Series):

            result = result.__finalize__(self, method="kurt")

        return result



                                             

    kurtosis = kurt                            

    product = prod



    @doc(make_doc("cummin", ndim=2))

    def cummin(

        self,

        axis: Axis = 0,

        skipna: bool = True,

        numeric_only: bool = False,

        *args,

        **kwargs,

    ) -> Self:

        data = self._get_numeric_data() if numeric_only else self

        return NDFrame.cummin(data, axis, skipna, *args, **kwargs)



    @doc(make_doc("cummax", ndim=2))

    def cummax(

        self,

        axis: Axis = 0,

        skipna: bool = True,

        numeric_only: bool = False,

        *args,

        **kwargs,

    ) -> Self:

        data = self._get_numeric_data() if numeric_only else self

        return NDFrame.cummax(data, axis, skipna, *args, **kwargs)



    @doc(make_doc("cumsum", ndim=2))

    def cumsum(

        self,

        axis: Axis = 0,

        skipna: bool = True,

        numeric_only: bool = False,

        *args,

        **kwargs,

    ) -> Self:

        data = self._get_numeric_data() if numeric_only else self

        return NDFrame.cumsum(data, axis, skipna, *args, **kwargs)



    @doc(make_doc("cumprod", 2))

    def cumprod(

        self,

        axis: Axis = 0,

        skipna: bool = True,

        numeric_only: bool = False,

        *args,

        **kwargs,

    ) -> Self:

        data = self._get_numeric_data() if numeric_only else self

        return NDFrame.cumprod(data, axis, skipna, *args, **kwargs)



    def nunique(self, axis: Axis = 0, dropna: bool = True) -> Series:

        

        return self.apply(Series.nunique, axis=axis, dropna=dropna)



    def idxmin(

        self, axis: Axis = 0, skipna: bool = True, numeric_only: bool = False

    ) -> Series:

        

        axis = self._get_axis_number(axis)



        if self.empty and len(self.axes[axis]):

            axis_dtype = self.axes[axis].dtype

            return self._constructor_sliced(dtype=axis_dtype)



        if numeric_only:

            data = self._get_numeric_data()

        else:

            data = self



        res = data._reduce(

            nanops.nanargmin, "argmin", axis=axis, skipna=skipna, numeric_only=False

        )

        indices = res._values

                                                               



        if (indices == -1).any():

            if skipna:

                msg = "Encountered all NA values"

            else:

                msg = "Encountered an NA values with skipna=False"

            raise ValueError(msg)



        index = data._get_axis(axis)

        result = algorithms.take(

            index._values, indices, allow_fill=True, fill_value=index._na_value

        )

        final_result = data._constructor_sliced(result, index=data._get_agg_axis(axis))

        return final_result.__finalize__(self, method="idxmin")



    def idxmax(

        self, axis: Axis = 0, skipna: bool = True, numeric_only: bool = False

    ) -> Series:

        

        axis = self._get_axis_number(axis)



        if self.empty and len(self.axes[axis]):

            axis_dtype = self.axes[axis].dtype

            return self._constructor_sliced(dtype=axis_dtype)



        if numeric_only:

            data = self._get_numeric_data()

        else:

            data = self



        res = data._reduce(

            nanops.nanargmax, "argmax", axis=axis, skipna=skipna, numeric_only=False

        )

        indices = res._values

                                                                



        if (indices == -1).any():

            if skipna:

                msg = "Encountered all NA values"

            else:

                msg = "Encountered an NA values with skipna=False"

            raise ValueError(msg)



        index = data._get_axis(axis)

        result = algorithms.take(

            index._values, indices, allow_fill=True, fill_value=index._na_value

        )

        final_result = data._constructor_sliced(result, index=data._get_agg_axis(axis))

        return final_result.__finalize__(self, method="idxmax")



    def _get_agg_axis(self, axis_num: int) -> Index:

        

        if axis_num == 0:

            return self.columns

        elif axis_num == 1:

            return self.index

        else:

            raise ValueError(f"Axis must be 0 or 1 (got {axis_num!r})")



    def mode(

        self, axis: Axis = 0, numeric_only: bool = False, dropna: bool = True

    ) -> DataFrame:

        

        data = self if not numeric_only else self._get_numeric_data()



        def f(s):

            return s.mode(dropna=dropna)



        data = data.apply(f, axis=axis)

                                                                   

        if data.empty:

            data.index = default_index(0)



        return data



    @overload

    def quantile(

        self,

        q: float = ...,

        axis: Axis = ...,

        numeric_only: bool = ...,

        interpolation: QuantileInterpolation = ...,

        method: Literal["single", "table"] = ...,

    ) -> Series: ...



    @overload

    def quantile(

        self,

        q: AnyArrayLike | Sequence[float],

        axis: Axis = ...,

        numeric_only: bool = ...,

        interpolation: QuantileInterpolation = ...,

        method: Literal["single", "table"] = ...,

    ) -> Series | DataFrame: ...



    @overload

    def quantile(

        self,

        q: float | AnyArrayLike | Sequence[float] = ...,

        axis: Axis = ...,

        numeric_only: bool = ...,

        interpolation: QuantileInterpolation = ...,

        method: Literal["single", "table"] = ...,

    ) -> Series | DataFrame: ...



    def quantile(

        self,

        q: float | AnyArrayLike | Sequence[float] = 0.5,

        axis: Axis = 0,

        numeric_only: bool = False,

        interpolation: QuantileInterpolation = "linear",

        method: Literal["single", "table"] = "single",

    ) -> Series | DataFrame:

        

        validate_percentile(q)

        axis = self._get_axis_number(axis)



        if not is_list_like(q):

                                                                                

                                                                                

                                                                                     

            res_df = self.quantile(

                [q],                           

                axis=axis,

                numeric_only=numeric_only,

                interpolation=interpolation,

                method=method,

            )

            if method == "single":

                res = res_df.iloc[0]

            else:

                                                         

                res = res_df.T.iloc[:, 0]

            if axis == 1 and len(self) == 0:

                                                          

                dtype = find_common_type(list(self.dtypes))

                if needs_i8_conversion(dtype):

                    return res.astype(dtype)

            return res



        q = Index(q, dtype=np.float64)

        data = self._get_numeric_data() if numeric_only else self



        if axis == 1:

            data = data.T



        if len(data.columns) == 0:

                                                                     

            cols = self.columns[:0]



            dtype = np.float64

            if axis == 1:

                                                          

                cdtype = find_common_type(list(self.dtypes))

                if needs_i8_conversion(cdtype):

                    dtype = cdtype



            res = self._constructor([], index=q, columns=cols, dtype=dtype)

            return res.__finalize__(self, method="quantile")



        valid_method = {"single", "table"}

        if method not in valid_method:

            raise ValueError(

                f"Invalid method: {method}. Method must be in {valid_method}."

            )

        if method == "single":

            res = data._mgr.quantile(qs=q, interpolation=interpolation)

        elif method == "table":

            valid_interpolation = {"nearest", "lower", "higher"}

            if interpolation not in valid_interpolation:

                raise ValueError(

                    f"Invalid interpolation: {interpolation}. "

                    f"Interpolation must be in {valid_interpolation}"

                )

                                    

            if len(data) == 0:

                if data.ndim == 2:

                    dtype = find_common_type(list(self.dtypes))

                else:

                    dtype = self.dtype

                return self._constructor([], index=q, columns=data.columns, dtype=dtype)



            q_idx = np.quantile(np.arange(len(data)), q, method=interpolation)



            by = data.columns

            if len(by) > 1:

                keys = [data._get_label_or_level_values(x) for x in by]

                indexer = lexsort_indexer(keys)

            else:

                k = data._get_label_or_level_values(by[0])

                indexer = nargsort(k)



            res = data._mgr.take(indexer[q_idx], verify=False)

            res.axes[1] = q



        result = self._constructor_from_mgr(res, axes=res.axes)

        return result.__finalize__(self, method="quantile")



    def to_timestamp(

        self,

        freq: Frequency | None = None,

        how: ToTimestampHow = "start",

        axis: Axis = 0,

        copy: bool | lib.NoDefault = lib.no_default,

    ) -> DataFrame:

        

        self._check_copy_deprecation(copy)

        new_obj = self.copy(deep=False)



        axis_name = self._get_axis_name(axis)

        old_ax = getattr(self, axis_name)

        if not isinstance(old_ax, PeriodIndex):

            raise TypeError(f"unsupported Type {type(old_ax).__name__}")



        new_ax = old_ax.to_timestamp(freq=freq, how=how)



        setattr(new_obj, axis_name, new_ax)

        return new_obj



    def to_period(

        self,

        freq: Frequency | None = None,

        axis: Axis = 0,

        copy: bool | lib.NoDefault = lib.no_default,

    ) -> DataFrame:

        

        self._check_copy_deprecation(copy)

        new_obj = self.copy(deep=False)



        axis_name = self._get_axis_name(axis)

        old_ax = getattr(self, axis_name)

        if not isinstance(old_ax, DatetimeIndex):

            raise TypeError(f"unsupported Type {type(old_ax).__name__}")



        new_ax = old_ax.to_period(freq=freq)



        setattr(new_obj, axis_name, new_ax)

        return new_obj



    def isin(self, values: Series | DataFrame | Sequence | Mapping) -> DataFrame:

        

        if isinstance(values, dict):

            from pandas.core.reshape.concat import concat



            values = collections.defaultdict(list, values)

            result = concat(

                (

                    self.iloc[:, [i]].isin(values[col])

                    for i, col in enumerate(self.columns)

                ),

                axis=1,

            )

        elif isinstance(values, Series):

            if not values.index.is_unique:

                raise ValueError("cannot compute isin with a duplicate axis.")

            result = self.eq(values.reindex_like(self), axis="index")

        elif isinstance(values, DataFrame):

            if not (values.columns.is_unique and values.index.is_unique):

                raise ValueError("cannot compute isin with a duplicate axis.")

            result = self.eq(values.reindex_like(self))

        else:

            if not is_list_like(values):

                raise TypeError(

                    "only list-like or dict-like objects are allowed "

                    "to be passed to DataFrame.isin(), "

                    f"you passed a '{type(values).__name__}'"

                )



            def isin_(x):

                                                                                  

                                                                         

                                                                               

                                             

                result = algorithms.isin(

                    x.ravel(),

                    values,                          

                )

                return result.reshape(x.shape)



            res_mgr = self._mgr.apply(isin_)

            result = self._constructor_from_mgr(

                res_mgr,

                axes=res_mgr.axes,

            )

        return result.__finalize__(self, method="isin")



                                                                            

                           

    _AXIS_ORDERS: list[Literal["index", "columns"]] = ["index", "columns"]

    _AXIS_TO_AXIS_NUMBER: dict[Axis, int] = {

        **NDFrame._AXIS_TO_AXIS_NUMBER,

        1: 1,

        "columns": 1,

    }

    _AXIS_LEN = len(_AXIS_ORDERS)

    _info_axis_number: Literal[1] = 1

    _info_axis_name: Literal["columns"] = "columns"



    index = properties.AxisProperty(

        axis=1,

        doc="""
        The index (row labels) of the DataFrame.

        The index of a DataFrame is a series of labels that identify each row.
        The labels can be integers, strings, or any other hashable type. The index
        is used for label-based access and alignment, and can be accessed or
        modified using this attribute.

        Returns
        -------
        pandas.Index
            The index labels of the DataFrame.

        See Also
        --------
        DataFrame.columns : The column labels of the DataFrame.
        DataFrame.to_numpy : Convert the DataFrame to a NumPy array.

        Examples
        --------
        >>> df = pd.DataFrame({'Name': ['Alice', 'Bob', 'Aritra'],
        ...                    'Age': [25, 30, 35],
        ...                    'Location': ['Seattle', 'New York', 'Kona']},
        ...                   index=([10, 20, 30]))
        >>> df.index
        Index([10, 20, 30], dtype='int64')

        In this example, we create a DataFrame with 3 rows and 3 columns,
        including Name, Age, and Location information. We set the index labels to
        be the integers 10, 20, and 30. We then access the `index` attribute of the
        DataFrame, which returns an `Index` object containing the index labels.

        >>> df.index = [100, 200, 300]
        >>> df
            Name  Age Location
        100  Alice   25  Seattle
        200    Bob   30 New York
        300  Aritra  35    Kona

        In this example, we modify the index labels of the DataFrame by assigning
        a new list of labels to the `index` attribute. The DataFrame is then
        updated with the new labels, and the output shows the modified DataFrame.
        """,

    )

    columns = properties.AxisProperty(

        axis=0,

        doc="""
        The column labels of the DataFrame.

        This property holds the column names as a pandas ``Index`` object.
        It provides an immutable sequence of column labels that can be
        used for data selection, renaming, and alignment in DataFrame operations.

        Returns
        -------
        pandas.Index
            The column labels of the DataFrame.

        See Also
        --------
        DataFrame.index: The index (row labels) of the DataFrame.
        DataFrame.axes: Return a list representing the axes of the DataFrame.

        Examples
        --------
        >>> df = pd.DataFrame({'A': [1, 2], 'B': [3, 4]})
        >>> df
                A  B
        0    1  3
        1    2  4
        >>> df.columns
        Index(['A', 'B'], dtype='object')
        """,

    )



                                                                            

                                       

    plot = Accessor("plot", pandas.plotting.PlotAccessor)

    hist = pandas.plotting.hist_frame

    boxplot = pandas.plotting.boxplot_frame

    sparse = Accessor("sparse", SparseFrameAccessor)



                                                                            

                                



    def _to_dict_of_blocks(self):

        

        mgr = self._mgr

        return {

            k: self._constructor_from_mgr(v, axes=v.axes).__finalize__(self)

            for k, v in mgr.to_iter_dict()

        }



    @property

    def values(self) -> np.ndarray:

        

        return self._mgr.as_array()





def _from_nested_dict(

    data: Mapping[HashableT, Mapping[HashableT2, T]],

) -> collections.defaultdict[HashableT2, dict[HashableT, T]]:

    new_data: collections.defaultdict[HashableT2, dict[HashableT, T]] = (

        collections.defaultdict(dict)

    )

    for index, s in data.items():

        for col, v in s.items():

            new_data[col][index] = v

    return new_data





def _reindex_for_setitem(

    value: DataFrame | Series, index: Index

) -> tuple[ArrayLike, BlockValuesRefs | None]:

                          



    if value.index.equals(index) or not len(index):

        if isinstance(value, Series):

            return value._values, value._references

        return value._values.copy(), None



             

    try:

        reindexed_value = value.reindex(index)._values

    except ValueError as err:

                                                                       

        if not value.index.is_unique:

                            

            raise err



        raise TypeError(

            "incompatible index of inserted column with frame index"

        ) from err

    return reindexed_value, None

