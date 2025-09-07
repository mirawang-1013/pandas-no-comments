



from io import StringIO



import pytest



from pandas import DataFrame

import pandas._testing as tm



pytestmark = pytest.mark.filterwarnings(

    "ignore:Passing a BlockManager to DataFrame:DeprecationWarning"

)



xfail_pyarrow = pytest.mark.usefixtures("pyarrow_xfail")





@xfail_pyarrow                                                 

@pytest.mark.parametrize("na_filter", [True, False])

def test_inf_parsing(all_parsers, na_filter):

    parser = all_parsers

    data = """\
,A
a,inf
b,-inf
c,+Inf
d,-Inf
e,INF
f,-INF
g,+INf
h,-INf
i,inF
j,-inF"""

    expected = DataFrame(

        {"A": [float("inf"), float("-inf")] * 5},

        index=["a", "b", "c", "d", "e", "f", "g", "h", "i", "j"],

    )

    result = parser.read_csv(StringIO(data), index_col=0, na_filter=na_filter)

    tm.assert_frame_equal(result, expected)





@xfail_pyarrow                                                 

@pytest.mark.parametrize("na_filter", [True, False])

def test_infinity_parsing(all_parsers, na_filter):

    parser = all_parsers

    data = """\
,A
a,Infinity
b,-Infinity
c,+Infinity
"""

    expected = DataFrame(

        {"A": [float("infinity"), float("-infinity"), float("+infinity")]},

        index=["a", "b", "c"],

    )

    result = parser.read_csv(StringIO(data), index_col=0, na_filter=na_filter)

    tm.assert_frame_equal(result, expected)

