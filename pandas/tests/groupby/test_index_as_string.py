import numpy as np

import pytest



import pandas as pd

import pandas._testing as tm





@pytest.mark.parametrize(

    "key_strs,groupers",

    [

        ("inner", pd.Grouper(level="inner")),              

        (["inner"], [pd.Grouper(level="inner")]),                      

        (["B", "inner"], ["B", pd.Grouper(level="inner")]),                    

        (["inner", "B"], [pd.Grouper(level="inner"), "B"]),                    

    ],

)

@pytest.mark.parametrize("levels", [["inner"], ["inner", "outer"]])

def test_grouper_index_level_as_string(levels, key_strs, groupers):

    frame = pd.DataFrame(

        {

            "outer": ["a", "a", "a", "b", "b", "b"],

            "inner": [1, 2, 3, 1, 2, 3],

            "A": np.arange(6),

            "B": ["one", "one", "two", "two", "one", "one"],

        }

    )

    frame = frame.set_index(levels)

    if "B" not in key_strs or "outer" in frame.columns:

        result = frame.groupby(key_strs).mean(numeric_only=True)

        expected = frame.groupby(groupers).mean(numeric_only=True)

    else:

        result = frame.groupby(key_strs).mean()

        expected = frame.groupby(groupers).mean()

    tm.assert_frame_equal(result, expected)





@pytest.mark.parametrize(

    "levels",

    [

        "inner",

        "outer",

        "B",

        ["inner"],

        ["outer"],

        ["B"],

        ["inner", "outer"],

        ["outer", "inner"],

        ["inner", "outer", "B"],

        ["B", "outer", "inner"],

    ],

)

def test_grouper_index_level_as_string_series(levels):

                             

    df = pd.DataFrame(

        {

            "outer": ["a", "a", "a", "b", "b", "b"],

            "inner": [1, 2, 3, 1, 2, 3],

            "A": np.arange(6),

            "B": ["one", "one", "two", "two", "one", "one"],

        }

    )

    series = df.set_index(["outer", "inner", "B"])["A"]

    if isinstance(levels, list):

        groupers = [pd.Grouper(level=lv) for lv in levels]

    else:

        groupers = pd.Grouper(level=levels)



    expected = series.groupby(groupers).mean()



                              

    result = series.groupby(levels).mean()

    tm.assert_series_equal(result, expected)

