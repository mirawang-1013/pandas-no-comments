import pytest



from pandas import (

    offsets,

    period_range,

)

import pandas._testing as tm





class TestFreq:

    def test_freq_setter_deprecated(self):

                  

        idx = period_range("2018Q1", periods=4, freq="Q")



                               

        with tm.assert_produces_warning(None):

            idx.freq



                            

        msg = "property 'freq' of 'PeriodArray' object has no setter"

        with pytest.raises(AttributeError, match=msg):

            idx.freq = offsets.Day()

