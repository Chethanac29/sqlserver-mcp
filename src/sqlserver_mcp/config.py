import os
from dotenv import load_dotenv

load_dotenv()

CONNECTION_STRING = os.getenv("SQLSERVER_CONNECTION_STRING")

if not CONNECTION_STRING:
    raise RuntimeError(
        "SQLSERVER_CONNECTION_STRING is missing"
        "Configure it inside your .env file"
    )