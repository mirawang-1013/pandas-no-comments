from __future__ import annotations



import importlib

from typing import (

    TYPE_CHECKING,

    Literal,

)



from pandas._config import get_option



from pandas.util._decorators import (

    Appender,

    Substitution,

)



from pandas.core.dtypes.common import (

    is_integer,

    is_list_like,

)

from pandas.core.dtypes.generic import (

    ABCDataFrame,

    ABCSeries,

)



from pandas.core.base import PandasObject



if TYPE_CHECKING:

    from collections.abc import (

        Callable,

        Hashable,

        Sequence,

    )

    import types



    from matplotlib.axes import Axes

    import numpy as np



    from pandas._typing import IndexLabel



    from pandas import (

        DataFrame,

        Index,

        Series,

    )

    from pandas.core.groupby.generic import DataFrameGroupBy





def holds_integer(column: Index) -> bool:

    return column.dtype.kind in "iu"





def hist_series(

    self: Series,

    by=None,

    ax=None,

    grid: bool = True,

    xlabelsize: int | None = None,

    xrot: float | None = None,

    ylabelsize: int | None = None,

    yrot: float | None = None,

    figsize: tuple[int, int] | None = None,

    bins: int | Sequence[int] = 10,

    backend: str | None = None,

    legend: bool = False,

    **kwargs,

):

    

    plot_backend = _get_plot_backend(backend)

    return plot_backend.hist_series(

        self,

        by=by,

        ax=ax,

        grid=grid,

        xlabelsize=xlabelsize,

        xrot=xrot,

        ylabelsize=ylabelsize,

        yrot=yrot,

        figsize=figsize,

        bins=bins,

        legend=legend,

        **kwargs,

    )





def hist_frame(

    data: DataFrame,

    column: IndexLabel | None = None,

    by=None,

    grid: bool = True,

    xlabelsize: int | None = None,

    xrot: float | None = None,

    ylabelsize: int | None = None,

    yrot: float | None = None,

    ax=None,

    sharex: bool = False,

    sharey: bool = False,

    figsize: tuple[int, int] | None = None,

    layout: tuple[int, int] | None = None,

    bins: int | Sequence[int] = 10,

    backend: str | None = None,

    legend: bool = False,

    **kwargs,

):

    

    plot_backend = _get_plot_backend(backend)

    return plot_backend.hist_frame(

        data,

        column=column,

        by=by,

        grid=grid,

        xlabelsize=xlabelsize,

        xrot=xrot,

        ylabelsize=ylabelsize,

        yrot=yrot,

        ax=ax,

        sharex=sharex,

        sharey=sharey,

        figsize=figsize,

        layout=layout,

        legend=legend,

        bins=bins,

        **kwargs,

    )





