import numpy as np



from pandas._typing import ArrayLike



from pandas import (

    DataFrame,

    Index,

)

from pandas.core.internals.api import _make_block

from pandas.core.internals.managers import BlockManager as _BlockManager





def create_dataframe_from_blocks(

    blocks: list[tuple[ArrayLike, np.ndarray]], index: Index, columns: Index

) -> DataFrame:

    

    block_objs = [_make_block(*block) for block in blocks]

    axes = [columns, index]

    mgr = _BlockManager(block_objs, axes)

    return DataFrame._from_mgr(mgr, mgr.axes)

