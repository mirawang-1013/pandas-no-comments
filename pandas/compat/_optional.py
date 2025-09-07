from __future__ import annotations



import importlib

import sys

from typing import (

    TYPE_CHECKING,

    Literal,

    overload,

)

import warnings



from pandas.util._exceptions import find_stack_level



from pandas.util.version import Version



if TYPE_CHECKING:

    import types



                                                        

                                                            



VERSIONS = {

    "adbc-driver-postgresql": "1.2.0",

    "adbc-driver-sqlite": "1.2.0",

    "bs4": "4.12.3",

    "bottleneck": "1.3.6",

    "fastparquet": "2024.2.0",

    "fsspec": "2023.12.2",

    "html5lib": "1.1",

    "hypothesis": "6.84.0",

    "gcsfs": "2023.12.2",

    "jinja2": "3.1.3",

    "lxml.etree": "4.9.2",

    "matplotlib": "3.8.3",

    "numba": "0.59.0",

    "numexpr": "2.9.0",

    "odfpy": "1.4.1",

    "openpyxl": "3.1.2",

    "psycopg2": "2.9.9",                         

    "pymysql": "1.1.0",

    "pyarrow": "12.0.1",

    "pyiceberg": "0.7.1",

    "pyreadstat": "1.2.6",

    "pytest": "7.3.2",

    "python-calamine": "0.1.7",

    "pytz": "2023.4",

    "pyxlsb": "1.0.10",

    "s3fs": "2023.12.2",

    "scipy": "1.12.0",

    "sqlalchemy": "2.0.0",

    "tables": "3.8.0",

    "tabulate": "0.9.0",

    "xarray": "2024.1.1",

    "xlrd": "2.0.1",

    "xlsxwriter": "3.2.0",

    "zstandard": "0.22.0",

    "qtpy": "2.3.0",

    "pyqt5": "5.15.9",

}



                                                                         

                                



INSTALL_MAPPING = {

    "bs4": "beautifulsoup4",

    "bottleneck": "Bottleneck",

    "jinja2": "Jinja2",

    "lxml.etree": "lxml",

    "odf": "odfpy",

    "python_calamine": "python-calamine",

    "sqlalchemy": "SQLAlchemy",

    "tables": "pytables",

}





def get_version(module: types.ModuleType) -> str:

    version = getattr(module, "__version__", None)



    if version is None:

        raise ImportError(f"Can't determine version for {module.__name__}")

    if module.__name__ == "psycopg2":

                                                                   

        version = version.split()[0]

    return version





@overload

def import_optional_dependency(

    name: str,

    extra: str = ...,

    min_version: str | None = ...,

    *,

    errors: Literal["raise"] = ...,

) -> types.ModuleType: ...





@overload

def import_optional_dependency(

    name: str,

    extra: str = ...,

    min_version: str | None = ...,

    *,

    errors: Literal["warn", "ignore"],

) -> types.ModuleType | None: ...





def import_optional_dependency(

    name: str,

    extra: str = "",

    min_version: str | None = None,

    *,

    errors: Literal["raise", "warn", "ignore"] = "raise",

) -> types.ModuleType | None:

    

    assert errors in {"warn", "raise", "ignore"}



    package_name = INSTALL_MAPPING.get(name)

    install_name = package_name if package_name is not None else name



    msg = (

        f"`Import {install_name}` failed. {extra} "

        f"Use pip or conda to install the {install_name} package."

    )

    try:

        module = importlib.import_module(name)

    except ImportError as err:

        if errors == "raise":

            raise ImportError(msg) from err

        return None



                                                                                  

    parent = name.split(".")[0]

    if parent != name:

        install_name = parent

        module_to_get = sys.modules[install_name]

    else:

        module_to_get = module

    minimum_version = min_version if min_version is not None else VERSIONS.get(parent)

    if minimum_version:

        version = get_version(module_to_get)

        if version and Version(version) < Version(minimum_version):

            msg = (

                f"Pandas requires version '{minimum_version}' or newer of '{parent}' "

                f"(version '{version}' currently installed)."

            )

            if errors == "warn":

                warnings.warn(

                    msg,

                    UserWarning,

                    stacklevel=find_stack_level(),

                )

                return None

            elif errors == "raise":

                raise ImportError(msg)

            else:

                return None



    return module