_boxplot_doc = """
Make a box plot from DataFrame columns.

Make a box-and-whisker plot from DataFrame columns, optionally grouped
by some other columns. A box plot is a method for graphically depicting
groups of numerical data through their quartiles.
The box extends from the Q1 to Q3 quartile values of the data,
with a line at the median (Q2). The whiskers extend from the edges
of box to show the range of the data. By default, they extend no more than
`1.5 * IQR (IQR = Q3 - Q1)` from the edges of the box, ending at the farthest
data point within that interval. Outliers are plotted as separate dots.

For further details see
Wikipedia's entry for `boxplot <https://en.wikipedia.org/wiki/Box_plot>`_.

Parameters
----------
%(data)s\
column : str or list of str, optional
    Column name or list of names, or vector.
    Can be any valid input to :meth:`pandas.DataFrame.groupby`.
by : str or array-like, optional
    Column in the DataFrame to :meth:`pandas.DataFrame.groupby`.
    One box-plot will be done per value of columns in `by`.
ax : object of class matplotlib.axes.Axes, optional
    The matplotlib axes to be used by boxplot.
fontsize : float or str
    Tick label font size in points or as a string (e.g., `large`).
rot : float, default 0
    The rotation angle of labels (in degrees)
    with respect to the screen coordinate system.
grid : bool, default True
    Setting this to True will show the grid.
figsize : A tuple (width, height) in inches
    The size of the figure to create in matplotlib.
layout : tuple (rows, columns), optional
    For example, (3, 5) will display the subplots
    using 3 rows and 5 columns, starting from the top-left.
return_type : {'axes', 'dict', 'both'} or None, default 'axes'
    The kind of object to return. The default is ``axes``.

    * 'axes' returns the matplotlib axes the boxplot is drawn on.
    * 'dict' returns a dictionary whose values are the matplotlib
      Lines of the boxplot.
    * 'both' returns a namedtuple with the axes and dict.
    * when grouping with ``by``, a Series mapping columns to
      ``return_type`` is returned.

      If ``return_type`` is `None`, a NumPy array
      of axes with the same shape as ``layout`` is returned.
%(backend)s\

**kwargs
    All other plotting keyword arguments to be passed to
    :func:`matplotlib.pyplot.boxplot`.

Returns
-------
result
    See Notes.

See Also
--------
Series.plot.hist: Make a histogram.
matplotlib.pyplot.boxplot : Matplotlib equivalent plot.

Notes
-----
The return type depends on the `return_type` parameter:

* 'axes' : object of class matplotlib.axes.Axes
* 'dict' : dict of matplotlib.lines.Line2D objects
* 'both' : a namedtuple with structure (ax, lines)

For data grouped with ``by``, return a Series of the above or a numpy
array:

* :class:`~pandas.Series`
* :class:`~numpy.array` (for ``return_type = None``)

Use ``return_type='dict'`` when you want to tweak the appearance
of the lines after plotting. In this case a dict containing the Lines
making up the boxes, caps, fliers, medians, and whiskers is returned.

Examples
--------

Boxplots can be created for every column in the dataframe
by ``df.boxplot()`` or indicating the columns to be used:

.. plot::
    :context: close-figs

    >>> np.random.seed(1234)
    >>> df = pd.DataFrame(np.random.randn(10, 4),
    ...                   columns=['Col1', 'Col2', 'Col3', 'Col4'])
    >>> boxplot = df.boxplot(column=['Col1', 'Col2', 'Col3'])  # doctest: +SKIP

Boxplots of variables distributions grouped by the values of a third
variable can be created using the option ``by``. For instance:

.. plot::
    :context: close-figs

    >>> df = pd.DataFrame(np.random.randn(10, 2),
    ...                   columns=['Col1', 'Col2'])
    >>> df['X'] = pd.Series(['A', 'A', 'A', 'A', 'A',
    ...                      'B', 'B', 'B', 'B', 'B'])
    >>> boxplot = df.boxplot(by='X')

A list of strings (i.e. ``['X', 'Y']``) can be passed to boxplot
in order to group the data by combination of the variables in the x-axis:

.. plot::
    :context: close-figs

    >>> df = pd.DataFrame(np.random.randn(10, 3),
    ...                   columns=['Col1', 'Col2', 'Col3'])
    >>> df['X'] = pd.Series(['A', 'A', 'A', 'A', 'A',
    ...                      'B', 'B', 'B', 'B', 'B'])
    >>> df['Y'] = pd.Series(['A', 'B', 'A', 'B', 'A',
    ...                      'B', 'A', 'B', 'A', 'B'])
    >>> boxplot = df.boxplot(column=['Col1', 'Col2'], by=['X', 'Y'])

The layout of boxplot can be adjusted giving a tuple to ``layout``:

.. plot::
    :context: close-figs

    >>> boxplot = df.boxplot(column=['Col1', 'Col2'], by='X',
    ...                      layout=(2, 1))

Additional formatting can be done to the boxplot, like suppressing the grid
(``grid=False``), rotating the labels in the x-axis (i.e. ``rot=45``)
or changing the fontsize (i.e. ``fontsize=15``):

.. plot::
    :context: close-figs

    >>> boxplot = df.boxplot(grid=False, rot=45, fontsize=15)  # doctest: +SKIP

The parameter ``return_type`` can be used to select the type of element
returned by `boxplot`.  When ``return_type='axes'`` is selected,
the matplotlib axes on which the boxplot is drawn are returned:

    >>> boxplot = df.boxplot(column=['Col1', 'Col2'], return_type='axes')
    >>> type(boxplot)
    <class 'matplotlib.axes._axes.Axes'>

When grouping with ``by``, a Series mapping columns to ``return_type``
is returned:

    >>> boxplot = df.boxplot(column=['Col1', 'Col2'], by='X',
    ...                      return_type='axes')
    >>> type(boxplot)
    <class 'pandas.Series'>

If ``return_type`` is `None`, a NumPy array of axes with the same shape
as ``layout`` is returned:

    >>> boxplot = df.boxplot(column=['Col1', 'Col2'], by='X',
    ...                      return_type=None)
    >>> type(boxplot)
    <class 'numpy.ndarray'>
"""



