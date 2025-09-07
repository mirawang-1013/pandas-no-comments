



from __future__ import annotations



import textwrap

from typing import (

    TYPE_CHECKING,

    Any,

    Generic,

    Literal,

    Self,

    cast,

    final,

    overload,

)



import numpy as np



from pandas._libs import lib

from pandas._typing import (

    AxisInt,

    DtypeObj,

    IndexLabel,

    NDFrameT,

    Shape,

    npt,

)

from pandas.compat import PYPY

from pandas.compat.numpy import function as nv

from pandas.errors import AbstractMethodError

from pandas.util._decorators import (

    cache_readonly,

    doc,

)



from pandas.core.dtypes.cast import can_hold_element

from pandas.core.dtypes.common import (

    is_object_dtype,

    is_scalar,

)

from pandas.core.dtypes.dtypes import ExtensionDtype

from pandas.core.dtypes.generic import (

    ABCDataFrame,

    ABCIndex,

    ABCMultiIndex,

    ABCSeries,

)

from pandas.core.dtypes.missing import (

    isna,

    remove_na_arraylike,

)



from pandas.core import (

    algorithms,

    nanops,

    ops,

)

from pandas.core.accessor import DirNamesMixin

from pandas.core.arraylike import OpsMixin

from pandas.core.arrays import ExtensionArray

from pandas.core.construction import (

    ensure_wrapped_if_datetimelike,

    extract_array,

)



if TYPE_CHECKING:

    from collections.abc import (

        Hashable,

        Iterator,

    )



    from pandas._typing import (

        DropKeep,

        NumpySorter,

        NumpyValueArrayLike,

        ScalarLike_co,

    )



    from pandas import (

        DataFrame,

        Index,

        Series,

    )





_shared_docs: dict[str, str] = {}





class PandasObject(DirNamesMixin):

    



                                                                                     

    _cache: dict[str, Any]



    @property

    def _constructor(self) -> type[Self]:

        

        return type(self)



    def __repr__(self) -> str:

        

                                               

        return object.__repr__(self)



    def _reset_cache(self, key: str | None = None) -> None:

        

        if not hasattr(self, "_cache"):

            return

        if key is None:

            self._cache.clear()

        else:

            self._cache.pop(key, None)



    def __sizeof__(self) -> int:

        

        memory_usage = getattr(self, "memory_usage", None)

        if memory_usage:

            mem = memory_usage(deep=True)

            return int(mem if is_scalar(mem) else mem.sum())



                                                                      

        return super().__sizeof__()





class NoNewAttributesMixin:

    



    def _freeze(self) -> None:

        

        object.__setattr__(self, "__frozen", True)



                                                                

    def __setattr__(self, key: str, value) -> None:

                                       

                                                                           

                 

                                                               

                                                             

        if getattr(self, "__frozen", False) and not (

            key == "_cache"

            or key in type(self).__dict__

            or getattr(self, key, None) is not None

        ):

            raise AttributeError(f"You cannot add any new attribute '{key}'")

        object.__setattr__(self, key, value)





class SelectionMixin(Generic[NDFrameT]):

    



    obj: NDFrameT

    _selection: IndexLabel | None = None

    exclusions: frozenset[Hashable]

    _internal_names = ["_cache", "__setstate__"]

    _internal_names_set = set(_internal_names)



    @final

    @property

    def _selection_list(self):

        if not isinstance(

            self._selection, (list, tuple, ABCSeries, ABCIndex, np.ndarray)

        ):

            return [self._selection]

        return self._selection



    @cache_readonly

    def _selected_obj(self):

        if self._selection is None or isinstance(self.obj, ABCSeries):

            return self.obj

        else:

            return self.obj[self._selection]



    @final

    @cache_readonly

    def ndim(self) -> int:

        return self._selected_obj.ndim



    @final

    @cache_readonly

    def _obj_with_exclusions(self):

        if isinstance(self.obj, ABCSeries):

            return self.obj



        if self._selection is not None:

            return self.obj[self._selection_list]



        if len(self.exclusions) > 0:

                                                                   

                                                              

                                                                            

                             

            return self.obj._drop_axis(self.exclusions, axis=1, only_slice=True)

        else:

            return self.obj



    def __getitem__(self, key):

        if self._selection is not None:

            raise IndexError(f"Column(s) {self._selection} already selected")



        if isinstance(key, (list, tuple, ABCSeries, ABCIndex, np.ndarray)):

            if len(self.obj.columns.intersection(key)) != len(set(key)):

                bad_keys = list(set(key).difference(self.obj.columns))

                raise KeyError(f"Columns not found: {str(bad_keys)[1:-1]}")

            return self._gotitem(list(key), ndim=2)



        else:

            if key not in self.obj:

                raise KeyError(f"Column not found: {key}")

            ndim = self.obj[key].ndim

            return self._gotitem(key, ndim=ndim)



    def _gotitem(self, key, ndim: int, subset=None):

        

        raise AbstractMethodError(self)



    @final

    def _infer_selection(self, key, subset: Series | DataFrame):

        

                                        

        selection = None

        if subset.ndim == 2 and (

            (lib.is_scalar(key) and key in subset) or lib.is_list_like(key)

        ):

            selection = key

        elif subset.ndim == 1 and lib.is_scalar(key) and key == subset.name:

            selection = key

        return selection



    def aggregate(self, func, *args, **kwargs):

        raise AbstractMethodError(self)



    agg = aggregate





