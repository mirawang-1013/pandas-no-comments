from __future__ import annotations



from contextlib import contextmanager

import os

from pathlib import Path

import sys

import tempfile

from typing import (

    IO,

    TYPE_CHECKING,

    Any,

)

import uuid



from pandas.compat import PYPY

from pandas.errors import ChainedAssignmentError



from pandas.io.common import get_handle



if TYPE_CHECKING:

    from collections.abc import Generator



    from pandas._typing import (

        BaseBuffer,

        CompressionOptions,

        FilePath,

    )





@contextmanager

def decompress_file(

    path: FilePath | BaseBuffer, compression: CompressionOptions

) -> Generator[IO[bytes]]:

    

    with get_handle(path, "rb", compression=compression, is_text=False) as handle:

        yield handle.handle





@contextmanager

def set_timezone(tz: str) -> Generator[None]:

    

    import time



    def setTZ(tz) -> None:

        if hasattr(time, "tzset"):

            if tz is None:

                try:

                    del os.environ["TZ"]

                except KeyError:

                    pass

            else:

                os.environ["TZ"] = tz

                                                                   

                if sys.platform != "win32":

                    time.tzset()



    orig_tz = os.environ.get("TZ")

    setTZ(tz)

    try:

        yield

    finally:

        setTZ(orig_tz)





@contextmanager

def ensure_clean(filename=None) -> Generator[Any]:

    

    folder = Path(tempfile.gettempdir())



    if filename is None:

        filename = ""

    filename = str(uuid.uuid4()) + filename

    path = folder / filename



    path.touch()



    handle_or_str = str(path)



    try:

        yield handle_or_str

    finally:

        if path.is_file():

            path.unlink()





@contextmanager

def with_csv_dialect(name: str, **kwargs) -> Generator[None]:

    

    import csv



    _BUILTIN_DIALECTS = {"excel", "excel-tab", "unix"}



    if name in _BUILTIN_DIALECTS:

        raise ValueError("Cannot override builtin dialect.")



    csv.register_dialect(name, **kwargs)

    try:

        yield

    finally:

        csv.unregister_dialect(name)





def raises_chained_assignment_error(extra_warnings=(), extra_match=()):

    from pandas._testing import assert_produces_warning



    if PYPY:

        if not extra_warnings:

            from contextlib import nullcontext



            return nullcontext()

        else:

            return assert_produces_warning(

                extra_warnings,

                match=extra_match,

            )

    else:

        warning = ChainedAssignmentError

        match = (

            "A value is trying to be set on a copy of a DataFrame or Series "

            "through chained assignment"

        )

        if extra_warnings:

            warning = (warning, *extra_warnings)                            

        return assert_produces_warning(

            warning,

            match=(match, *extra_match),

        )

