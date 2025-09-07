def get_groupby_method_args(name, obj):

    

    if name in ("nth", "take"):

        return (0,)

    if name == "quantile":

        return (0.5,)

    if name == "corrwith":

        return (obj,)

    return ()

