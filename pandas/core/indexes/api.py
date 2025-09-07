from __future__ import annotations



from typing import (

    TYPE_CHECKING,

    cast,

)



import numpy as np



from pandas._libs import (

    NaT,

    lib,

)

from pandas.errors import InvalidIndexError



from pandas.core.dtypes.cast import find_common_type



from pandas.core.algorithms import safe_sort

from pandas.core.indexes.base import (

    Index,

    _new_Index,

    ensure_index,

    ensure_index_from_sequences,

    get_unanimous_names,

    maybe_sequence_to_range,

)

from pandas.core.indexes.category import CategoricalIndex

from pandas.core.indexes.datetimes import DatetimeIndex

from pandas.core.indexes.interval import IntervalIndex

from pandas.core.indexes.multi import MultiIndex

from pandas.core.indexes.period import PeriodIndex

from pandas.core.indexes.range import RangeIndex

from pandas.core.indexes.timedeltas import TimedeltaIndex



if TYPE_CHECKING:

    from pandas._typing import Axis





__all__ = [

    "CategoricalIndex",

    "DatetimeIndex",

    "Index",

    "IntervalIndex",

    "InvalidIndexError",

    "MultiIndex",

    "NaT",

    "PeriodIndex",

    "RangeIndex",

    "TimedeltaIndex",

    "_new_Index",

    "all_indexes_same",

    "default_index",

    "ensure_index",

    "ensure_index_from_sequences",

    "get_objs_combined_axis",

    "get_unanimous_names",

    "maybe_sequence_to_range",

    "safe_sort_index",

    "union_indexes",

]





def get_objs_combined_axis(

    objs,

    intersect: bool = False,

    axis: Axis = 0,

    sort: bool = True,

) -> Index:

    

    obs_idxes = [obj._get_axis(axis) for obj in objs]

    return _get_combined_index(obs_idxes, intersect=intersect, sort=sort)





def _get_distinct_objs(objs: list[Index]) -> list[Index]:

    

    ids: set[int] = set()

    res = []

    for obj in objs:

        if id(obj) not in ids:

            ids.add(id(obj))

            res.append(obj)

    return res





def _get_combined_index(

    indexes: list[Index],

    intersect: bool = False,

    sort: bool = False,

) -> Index:

    

                               

    indexes = _get_distinct_objs(indexes)

    if len(indexes) == 0:

        index: Index = default_index(0)

    elif len(indexes) == 1:

        index = indexes[0]

    elif intersect:

        index = indexes[0]

        for other in indexes[1:]:

            index = index.intersection(other)

    else:

        index = union_indexes(indexes, sort=False)

        index = ensure_index(index)



    if sort:

        index = safe_sort_index(index)

    return index





def safe_sort_index(index: Index) -> Index:

    

    if index.is_monotonic_increasing:

        return index



    try:

        array_sorted = safe_sort(index)

    except TypeError:

        pass

    else:

        if isinstance(array_sorted, Index):

            return array_sorted



        array_sorted = cast(np.ndarray, array_sorted)

        if isinstance(index, MultiIndex):

            index = MultiIndex.from_tuples(array_sorted, names=index.names)

        else:

            index = Index(array_sorted, name=index.name, dtype=index.dtype)



    return index





def union_indexes(indexes, sort: bool | None = True) -> Index:

    

    if len(indexes) == 0:

        raise AssertionError("Must have at least 1 Index to union")

    if len(indexes) == 1:

        result = indexes[0]

        if isinstance(result, list):

            if not sort:

                result = Index(result)

            else:

                result = Index(sorted(result))

        return result



    indexes, kind = _sanitize_and_check(indexes)



    if kind == "special":

        result = indexes[0]



        num_dtis = 0

        num_dti_tzs = 0

        for idx in indexes:

            if isinstance(idx, DatetimeIndex):

                num_dtis += 1

                if idx.tz is not None:

                    num_dti_tzs += 1

        if num_dti_tzs not in [0, num_dtis]:

                                                                        

                                                                  

                                     

                                                     

            raise TypeError("Cannot join tz-naive with tz-aware DatetimeIndex")



        if num_dtis == len(indexes):

            sort = True

            result = indexes[0]



        elif num_dtis > 1:

                                                                            

                                                         

            sort = False



                                                 

                                                     

            indexes = [x.astype(object, copy=False) for x in indexes]

            result = indexes[0]



        for other in indexes[1:]:

            result = result.union(other, sort=None if sort else False)

        return result



    elif kind == "array":

        if not all_indexes_same(indexes):

            dtype = find_common_type([idx.dtype for idx in indexes])

            inds = [ind.astype(dtype, copy=False) for ind in indexes]

            index = inds[0].unique()

            other = inds[1].append(inds[2:])

            diff = other[index.get_indexer_for(other) == -1]

            if len(diff):

                index = index.append(diff.unique())

            if sort:

                index = index.sort_values()

        else:

            index = indexes[0]



        name = get_unanimous_names(*indexes)[0]

        if name != index.name:

            index = index.rename(name)

        return index

    elif kind == "list":

        dtypes = [idx.dtype for idx in indexes if isinstance(idx, Index)]

        if dtypes:

            dtype = find_common_type(dtypes)

        else:

            dtype = None

        all_lists = (idx.tolist() if isinstance(idx, Index) else idx for idx in indexes)

        return Index(

            lib.fast_unique_multiple_list_gen(all_lists, sort=bool(sort)),

            dtype=dtype,

        )

    else:

        raise ValueError(f"{kind=} must be 'special', 'array' or 'list'.")





def _sanitize_and_check(indexes):

    

    kinds = {type(index) for index in indexes}



    if list in kinds:

        if len(kinds) > 1:

            indexes = [

                Index(list(x)) if not isinstance(x, Index) else x for x in indexes

            ]

            kinds -= {list}

        else:

            return indexes, "list"



    if len(kinds) > 1 or Index not in kinds:

        return indexes, "special"

    else:

        return indexes, "array"





def all_indexes_same(indexes) -> bool:

    

    itr = iter(indexes)

    first = next(itr)

    return all(first.equals(index) for index in itr)





def default_index(n: int) -> RangeIndex:

    rng = range(n)

    return RangeIndex._simple_new(rng, name=None)

