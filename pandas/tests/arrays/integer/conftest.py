import pytest



import pandas as pd

from pandas.core.arrays.integer import (

    Int8Dtype,

    Int16Dtype,

    Int32Dtype,

    Int64Dtype,

    UInt8Dtype,

    UInt16Dtype,

    UInt32Dtype,

    UInt64Dtype,

)





@pytest.fixture(

    params=[

        Int8Dtype,

        Int16Dtype,

        Int32Dtype,

        Int64Dtype,

        UInt8Dtype,

        UInt16Dtype,

        UInt32Dtype,

        UInt64Dtype,

    ]

)

def dtype(request):

    

    return request.param()





@pytest.fixture

def data(dtype):

    

    return pd.array(

        list(range(8)) + [pd.NA] + list(range(10, 98)) + [pd.NA] + [99, 100],

        dtype=dtype,

    )





@pytest.fixture

def data_missing(dtype):

    

    return pd.array([pd.NA, 1], dtype=dtype)





@pytest.fixture(params=["data", "data_missing"])

def all_data(request, data, data_missing):

    

    if request.param == "data":

        return data

    elif request.param == "data_missing":

        return data_missing

