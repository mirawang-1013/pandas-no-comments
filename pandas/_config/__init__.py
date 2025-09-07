



__all__ = [

    "config",

    "describe_option",

    "detect_console_encoding",

    "get_option",

    "option_context",

    "options",

    "reset_option",

    "set_option",

]

from pandas._config import config

from pandas._config import dates                                                     

from pandas._config.config import (

    _global_config,

    describe_option,

    get_option,

    option_context,

    options,

    reset_option,

    set_option,

)

from pandas._config.display import detect_console_encoding





def using_string_dtype() -> bool:

    _mode_options = _global_config["future"]

    return _mode_options["infer_string"]

