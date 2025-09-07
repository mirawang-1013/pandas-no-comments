



from __future__ import annotations



from enum import Enum

from io import StringIO

from keyword import iskeyword

import token

import tokenize

from typing import TYPE_CHECKING



if TYPE_CHECKING:

    from collections.abc import (

        Hashable,

        Iterator,

    )



                                                           

BACKTICK_QUOTED_STRING = 100





def create_valid_python_identifier(name: str) -> str:

    

    if name.isidentifier() and not iskeyword(name):

        return name



                                                                           

              

    gen = (

        (c, "".join(chr(b) for b in c.encode("ascii", "backslashreplace")))

        for c in name

    )

    name = "".join(

        c_escaped.replace("\\", "_UNICODE_" if c != c_escaped else "_BACKSLASH_")

        for c, c_escaped in gen

    )



                                                                             

                                                         

                                                                               

    special_characters_replacements = {

        char: f"_{token.tok_name[tokval]}_"

        for char, tokval in (tokenize.EXACT_TOKEN_TYPES.items())

    }

    special_characters_replacements.update(

        {

            " ": "_",

            "?": "_QUESTIONMARK_",

            "!": "_EXCLAMATIONMARK_",

            "$": "_DOLLARSIGN_",

            "€": "_EUROSIGN_",

            "°": "_DEGREESIGN_",

            "'": "_SINGLEQUOTE_",

            '"': "_DOUBLEQUOTE_",

            "#": "_HASH_",

            "`": "_BACKTICK_",

        }

    )



    name = "".join([special_characters_replacements.get(char, char) for char in name])

    name = f"BACKTICK_QUOTED_STRING_{name}"



    if not name.isidentifier():

        raise SyntaxError(f"Could not convert '{name}' to a valid Python identifier.")



    return name





def clean_backtick_quoted_toks(tok: tuple[int, str]) -> tuple[int, str]:

    

    toknum, tokval = tok

    if toknum == BACKTICK_QUOTED_STRING:

        return tokenize.NAME, create_valid_python_identifier(tokval)

    return toknum, tokval





def clean_column_name(name: Hashable) -> Hashable:

    

    try:

                          

        name = name.replace("`", "``") if isinstance(name, str) else name



        tokenized = tokenize_string(f"`{name}`")

        tokval = next(tokenized)[1]

        return create_valid_python_identifier(tokval)

    except SyntaxError:

        return name





class ParseState(Enum):

    DEFAULT = 0

    IN_BACKTICK = 1

    IN_SINGLE_QUOTE = 2

    IN_DOUBLE_QUOTE = 3





def _split_by_backtick(s: str) -> list[tuple[bool, str]]:

    

    substrings = []

    substr: list[str] = []                                                         

    i = 0

    parse_state = ParseState.DEFAULT

    while i < len(s):

        char = s[i]



        match char:

            case "`":

                                                   

                if parse_state == ParseState.DEFAULT:

                    if substr:

                        substrings.append((False, "".join(substr)))



                    substr = [char]

                    i += 1

                    parse_state = ParseState.IN_BACKTICK

                    continue



                elif parse_state == ParseState.IN_BACKTICK:

                                                                      

                    next_char = s[i + 1] if (i != len(s) - 1) else None

                    if next_char == "`":

                        substr.append(char)

                        substr.append(next_char)

                        i += 2

                        continue



                                                       

                    else:

                        substr.append(char)

                        substrings.append((True, "".join(substr)))



                        substr = []

                        i += 1

                        parse_state = ParseState.DEFAULT

                        continue

            case "'":

                                                 

                if parse_state == ParseState.DEFAULT:

                    parse_state = ParseState.IN_SINGLE_QUOTE

                                               

                elif (parse_state == ParseState.IN_SINGLE_QUOTE) and (s[i - 1] != "\\"):

                    parse_state = ParseState.DEFAULT

            case '"':

                                                 

                if parse_state == ParseState.DEFAULT:

                    parse_state = ParseState.IN_DOUBLE_QUOTE

                                               

                elif (parse_state == ParseState.IN_DOUBLE_QUOTE) and (s[i - 1] != "\\"):

                    parse_state = ParseState.DEFAULT

        substr.append(char)

        i += 1



    if substr:

        substrings.append((False, "".join(substr)))



    return substrings





def tokenize_string(source: str) -> Iterator[tuple[int, str]]:

    

              

                                            

    source = "".join(

        (

            create_valid_python_identifier(substring[1:-1])

            if is_backtick_quoted

            else substring

        )

        for is_backtick_quoted, substring in _split_by_backtick(source)

    )



    line_reader = StringIO(source).readline

    token_generator = tokenize.generate_tokens(line_reader)



    for toknum, tokval, _, _, _ in token_generator:

        yield toknum, tokval

