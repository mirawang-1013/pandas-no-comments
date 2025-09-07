



from pandas.tests.extension.base.accumulate import BaseAccumulateTests

from pandas.tests.extension.base.casting import BaseCastingTests

from pandas.tests.extension.base.constructors import BaseConstructorsTests

from pandas.tests.extension.base.dim2 import (              

    Dim2CompatTests,

    NDArrayBacked2DTests,

)

from pandas.tests.extension.base.dtype import BaseDtypeTests

from pandas.tests.extension.base.getitem import BaseGetitemTests

from pandas.tests.extension.base.groupby import BaseGroupbyTests

from pandas.tests.extension.base.index import BaseIndexTests

from pandas.tests.extension.base.interface import BaseInterfaceTests

from pandas.tests.extension.base.io import BaseParsingTests

from pandas.tests.extension.base.methods import BaseMethodsTests

from pandas.tests.extension.base.missing import BaseMissingTests

from pandas.tests.extension.base.ops import (              

    BaseArithmeticOpsTests,

    BaseComparisonOpsTests,

    BaseOpsUtil,

    BaseUnaryOpsTests,

)

from pandas.tests.extension.base.printing import BasePrintingTests

from pandas.tests.extension.base.reduce import BaseReduceTests

from pandas.tests.extension.base.reshaping import BaseReshapingTests

from pandas.tests.extension.base.setitem import BaseSetitemTests





                                                                             

                     

                                                              

class ExtensionTests(

    BaseAccumulateTests,

    BaseCastingTests,

    BaseConstructorsTests,

    BaseDtypeTests,

    BaseGetitemTests,

    BaseGroupbyTests,

    BaseIndexTests,

    BaseInterfaceTests,

    BaseParsingTests,

    BaseMethodsTests,

    BaseMissingTests,

    BaseArithmeticOpsTests,

    BaseComparisonOpsTests,

    BaseUnaryOpsTests,

    BasePrintingTests,

    BaseReduceTests,

    BaseReshapingTests,

    BaseSetitemTests,

    Dim2CompatTests,

):

    pass

