



from __future__ import annotations



import abc

import ctypes



from pandas._config.config import OptionError



from pandas._libs.tslibs import (

    IncompatibleFrequency,

    OutOfBoundsDatetime,

    OutOfBoundsTimedelta,

)



from pandas.util.version import InvalidVersion





class IntCastingNaNError(ValueError):

    





class NullFrequencyError(ValueError):

    





class PerformanceWarning(Warning):

    





class PandasChangeWarning(Warning):

    



    @classmethod

    @abc.abstractmethod

    def version(cls) -> str:

        





class PandasPendingDeprecationWarning(PandasChangeWarning, PendingDeprecationWarning):

    





class PandasDeprecationWarning(PandasChangeWarning, DeprecationWarning):

    





class PandasFutureWarning(PandasChangeWarning, FutureWarning):

    





class Pandas4Warning(PandasDeprecationWarning):

    



    @classmethod

    def version(cls) -> str:

        

        return "4.0"





class Pandas5Warning(PandasPendingDeprecationWarning):

    



    @classmethod

    def version(cls) -> str:

        

        return "5.0"





_CurrentDeprecationWarning = Pandas4Warning





class UnsupportedFunctionCall(ValueError):

    





class UnsortedIndexError(KeyError):

    





class ParserError(ValueError):

    





class DtypeWarning(Warning):

    





class EmptyDataError(ValueError):

    





class ParserWarning(Warning):

    





class MergeError(ValueError):

    





class AbstractMethodError(NotImplementedError):

    



    def __init__(self, class_instance, methodtype: str = "method") -> None:

        types = {"method", "classmethod", "staticmethod", "property"}

        if methodtype not in types:

            raise ValueError(

                f"methodtype must be one of {types}, got {methodtype} instead."

            )

        self.methodtype = methodtype

        self.class_instance = class_instance



    def __str__(self) -> str:

        if self.methodtype == "classmethod":

            name = self.class_instance.__name__

        else:

            name = type(self.class_instance).__name__

        return f"This {self.methodtype} must be defined in the concrete class {name}"





class NumbaUtilError(Exception):

    





class DuplicateLabelError(ValueError):

    





class InvalidIndexError(Exception):

    





class DataError(Exception):

    





class SpecificationError(Exception):

    





class ChainedAssignmentError(Warning):

    





class NumExprClobberingError(NameError):

    





class UndefinedVariableError(NameError):

    



    def __init__(self, name: str, is_local: bool | None = None) -> None:

        base_msg = f"{name!r} is not defined"

        if is_local:

            msg = f"local variable {base_msg}"

        else:

            msg = f"name {base_msg}"

        super().__init__(msg)





class IndexingError(Exception):

    





class PyperclipException(RuntimeError):

    





class PyperclipWindowsException(PyperclipException):

    



    def __init__(self, message: str) -> None:

                                                                         

        message += f" ({ctypes.WinError()})"                              

        super().__init__(message)





class CSSWarning(UserWarning):

    





class PossibleDataLossError(Exception):

    





class ClosedFileError(Exception):

    





class IncompatibilityWarning(Warning):

    





class AttributeConflictWarning(Warning):

    





class DatabaseError(OSError):

    





class PossiblePrecisionLoss(Warning):

    





class ValueLabelTypeMismatch(Warning):

    





class InvalidColumnName(Warning):

    





class CategoricalConversionWarning(Warning):

    





class LossySetitemError(Exception):

    





class NoBufferPresent(Exception):

    





class InvalidComparison(Exception):

    





__all__ = [

    "AbstractMethodError",

    "AttributeConflictWarning",

    "CSSWarning",

    "CategoricalConversionWarning",

    "ChainedAssignmentError",

    "ClosedFileError",

    "DataError",

    "DatabaseError",

    "DtypeWarning",

    "DuplicateLabelError",

    "EmptyDataError",

    "IncompatibilityWarning",

    "IncompatibleFrequency",

    "IndexingError",

    "IntCastingNaNError",

    "InvalidColumnName",

    "InvalidComparison",

    "InvalidIndexError",

    "InvalidVersion",

    "LossySetitemError",

    "MergeError",

    "NoBufferPresent",

    "NullFrequencyError",

    "NumExprClobberingError",

    "NumbaUtilError",

    "OptionError",

    "OutOfBoundsDatetime",

    "OutOfBoundsTimedelta",

    "Pandas4Warning",

    "Pandas5Warning",

    "PandasChangeWarning",

    "PandasDeprecationWarning",

    "PandasFutureWarning",

    "PandasPendingDeprecationWarning",

    "ParserError",

    "ParserWarning",

    "PerformanceWarning",

    "PossibleDataLossError",

    "PossiblePrecisionLoss",

    "PyperclipException",

    "PyperclipWindowsException",

    "SpecificationError",

    "UndefinedVariableError",

    "UnsortedIndexError",

    "UnsupportedFunctionCall",

    "ValueLabelTypeMismatch",

]