_backend_doc = """\
backend : str, default None
    Backend to use instead of the backend specified in the option
    ``plotting.backend``. For instance, 'matplotlib'. Alternatively, to
    specify the ``plotting.backend`` for the whole session, set
    ``pd.options.plotting.backend``.
"""





_bar_or_line_doc = """
        Parameters
        ----------
        x : label or position, optional
            Allows plotting of one column versus another. If not specified,
            the index of the DataFrame is used.
        y : label or position, optional
            Allows plotting of one column versus another. If not specified,
            all numerical columns are used.
        color : str, array-like, or dict, optional
            The color for each of the DataFrame's columns. Possible values are:

            - A single color string referred to by name, RGB or RGBA code,
                for instance 'red' or '#a98d19'.

            - A sequence of color strings referred to by name, RGB or RGBA
                code, which will be used for each column recursively. For
                instance ['green','yellow'] each column's %(kind)s will be filled in
                green or yellow, alternatively. If there is only a single column to
                be plotted, then only the first color from the color list will be
                used.

            - A dict of the form {column name : color}, so that each column will be
                colored accordingly. For example, if your columns are called `a` and
                `b`, then passing {'a': 'green', 'b': 'red'} will color %(kind)ss for
                column `a` in green and %(kind)ss for column `b` in red.

        **kwargs
            Additional keyword arguments are documented in
            :meth:`DataFrame.plot`.

        Returns
        -------
        matplotlib.axes.Axes or np.ndarray of them
            An ndarray is returned with one :class:`matplotlib.axes.Axes`
            per column when ``subplots=True``.
"""





@Substitution(data="data : DataFrame\n    The data to visualize.\n", backend="")

@Appender(_boxplot_doc)

def boxplot(

    data: DataFrame,

    column: str | list[str] | None = None,

    by: str | list[str] | None = None,

    ax: Axes | None = None,

    fontsize: float | str | None = None,

    rot: int = 0,

    grid: bool = True,

    figsize: tuple[float, float] | None = None,

    layout: tuple[int, int] | None = None,

    return_type: str | None = None,

    **kwargs,

):

    plot_backend = _get_plot_backend("matplotlib")

    return plot_backend.boxplot(

        data,

        column=column,

        by=by,

        ax=ax,

        fontsize=fontsize,

        rot=rot,

        grid=grid,

        figsize=figsize,

        layout=layout,

        return_type=return_type,

        **kwargs,

    )





@Substitution(data="", backend=_backend_doc)

@Appender(_boxplot_doc)

def boxplot_frame(

    self: DataFrame,

    column=None,

    by=None,

    ax=None,

    fontsize: int | None = None,

    rot: int = 0,

    grid: bool = True,

    figsize: tuple[float, float] | None = None,

    layout=None,

    return_type=None,

    backend=None,

    **kwargs,

):

    plot_backend = _get_plot_backend(backend)

    return plot_backend.boxplot_frame(

        self,

        column=column,

        by=by,

        ax=ax,

        fontsize=fontsize,

        rot=rot,

        grid=grid,

        figsize=figsize,

        layout=layout,

        return_type=return_type,

        **kwargs,

    )





def boxplot_frame_groupby(

    grouped: DataFrameGroupBy,

    subplots: bool = True,

    column=None,

    fontsize: int | None = None,

    rot: int = 0,

    grid: bool = True,

    ax=None,

    figsize: tuple[float, float] | None = None,

    layout=None,

    sharex: bool = False,

    sharey: bool = True,

    backend=None,

    **kwargs,

):

    

    plot_backend = _get_plot_backend(backend)

    return plot_backend.boxplot_frame_groupby(

        grouped,

        subplots=subplots,

        column=column,

        fontsize=fontsize,

        rot=rot,

        grid=grid,

        ax=ax,

        figsize=figsize,

        layout=layout,

        sharex=sharex,

        sharey=sharey,

        **kwargs,

    )





