



import zoneinfo



from hypothesis import (

    assume,

    given,

)

import pytest



from pandas.compat import WASM



import pandas as pd

from pandas._testing._hypothesis import (

    DATETIME_JAN_1_1900_OPTIONAL_TZ,

    YQM_OFFSET,

)



                                                                  

                                 





@pytest.mark.arm_slow

@given(DATETIME_JAN_1_1900_OPTIONAL_TZ, YQM_OFFSET)

def test_on_offset_implementations(dt, offset):

    assume(not offset.normalize)

                                         

    assume(

        not (

            WASM

            and isinstance(dt.tzinfo, zoneinfo.ZoneInfo)

            and dt.tzinfo.key == "Indian/Cocos"

            and isinstance(offset, pd.offsets.MonthBegin)

        )

    )

                                                                         

                                  

                                    

    try:

        compare = (dt + offset) - offset

    except ValueError:

                                                                               

                                                                   

                                          

                                                                                

                                 

        assume(False)



    assert offset.is_on_offset(dt) == (compare == dt)





@given(YQM_OFFSET)

def test_shift_across_dst(offset):

                                                                 

                                                                   

    assume(not offset.normalize)



                                                             

    dti = pd.date_range(

        start="2017-10-30 12:00:00", end="2017-11-06", freq="D", tz="US/Eastern"

    )

    assert (dti.hour == 12).all()                             



    res = dti + offset

    assert (res.hour == 12).all()

