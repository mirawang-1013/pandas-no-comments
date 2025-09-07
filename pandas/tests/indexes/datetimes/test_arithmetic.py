                                                                       

                                                            

                                      



from pandas import (

    Timedelta,

    TimedeltaIndex,

    Timestamp,

    date_range,

    offsets,

    timedelta_range,

)

import pandas._testing as tm





class TestDatetimeIndexArithmetic:

    def test_add_timedelta_preserves_freq(self):

                                                                      

                                                          

        tz = "Canada/Eastern"

        dti = date_range(

            start=Timestamp("2019-03-26 00:00:00-0400", tz=tz),

            end=Timestamp("2020-10-17 00:00:00-0400", tz=tz),

            freq="12h",

        )

        result = dti + Timedelta(days=1)

        assert result.freq == dti.freq



    def test_sub_datetime_preserves_freq(self, tz_naive_fixture):

                  

                                                                         

                                                                     

                              

        dti = date_range(

            "2016-01-01", periods=12, tz=tz_naive_fixture, freq=offsets.Hour(24)

        )



        res = dti - dti[0]

        expected = timedelta_range("0 Days", "11 Days", freq=offsets.Hour(24))

        tm.assert_index_equal(res, expected)

        assert res.freq == expected.freq



    def test_sub_datetime_preserves_freq_across_dst(self):

                  

        ts = Timestamp("2016-03-11", tz="US/Pacific")

        dti = date_range(ts, periods=4)



        res = dti - dti[0]

        expected = TimedeltaIndex(

            [

                Timedelta(days=0),

                Timedelta(days=1),

                Timedelta(days=2),

                Timedelta(days=2, hours=23),

            ]

        )

        tm.assert_index_equal(res, expected)

        assert res.freq == expected.freq



    def test_add_dti_day(self):

                  

        dti = date_range("2020-03-28", periods=4, freq="D", tz="Europe/Berlin")

        result = (dti + dti.freq)[:-1]

        expected = dti[1:]

        tm.assert_index_equal(result, expected)

