from __future__ import annotations



import gzip

import io

import pathlib

import tarfile

from typing import (

    TYPE_CHECKING,

    Any,

)

import uuid

import zipfile



from pandas.compat._optional import import_optional_dependency



import pandas as pd

from pandas._testing.contexts import ensure_clean



if TYPE_CHECKING:

    from collections.abc import Callable



    from pandas._typing import (

        FilePath,

        ReadPickleBuffer,

    )



    from pandas import (

        DataFrame,

        Series,

    )



                                                                    

         





def round_trip_pickle(

    obj: Any, path: FilePath | ReadPickleBuffer | None = None

) -> DataFrame | Series:

    

    _path = path

    if _path is None:

        _path = f"__{uuid.uuid4()}__.pickle"

    with ensure_clean(_path) as temp_path:

        pd.to_pickle(obj, temp_path)

        return pd.read_pickle(temp_path)





def round_trip_pathlib(writer, reader, path: str | None = None):

    

    Path = pathlib.Path

    if path is None:

        path = "___pathlib___"

    with ensure_clean(path) as path:

        writer(Path(path))                          

        obj = reader(Path(path))                          

    return obj





def write_to_compressed(compression, path, data, dest: str = "test") -> None:

    

    args: tuple[Any, ...] = (data,)

    mode = "wb"

    method = "write"

    compress_method: Callable



    if compression == "zip":

        compress_method = zipfile.ZipFile

        mode = "w"

        args = (dest, data)

        method = "writestr"

    elif compression == "tar":

        compress_method = tarfile.TarFile

        mode = "w"

        file = tarfile.TarInfo(name=dest)

        bytes = io.BytesIO(data)

        file.size = len(data)

        args = (file, bytes)

        method = "addfile"

    elif compression == "gzip":

        compress_method = gzip.GzipFile

    elif compression == "bz2":

        import bz2



        compress_method = bz2.BZ2File

    elif compression == "zstd":

        compress_method = import_optional_dependency("zstandard").open

    elif compression == "xz":

        import lzma



        compress_method = lzma.LZMAFile

    else:

        raise ValueError(f"Unrecognized compression type: {compression}")



    with compress_method(path, mode=mode) as f:

        getattr(f, method)(*args)