class IndexOpsMixin(OpsMixin):

    



                           

    __array_priority__ = 1000

    _hidden_attrs: frozenset[str] = frozenset(

        ["tolist"]                                                            

    )



    @property

    def dtype(self) -> DtypeObj:

                                                     

        raise AbstractMethodError(self)



    @property

    def _values(self) -> ExtensionArray | np.ndarray:

                                                     

        raise AbstractMethodError(self)



    @final

    def transpose(self, *args, **kwargs) -> Self:

        

        nv.validate_transpose(args, kwargs)

        return self



    T = property(

        transpose,

        doc="""
        Return the transpose, which is by definition self.

        See Also
        --------
        Index : Immutable sequence used for indexing and alignment.

        Examples
        --------
        For Series:

        >>> s = pd.Series(['Ant', 'Bear', 'Cow'])
        >>> s
        0     Ant
        1    Bear
        2     Cow
        dtype: str
        >>> s.T
        0     Ant
        1    Bear
        2     Cow
        dtype: str

        For Index:

        >>> idx = pd.Index([1, 2, 3])
        >>> idx.T
        Index([1, 2, 3], dtype='int64')
        """,

    )



    @property

    def shape(self) -> Shape:

        

        return self._values.shape



    def __len__(self) -> int:

                                            

        raise AbstractMethodError(self)



                                                                               

                                                     

                                                     

    @property

    def ndim(self) -> int:

        

        return 1



    @final

    def item(self):

        

        if len(self) == 1:

            return next(iter(self))

        raise ValueError("can only convert an array of size 1 to a Python scalar")



    @property

    def nbytes(self) -> int:

        

        return self._values.nbytes



    @property

    def size(self) -> int:

        

        return len(self._values)



    @property

    def array(self) -> ExtensionArray:

        

        raise AbstractMethodError(self)



    def to_numpy(

        self,

        dtype: npt.DTypeLike | None = None,

        copy: bool = False,

        na_value: object = lib.no_default,

        **kwargs,

    ) -> np.ndarray:

        

        if isinstance(self.dtype, ExtensionDtype):

            return self.array.to_numpy(dtype, copy=copy, na_value=na_value, **kwargs)

        elif kwargs:

            bad_keys = next(iter(kwargs.keys()))

            raise TypeError(

                f"to_numpy() got an unexpected keyword argument '{bad_keys}'"

            )



        fillna = (

            na_value is not lib.no_default

                                                                            

            and not (na_value is np.nan and np.issubdtype(self.dtype, np.floating))

        )



        values = self._values

        if fillna and self.hasnans:

            if not can_hold_element(values, na_value):

                                                                                 

                                                                                     

                              

                values = np.asarray(values, dtype=dtype)

            else:

                values = values.copy()



            values[np.asanyarray(isna(self))] = na_value



        result = np.asarray(values, dtype=dtype)



        if (copy and not fillna) or not copy:

            if np.shares_memory(self._values[:2], result[:2]):

                                                             

                if not copy:

                    result = result.view()

                    result.flags.writeable = False

                else:

                    result = result.copy()



        return result



    @final

    @property

    def empty(self) -> bool:

        

        return not self.size



    @doc(op="max", oppose="min", value="largest")

    def argmax(

        self, axis: AxisInt | None = None, skipna: bool = True, *args, **kwargs

    ) -> int:

        

        delegate = self._values

        nv.validate_minmax_axis(axis)

        skipna = nv.validate_argmax_with_skipna(skipna, args, kwargs)



        if isinstance(delegate, ExtensionArray):

            return delegate.argmax(skipna=skipna)

        else:

            result = nanops.nanargmax(delegate, skipna=skipna)

                                                                                        

                    

            return result                              



    @doc(argmax, op="min", oppose="max", value="smallest")

    def argmin(

        self, axis: AxisInt | None = None, skipna: bool = True, *args, **kwargs

    ) -> int:

        delegate = self._values

        nv.validate_minmax_axis(axis)

        skipna = nv.validate_argmax_with_skipna(skipna, args, kwargs)



        if isinstance(delegate, ExtensionArray):

            return delegate.argmin(skipna=skipna)

        else:

            result = nanops.nanargmin(delegate, skipna=skipna)

                                                                                        

                    

            return result                              



    def tolist(self) -> list:

        

        return self._values.tolist()



    to_list = tolist



    def __iter__(self) -> Iterator:

        

                                                     

        if not isinstance(self._values, np.ndarray):

                                                          

            return iter(self._values)

        else:

            return map(self._values.item, range(self._values.size))



    @cache_readonly

    def hasnans(self) -> bool:

        

                                                                                  

                                

        return bool(isna(self).any())                            



    @final

    def _map_values(self, mapper, na_action=None):

        

        arr = self._values



        if isinstance(arr, ExtensionArray):

            return arr.map(mapper, na_action=na_action)



        return algorithms.map_array(arr, mapper, na_action=na_action)



    def value_counts(

        self,

        normalize: bool = False,

        sort: bool = True,

        ascending: bool = False,

        bins=None,

        dropna: bool = True,

    ) -> Series:

        

        return algorithms.value_counts_internal(

            self,

            sort=sort,

            ascending=ascending,

            normalize=normalize,

            bins=bins,

            dropna=dropna,

        )



    def unique(self):

        values = self._values

        if not isinstance(values, np.ndarray):

                                 

            result = values.unique()

        else:

            result = algorithms.unique1d(values)

        return result



    @final

    def nunique(self, dropna: bool = True) -> int:

        

        uniqs = self.unique()

        if dropna:

            uniqs = remove_na_arraylike(uniqs)

        return len(uniqs)



    @property

    def is_unique(self) -> bool:

        

        return self.nunique(dropna=False) == len(self)



    @property

    def is_monotonic_increasing(self) -> bool:

        

        from pandas import Index



        return Index(self).is_monotonic_increasing



    @property

    def is_monotonic_decreasing(self) -> bool:

        

        from pandas import Index



        return Index(self).is_monotonic_decreasing



    @final

    def _memory_usage(self, deep: bool = False) -> int:

        

        if hasattr(self.array, "memory_usage"):

            return self.array.memory_usage(                                               

                deep=deep,

            )



        v = self.array.nbytes

        if deep and is_object_dtype(self.dtype) and not PYPY:

            values = cast(np.ndarray, self._values)

            v += lib.memory_usage_of_objects(values)

        return v



    @doc(

        algorithms.factorize,

        values="",

        order="",

        size_hint="",

        sort=textwrap.dedent(

            """\
            sort : bool, default False
                Sort `uniques` and shuffle `codes` to maintain the
                relationship.
            """

        ),

    )

    def factorize(

        self,

        sort: bool = False,

        use_na_sentinel: bool = True,

    ) -> tuple[npt.NDArray[np.intp], Index]:

        codes, uniques = algorithms.factorize(

            self._values, sort=sort, use_na_sentinel=use_na_sentinel

        )

        if uniques.dtype == np.float16:

            uniques = uniques.astype(np.float32)



        if isinstance(self, ABCMultiIndex):

                                 

            uniques = self._constructor(uniques)

        else:

            from pandas import Index



            try:

                uniques = Index(uniques, dtype=self.dtype)

            except NotImplementedError:

                                                                                   

                                       

                uniques = Index(uniques)

        return codes, uniques



    _shared_docs["searchsorted"] = """
        Find indices where elements should be inserted to maintain order.

        Find the indices into a sorted {klass} `self` such that, if the
        corresponding elements in `value` were inserted before the indices,
        the order of `self` would be preserved.

        .. note::

            The {klass} *must* be monotonically sorted, otherwise
            wrong locations will likely be returned. Pandas does *not*
            check this for you.

        Parameters
        ----------
        value : array-like or scalar
            Values to insert into `self`.
        side : {{'left', 'right'}}, optional
            If 'left', the index of the first suitable location found is given.
            If 'right', return the last such index.  If there is no suitable
            index, return either 0 or N (where N is the length of `self`).
        sorter : 1-D array-like, optional
            Optional array of integer indices that sort `self` into ascending
            order. They are typically the result of ``np.argsort``.

        Returns
        -------
        int or array of int
            A scalar or array of insertion points with the
            same shape as `value`.

        See Also
        --------
        sort_values : Sort by the values along either axis.
        numpy.searchsorted : Similar method from NumPy.

        Notes
        -----
        Binary search is used to find the required insertion points.

        Examples
        --------
        >>> ser = pd.Series([1, 2, 3])
        >>> ser
        0    1
        1    2
        2    3
        dtype: int64

        >>> ser.searchsorted(4)
        np.int64(3)

        >>> ser.searchsorted([0, 4])
        array([0, 3])

        >>> ser.searchsorted([1, 3], side='left')
        array([0, 2])

        >>> ser.searchsorted([1, 3], side='right')
        array([1, 3])

        >>> ser = pd.Series(pd.to_datetime(['3/11/2000', '3/12/2000', '3/13/2000']))
        >>> ser
        0   2000-03-11
        1   2000-03-12
        2   2000-03-13
        dtype: datetime64[s]

        >>> ser.searchsorted('3/14/2000')
        np.int64(3)

        >>> ser = pd.Categorical(
        ...     ['apple', 'bread', 'bread', 'cheese', 'milk'], ordered=True
        ... )
        >>> ser
        ['apple', 'bread', 'bread', 'cheese', 'milk']
        Categories (4, str): ['apple' < 'bread' < 'cheese' < 'milk']

        >>> ser.searchsorted('bread')
        np.int64(1)

        >>> ser.searchsorted(['bread'], side='right')
        array([3])

        If the values are not monotonically sorted, wrong locations
        may be returned:

        >>> ser = pd.Series([2, 1, 3])
        >>> ser
        0    2
        1    1
        2    3
        dtype: int64

        >>> ser.searchsorted(1)  # doctest: +SKIP
        0  # wrong result, correct would be 1
        """



                                                                 

                                                                                



                                                                             

                  

    @overload

    def searchsorted(                                  

        self,

        value: ScalarLike_co,

        side: Literal["left", "right"] = ...,

        sorter: NumpySorter = ...,

    ) -> np.intp: ...



    @overload

    def searchsorted(

        self,

        value: npt.ArrayLike | ExtensionArray,

        side: Literal["left", "right"] = ...,

        sorter: NumpySorter = ...,

    ) -> npt.NDArray[np.intp]: ...



    @doc(_shared_docs["searchsorted"], klass="Index")

    def searchsorted(

        self,

        value: NumpyValueArrayLike | ExtensionArray,

        side: Literal["left", "right"] = "left",

        sorter: NumpySorter | None = None,

    ) -> npt.NDArray[np.intp] | np.intp:

        if isinstance(value, ABCDataFrame):

            msg = (

                "Value must be 1-D array-like or scalar, "

                f"{type(value).__name__} is not supported"

            )

            raise ValueError(msg)



        values = self._values

        if not isinstance(values, np.ndarray):

                                                                                  

            return values.searchsorted(value, side=side, sorter=sorter)



        return algorithms.searchsorted(

            values,

            value,

            side=side,

            sorter=sorter,

        )



    def drop_duplicates(self, *, keep: DropKeep = "first") -> Self:

        duplicated = self._duplicated(keep=keep)

                                                               

        return self[~duplicated]                       



    @final

    def _duplicated(self, keep: DropKeep = "first") -> npt.NDArray[np.bool_]:

        arr = self._values

        if isinstance(arr, ExtensionArray):

            return arr.duplicated(keep=keep)

        return algorithms.duplicated(arr, keep=keep)



    def _arith_method(self, other, op):

        res_name = ops.get_op_result_name(self, other)



        lvalues = self._values

        rvalues = extract_array(other, extract_numpy=True, extract_range=True)

        rvalues = ops.maybe_prepare_scalar_for_op(rvalues, lvalues.shape)

        rvalues = ensure_wrapped_if_datetimelike(rvalues)

        if isinstance(rvalues, range):

            rvalues = np.arange(rvalues.start, rvalues.stop, rvalues.step)



        with np.errstate(all="ignore"):

            result = ops.arithmetic_op(lvalues, rvalues, op)



        return self._construct_result(result, name=res_name, other=other)



    def _construct_result(self, result, name, other):

        

        raise AbstractMethodError(self)

