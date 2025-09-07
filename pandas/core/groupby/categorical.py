from __future__ import annotations



import numpy as np



from pandas.core.algorithms import unique1d

from pandas.core.arrays.categorical import (

    Categorical,

    CategoricalDtype,

    recode_for_categories,

)





def recode_for_groupby(c: Categorical, sort: bool, observed: bool) -> Categorical:

    

                                        

    if observed:

                                                        

                                                 



        take_codes = unique1d(c.codes[c.codes != -1])                                 



        if sort:

            take_codes = np.sort(take_codes)



                                            

        categories = c.categories.take(take_codes)

        codes = recode_for_categories(c.codes, c.categories, categories, copy=False)



                                                          

                        

        dtype = CategoricalDtype(categories, ordered=c.ordered)

        return Categorical._simple_new(codes, dtype=dtype)



                                                           

    if sort:

        return c



                                                                      



                                                                                

                                                       

    unique_notnan_codes = unique1d(c.codes[c.codes != -1])                                 

    if sort:

        unique_notnan_codes = np.sort(unique_notnan_codes)

    if (num_cat := len(c.categories)) > len(unique_notnan_codes):

                                                                                    

        missing_codes = np.setdiff1d(

            np.arange(num_cat), unique_notnan_codes, assume_unique=True

        )

        take_codes = np.concatenate((unique_notnan_codes, missing_codes))

    else:

        take_codes = unique_notnan_codes



    return Categorical(c, c.categories.take(take_codes))

