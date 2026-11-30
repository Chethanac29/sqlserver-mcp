import sqlglot
from sqlglot import exp

class UnsafeQueryError(ValueError):
    """Raised When a SQL Query is not permitted"""

ALLOWED_QUERY_TYPES = (
    exp.Select,
    exp.Union,
    exp.Intersect,
    exp.Except
)

def validate_readonly_queries(query: str) -> str:
    """
    Validate that input contains exactly one readonly query.
    Only SELCT Style Queries are accespted.
    """
    if not query or not query.strip():
        raise UnsafeQueryError("Query cannot be empty")

    if len(query) > 50_000:
        raise UnsafeQueryError("Query Length Exceeds the maximum allowed limit")

    try:
        statements = sqlglot.parse(query, read='tsql')
    except sqlglot.ParseError as error:
        raise UnsafeQueryError("Invalid SQL Synatx ") from error
    
    #rejecting the multiple queries
    statements = [statement for statement in statements if statement is not None]

    if len(statements) != 1:
        raise UnsafeQueryError(
            "Single SQL statement is needed"
        )

    #only select statements are accepted
    if not isinstance(statements,ALLOWED_QUERY_TYPES):
        raise UnsafeQueryError(
            "Only select statements are allowed"
        )

    if any(statements.find_all(exp.Into)):
        raise UnsafeQueryError(
            "SELECT INTO is not permitted"
        )

    return query.strip()