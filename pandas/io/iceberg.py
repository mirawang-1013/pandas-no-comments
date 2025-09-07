from typing import (

    Any,

)



from pandas.compat._optional import import_optional_dependency



from pandas import DataFrame





def read_iceberg(

    table_identifier: str,

    catalog_name: str | None = None,

    *,

    catalog_properties: dict[str, Any] | None = None,

    row_filter: str | None = None,

    selected_fields: tuple[str] | None = None,

    case_sensitive: bool = True,

    snapshot_id: int | None = None,

    limit: int | None = None,

    scan_properties: dict[str, Any] | None = None,

) -> DataFrame:

    

    pyiceberg_catalog = import_optional_dependency("pyiceberg.catalog")

    pyiceberg_expressions = import_optional_dependency("pyiceberg.expressions")

    if catalog_properties is None:

        catalog_properties = {}

    catalog = pyiceberg_catalog.load_catalog(catalog_name, **catalog_properties)

    table = catalog.load_table(table_identifier)

    if row_filter is None:

        row_filter = pyiceberg_expressions.AlwaysTrue()

    if selected_fields is None:

        selected_fields = ("*",)

    if scan_properties is None:

        scan_properties = {}

    result = table.scan(

        row_filter=row_filter,

        selected_fields=selected_fields,

        case_sensitive=case_sensitive,

        snapshot_id=snapshot_id,

        options=scan_properties,

        limit=limit,

    )

    return result.to_pandas()





def to_iceberg(

    df: DataFrame,

    table_identifier: str,

    catalog_name: str | None = None,

    *,

    catalog_properties: dict[str, Any] | None = None,

    location: str | None = None,

    append: bool = False,

    snapshot_properties: dict[str, str] | None = None,

) -> None:

    

    pa = import_optional_dependency("pyarrow")

    pyiceberg_catalog = import_optional_dependency("pyiceberg.catalog")

    if catalog_properties is None:

        catalog_properties = {}

    catalog = pyiceberg_catalog.load_catalog(catalog_name, **catalog_properties)

    arrow_table = pa.Table.from_pandas(df)

    table = catalog.create_table_if_not_exists(

        identifier=table_identifier,

        schema=arrow_table.schema,

        location=location,

                                                                             

                                                                              

    )

    if snapshot_properties is None:

        snapshot_properties = {}

    if append:

        table.append(arrow_table, snapshot_properties=snapshot_properties)

    else:

        table.overwrite(arrow_table, snapshot_properties=snapshot_properties)