class PlotAccessor(PandasObject):

    



    _common_kinds = ("line", "bar", "barh", "kde", "density", "area", "hist", "box")

    _series_kinds = ("pie",)

    _dataframe_kinds = ("scatter", "hexbin")

    _kind_aliases = {"density": "kde"}

    _all_kinds = _common_kinds + _series_kinds + _dataframe_kinds



    def __init__(self, data: Series | DataFrame) -> None:

        self._parent = data



    @staticmethod

    def _get_call_args(backend_name: str, data: Series | DataFrame, args, kwargs):

        

        if isinstance(data, ABCSeries):

            arg_def = [

                ("kind", "line"),

                ("ax", None),

                ("figsize", None),

                ("use_index", True),

                ("title", None),

                ("grid", None),

                ("legend", False),

                ("style", None),

                ("logx", False),

                ("logy", False),

                ("loglog", False),

                ("xticks", None),

                ("yticks", None),

                ("xlim", None),

                ("ylim", None),

                ("rot", None),

                ("fontsize", None),

                ("colormap", None),

                ("table", False),

                ("yerr", None),

                ("xerr", None),

                ("label", None),

                ("secondary_y", False),

                ("xlabel", None),

                ("ylabel", None),

            ]

        elif isinstance(data, ABCDataFrame):

            arg_def = [

                ("x", None),

                ("y", None),

                ("kind", "line"),

                ("ax", None),

                ("subplots", False),

                ("sharex", None),

                ("sharey", False),

                ("layout", None),

                ("figsize", None),

                ("use_index", True),

                ("title", None),

                ("grid", None),

                ("legend", True),

                ("style", None),

                ("logx", False),

                ("logy", False),

                ("loglog", False),

                ("xticks", None),

                ("yticks", None),

                ("xlim", None),

                ("ylim", None),

                ("rot", None),

                ("fontsize", None),

                ("colormap", None),

                ("table", False),

                ("yerr", None),

                ("xerr", None),

                ("secondary_y", False),

                ("xlabel", None),

                ("ylabel", None),

            ]

        else:

            raise TypeError(

                f"Called plot accessor for type {type(data).__name__}, "

                "expected Series or DataFrame"

            )



        if args and isinstance(data, ABCSeries):

            positional_args = str(args)[1:-1]

            keyword_args = ", ".join(

                [f"{name}={value!r}" for (name, _), value in zip(arg_def, args)]

            )

            msg = (

                "`Series.plot()` should not be called with positional "

                "arguments, only keyword arguments. The order of "

                "positional arguments will change in the future. "

                f"Use `Series.plot({keyword_args})` instead of "

                f"`Series.plot({positional_args})`."

            )

            raise TypeError(msg)



        pos_args = {name: value for (name, _), value in zip(arg_def, args)}

        if backend_name == "pandas.plotting._matplotlib":

            kwargs = dict(arg_def, **pos_args, **kwargs)

        else:

            kwargs = dict(pos_args, **kwargs)



        x = kwargs.pop("x", None)

        y = kwargs.pop("y", None)

        kind = kwargs.pop("kind", "line")

        return x, y, kind, kwargs



    def __call__(self, *args, **kwargs):

        plot_backend = _get_plot_backend(kwargs.pop("backend", None))



        x, y, kind, kwargs = self._get_call_args(

            plot_backend.__name__, self._parent, args, kwargs

        )



        kind = self._kind_aliases.get(kind, kind)



                                                        

        if plot_backend.__name__ != "pandas.plotting._matplotlib":

            return plot_backend.plot(self._parent, x=x, y=y, kind=kind, **kwargs)



        if kind not in self._all_kinds:

            raise ValueError(

                f"{kind} is not a valid plot kind Valid plot kinds: {self._all_kinds}"

            )



        data = self._parent



        if isinstance(data, ABCSeries):

            kwargs["reuse_plot"] = True



        if kind in self._dataframe_kinds:

            if isinstance(data, ABCDataFrame):

                return plot_backend.plot(data, x=x, y=y, kind=kind, **kwargs)

            else:

                raise ValueError(f"plot kind {kind} can only be used for data frames")

        elif kind in self._series_kinds:

            if isinstance(data, ABCDataFrame):

                if y is None and kwargs.get("subplots") is False:

                    raise ValueError(

                        f"{kind} requires either y column or 'subplots=True'"

                    )

                if y is not None:

                    if is_integer(y) and not holds_integer(data.columns):

                        y = data.columns[y]

                                                                      

                    data = data[y].copy(deep=False)

                    data.index.name = y

        elif isinstance(data, ABCDataFrame):

            data_cols = data.columns

            if x is not None:

                if is_integer(x) and not holds_integer(data.columns):

                    x = data_cols[x]

                elif not isinstance(data[x], ABCSeries):

                    raise ValueError("x must be a label or position")

                data = data.set_index(x)

            if y is not None:

                                                           

                int_ylist = is_list_like(y) and all(is_integer(c) for c in y)

                int_y_arg = is_integer(y) or int_ylist

                if int_y_arg and not holds_integer(data.columns):

                    y = data_cols[y]



                label_kw = kwargs["label"] if "label" in kwargs else False

                for kw in ["xerr", "yerr"]:

                    if kw in kwargs and (

                        isinstance(kwargs[kw], str) or is_integer(kwargs[kw])

                    ):

                        try:

                            kwargs[kw] = data[kwargs[kw]]

                        except (IndexError, KeyError, TypeError):

                            pass



                data = data[y]



                if isinstance(data, ABCSeries):

                    label_name = label_kw or y

                    data.name = label_name

                else:

                                                                                    

                                                  

                    match = is_list_like(label_kw) and len(label_kw) == len(y)                          

                    if label_kw and not match:

                        raise ValueError(

                            "label should be list-like and same length as y"

                        )

                    label_name = label_kw or data.columns

                    data.columns = label_name



        return plot_backend.plot(data, kind=kind, **kwargs)



    __call__.__doc__ = __doc__



    @Appender(

        """
        See Also
        --------
        matplotlib.pyplot.plot : Plot y versus x as lines and/or markers.

        Examples
        --------

        .. plot::
            :context: close-figs

            >>> s = pd.Series([1, 3, 2])
            >>> s.plot.line()  # doctest: +SKIP

        .. plot::
            :context: close-figs

            The following example shows the populations for some animals
            over the years.

            >>> df = pd.DataFrame({
            ...     'pig': [20, 18, 489, 675, 1776],
            ...     'horse': [4, 25, 281, 600, 1900]
            ... }, index=[1990, 1997, 2003, 2009, 2014])
            >>> lines = df.plot.line()

        .. plot::
           :context: close-figs

           An example with subplots, so an array of axes is returned.

           >>> axes = df.plot.line(subplots=True)
           >>> type(axes)
           <class 'numpy.ndarray'>

        .. plot::
           :context: close-figs

           Let's repeat the same example, but specifying colors for
           each column (in this case, for each animal).

           >>> axes = df.plot.line(
           ...     subplots=True, color={"pig": "pink", "horse": "#742802"}
           ... )

        .. plot::
            :context: close-figs

            The following example shows the relationship between both
            populations.

            >>> lines = df.plot.line(x='pig', y='horse')
        """

    )

    @Substitution(kind="line")

    @Appender(_bar_or_line_doc)

    def line(

        self,

        x: Hashable | None = None,

        y: Hashable | None = None,

        color: str | Sequence[str] | dict | None = None,

        **kwargs,

    ) -> PlotAccessor:

        

        if color is not None:

            kwargs["color"] = color

        return self(kind="line", x=x, y=y, **kwargs)



    @Appender(

        """
        See Also
        --------
        DataFrame.plot.barh : Horizontal bar plot.
        DataFrame.plot : Make plots of a DataFrame.
        matplotlib.pyplot.bar : Make a bar plot with matplotlib.

        Examples
        --------
        Basic plot.

        .. plot::
            :context: close-figs

            >>> df = pd.DataFrame({'lab': ['A', 'B', 'C'], 'val': [10, 30, 20]})
            >>> ax = df.plot.bar(x='lab', y='val', rot=0)

        Plot a whole dataframe to a bar plot. Each column is assigned a
        distinct color, and each row is nested in a group along the
        horizontal axis.

        .. plot::
            :context: close-figs

            >>> speed = [0.1, 17.5, 40, 48, 52, 69, 88]
            >>> lifespan = [2, 8, 70, 1.5, 25, 12, 28]
            >>> index = ['snail', 'pig', 'elephant',
            ...          'rabbit', 'giraffe', 'coyote', 'horse']
            >>> df = pd.DataFrame({'speed': speed,
            ...                    'lifespan': lifespan}, index=index)
            >>> ax = df.plot.bar(rot=0)

        Plot stacked bar charts for the DataFrame

        .. plot::
            :context: close-figs

            >>> ax = df.plot.bar(stacked=True)

        Instead of nesting, the figure can be split by column with
        ``subplots=True``. In this case, a :class:`numpy.ndarray` of
        :class:`matplotlib.axes.Axes` are returned.

        .. plot::
            :context: close-figs

            >>> axes = df.plot.bar(rot=0, subplots=True)
            >>> axes[1].legend(loc=2)  # doctest: +SKIP

        If you don't like the default colours, you can specify how you'd
        like each column to be colored.

        .. plot::
            :context: close-figs

            >>> axes = df.plot.bar(
            ...     rot=0, subplots=True, color={"speed": "red", "lifespan": "green"}
            ... )
            >>> axes[1].legend(loc=2)  # doctest: +SKIP

        Plot a single column.

        .. plot::
            :context: close-figs

            >>> ax = df.plot.bar(y='speed', rot=0)

        Plot only selected categories for the DataFrame.

        .. plot::
            :context: close-figs

            >>> ax = df.plot.bar(x='lifespan', rot=0)
    """

    )

    @Substitution(kind="bar")

    @Appender(_bar_or_line_doc)

    def bar(

        self,

        x: Hashable | None = None,

        y: Hashable | None = None,

        color: str | Sequence[str] | dict | None = None,

        **kwargs,

    ) -> PlotAccessor:

        

        if color is not None:

            kwargs["color"] = color

        return self(kind="bar", x=x, y=y, **kwargs)



    @Appender(

        """
        See Also
        --------
        DataFrame.plot.bar : Vertical bar plot.
        DataFrame.plot : Make plots of DataFrame using matplotlib.
        matplotlib.axes.Axes.bar : Plot a vertical bar plot using matplotlib.

        Examples
        --------
        Basic example

        .. plot::
            :context: close-figs

            >>> df = pd.DataFrame({'lab': ['A', 'B', 'C'], 'val': [10, 30, 20]})
            >>> ax = df.plot.barh(x='lab', y='val')

        Plot a whole DataFrame to a horizontal bar plot

        .. plot::
            :context: close-figs

            >>> speed = [0.1, 17.5, 40, 48, 52, 69, 88]
            >>> lifespan = [2, 8, 70, 1.5, 25, 12, 28]
            >>> index = ['snail', 'pig', 'elephant',
            ...          'rabbit', 'giraffe', 'coyote', 'horse']
            >>> df = pd.DataFrame({'speed': speed,
            ...                    'lifespan': lifespan}, index=index)
            >>> ax = df.plot.barh()

        Plot stacked barh charts for the DataFrame

        .. plot::
            :context: close-figs

            >>> ax = df.plot.barh(stacked=True)

        We can specify colors for each column

        .. plot::
            :context: close-figs

            >>> ax = df.plot.barh(color={"speed": "red", "lifespan": "green"})

        Plot a column of the DataFrame to a horizontal bar plot

        .. plot::
            :context: close-figs

            >>> speed = [0.1, 17.5, 40, 48, 52, 69, 88]
            >>> lifespan = [2, 8, 70, 1.5, 25, 12, 28]
            >>> index = ['snail', 'pig', 'elephant',
            ...          'rabbit', 'giraffe', 'coyote', 'horse']
            >>> df = pd.DataFrame({'speed': speed,
            ...                    'lifespan': lifespan}, index=index)
            >>> ax = df.plot.barh(y='speed')

        Plot DataFrame versus the desired column

        .. plot::
            :context: close-figs

            >>> speed = [0.1, 17.5, 40, 48, 52, 69, 88]
            >>> lifespan = [2, 8, 70, 1.5, 25, 12, 28]
            >>> index = ['snail', 'pig', 'elephant',
            ...          'rabbit', 'giraffe', 'coyote', 'horse']
            >>> df = pd.DataFrame({'speed': speed,
            ...                    'lifespan': lifespan}, index=index)
            >>> ax = df.plot.barh(x='lifespan')
    """

    )

    @Substitution(kind="bar")

    @Appender(_bar_or_line_doc)

    def barh(

        self,

        x: Hashable | None = None,

        y: Hashable | None = None,

        color: str | Sequence[str] | dict | None = None,

        **kwargs,

    ) -> PlotAccessor:

        

        if color is not None:

            kwargs["color"] = color

        return self(kind="barh", x=x, y=y, **kwargs)



    def box(self, by: IndexLabel | None = None, **kwargs) -> PlotAccessor:

        

        return self(kind="box", by=by, **kwargs)



    def hist(

        self, by: IndexLabel | None = None, bins: int = 10, **kwargs

    ) -> PlotAccessor:

        

        return self(kind="hist", by=by, bins=bins, **kwargs)



    def kde(

        self,

        bw_method: Literal["scott", "silverman"] | float | Callable | None = None,

        ind: np.ndarray | int | None = None,

        weights: np.ndarray | None = None,

        **kwargs,

    ) -> PlotAccessor:

        

        return self(kind="kde", bw_method=bw_method, ind=ind, weights=weights, **kwargs)



    density = kde



    def area(

        self,

        x: Hashable | None = None,

        y: Hashable | None = None,

        stacked: bool = True,

        **kwargs,

    ) -> PlotAccessor:

        

        return self(kind="area", x=x, y=y, stacked=stacked, **kwargs)



    def pie(self, y: IndexLabel | None = None, **kwargs) -> PlotAccessor:

        

        if y is not None:

            kwargs["y"] = y

        if (

            isinstance(self._parent, ABCDataFrame)

            and kwargs.get("y", None) is None

            and not kwargs.get("subplots", False)

        ):

            raise ValueError("pie requires either y column or 'subplots=True'")

        return self(kind="pie", **kwargs)



    def scatter(

        self,

        x: Hashable,

        y: Hashable,

        s: Hashable | Sequence[Hashable] | None = None,

        c: Hashable | Sequence[Hashable] | None = None,

        **kwargs,

    ) -> PlotAccessor:

        

        return self(kind="scatter", x=x, y=y, s=s, c=c, **kwargs)



    def hexbin(

        self,

        x: Hashable,

        y: Hashable,

        C: Hashable | None = None,

        reduce_C_function: Callable | None = None,

        gridsize: int | tuple[int, int] | None = None,

        **kwargs,

    ) -> PlotAccessor:

        

        if reduce_C_function is not None:

            kwargs["reduce_C_function"] = reduce_C_function

        if gridsize is not None:

            kwargs["gridsize"] = gridsize



        return self(kind="hexbin", x=x, y=y, C=C, **kwargs)





