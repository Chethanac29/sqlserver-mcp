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
    Validate that input con
    """