import pytest



                                

downsample_methods = [

    "min",

    "max",

    "first",

    "last",

    "sum",

    "mean",

    "sem",

    "median",

    "prod",

    "var",

    "std",

    "ohlc",

    "quantile",

]

upsample_methods = ["count", "size"]

series_methods = ["nunique"]

resample_methods = downsample_methods + upsample_methods + series_methods





@pytest.fixture(params=downsample_methods)

def downsample_method(request):

    

    return request.param





@pytest.fixture(params=resample_methods)

def resample_method(request):

    

    return request.param