_backends: dict[str, types.ModuleType] = {}





def _load_backend(backend: str) -> types.ModuleType:

    

    from importlib.metadata import entry_points



    if backend == "matplotlib":

                                                                               

                                                                              

        try:

            module = importlib.import_module("pandas.plotting._matplotlib")

        except ImportError:

            raise ImportError(

                "matplotlib is required for plotting when the "

                'default backend "matplotlib" is selected.'

            ) from None

        return module



    found_backend = False



    eps = entry_points()

    key = "pandas_plotting_backends"

                                          

                                                             

    if hasattr(eps, "select"):

        entry = eps.select(group=key)

    else:

                                                                        

                                            

        entry = eps.get(key, ())                          

    for entry_point in entry:

        found_backend = entry_point.name == backend

        if found_backend:

            module = entry_point.load()

            break



    if not found_backend:

                                                          

        try:

            module = importlib.import_module(backend)

            found_backend = True

        except ImportError:

                                   

            pass



    if found_backend:

        if hasattr(module, "plot"):

                                                                                

                                       

            return module



    raise ValueError(

        f"Could not find plotting backend '{backend}'. Ensure that you've "

        f"installed the package providing the '{backend}' entrypoint, or that "

        "the package has a top-level `.plot` method."

    )





def _get_plot_backend(backend: str | None = None):

    

    backend_str: str = backend or get_option("plotting.backend")



    if backend_str in _backends:

        return _backends[backend_str]



    module = _load_backend(backend_str)

    _backends[backend_str] = module

    return module

