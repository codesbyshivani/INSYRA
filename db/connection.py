import pymysql
from pymysql.cursors import DictCursor
from config import Config


def get_db_connection(use_database=True):
    """
    Establish and return a MySQL database connection.
    
    :param use_database: If True, connects to the configured database.
                         If False, connects to the server without selecting a DB.
    """
    connection_params = {
        "host": Config.DB_HOST,
        "port": Config.DB_PORT,
        "user": Config.DB_USER,
        "password": Config.DB_PASSWORD,
        "charset": "utf8mb4",
        "cursorclass": DictCursor,
        "autocommit": True,
    }

    if use_database:
        connection_params["database"] = Config.DB_NAME

    return pymysql.connect(**connection_params)


def test_connection():
    """
    Test connectivity to the MySQL database server.
    Returns True if successful, raises exception otherwise.
    """
    connection = get_db_connection(use_database=False)
    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT 1 AS connection_test;")
            result = cursor.fetchone()
            return result is not None and result.get("connection_test") == 1
    finally:
        connection.close()


def init_db(schema_path="schema.sql"):
    """
    Initialize database and execute the schema DDL script.
    """
    connection = get_db_connection(use_database=False)
    try:
        with open(schema_path, "r", encoding="utf-8") as f:
            sql_script = f.read()

        with connection.cursor() as cursor:
            # Execute SQL commands separated by semicolons
            statements = [stmt.strip() for stmt in sql_script.split(";") if stmt.strip()]
            for stmt in statements:
                cursor.execute(stmt)
        return True
    finally:
        connection.close()
