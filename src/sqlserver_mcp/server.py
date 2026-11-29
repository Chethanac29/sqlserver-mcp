import json
from mcp.server import MCPServer
from sqlserver_mcp.database.connection import get_conncetion

mcp = MCPServer("SQL Server MCP")

@mcp.tool()
def list_tables() -> str:
    """
    List all the user tables in the connected SQL Server Database.

    Returns the table names and their schemas.
    This operation does not modify the database data
    """
    query = '''
    SELECT 
    TABLE_SCHEMA,
    TABLE_NAME
    FROM INFORMATION_SCHEMA.TABLES
    WHERE TABLE_TYPE='BASE TABLE'
    ORDER BY TABLE_SCHEMA, TABLE_NAME
    '''
    connection = None
    cursor = None

    try:
        connection = get_conncetion()
        cursor = connection.cursor()

        cursor.execute(query)

        tables = [
            {
                "schema": row.TABLE_SCHEMA,
                "table" : row.TABLE_NAME
            }
            for row in cursor.fetchall()
        ]
        return json.dumps(
            {
                "success": True,
                "count": len(tables),
                "tables": tables
            },
            indent=2
        )
    except Exception as error:
        return json.dumps(
            {
                "success": False,
                "error_type" : type(error).__name__,
                "error" : str(error)
            }
        )
    finally:
        if cursor is not None:
            cursor.close()
        if  connection is not None:
            connection.close()

@mcp.tool()
def describe_table(table_name: str, schema_name: str = 'dbo') -> str:
    """
    Describe a SQL server table, including columns, types, nullability,
    primary keys and identity columns
    Args:
    table_name: name of the table.
    schema_name: schema containing the table, defaults to dbo.
    """
    query = """
        SELECT 
            c.COLUMN_NAME,
            c.DATA_TYPE,
            c.CHARACTER_MAXIMUM_LENGTH,
            c.NUMERIC_PRECISION,
            c.NUMERIC_SCALE,
            c.IS_NULLABLE,
            COLUMNPROPERTY(
                OBJECT_ID(
                    QUOTENAME(c.TABLE_SCHEMA) + '.' + 
                    QUOTENAME(c.TABLE_NAME)
                    ),
                    c.COLUMN_NAME,
                    'IsIdentity'
            ) As IS_IDENTITY,
        CASE 
            WHEN pk.COLUMN_NAME IS NOT NULL THEN 1
            ELSE 0
        END AS IS_PRIMARY_KEY
            

        FROM INFORMATION_SCHEMA.COLUMNS c
        LEFT JOIN (
        SELECT 
            ku.TABLE_SCHEMA,
            ku.TABLE_NAME,
            ku.COLUMN_NAME
        FROM INFORMATION_SCHEMA.TABLE_CONSTRAINTS tc
        JOIN INFORMATION_SCHEMA.KEY_COLUMN_USAGE ku
        ON tc.CONSTRAINT_NAME = ku.CONSTRAINT_NAME
            AND tc.TABLE_NAME = ku.TABLE_NAME
            AND tc.TABLE_SCHEMA = ku.TABLE_SCHEMA
        WHERE tc.CONSTRAINT_TYPE = 'PRIMARY KEY'
        ) pk
            ON c.TABLE_SCHEMA = pk.TABLE_SCHEMA
            AND c.TABLE_NAME = pk.TABLE_NAME
            AND c.COLUMN_NAME = pk.COLUMN_NAME
        WHERE c.TABLE_SCHEMA = ?
            AND c.TABLE_NAME = ?
            ORDER BY c.ORDINAL_POSITION
            """
    connection = None
    cursor = None

    try:
        connection = get_conncetion()
        cursor = connection.cursor()

        cursor.execute(query,(schema_name, table_name))
        rows = cursor.fetchall()

        if not rows:
            return json.dumps(
                {
                    "success": False,
                    "error": "Table not FOund or Not visisble to the current User",
                    "schema": schema_name,
                    "table": table_name
                }
            )

        columns = []

        for row in rows:
            columns.append(
                {
                    "column_name": row.COLUMN_NAME,
                    "data_type": row.DATA_TYPE,
                    "character_length": row.CHARACTER_MAXIMUM_LENGTH,
                    "precison": row.NUMERIC_PRECISION,
                    "scalre": row.NUMERIC_SCALE,
                    "nullable": row.IS_NULLABLE == "True",
                    "is_identity": bool(row.IS_IDENTITY),
                    "is_primary_key": bool(row.IS_PRIMARY_KEY)
                }
            )

        return json.dumps(
            {
                "success": True,
                "schema": schema_name,
                "table": table_name,
                "columen_count": len(columns),
                "columns": columns
            }, indent=2
        )
    except Exception as error:
        return json.dumps(
            {
                "success": False,
                "error_msg": "unable to describe the table",
                "error_type": type(error).__name__,
                "error": str(error)
            }
        )
    finally:
        if cursor is not None:
            cursor.close()
        if connection is not None:
            connection.close()
    