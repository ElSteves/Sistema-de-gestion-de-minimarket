import os


DEFAULT_CONNECTION_STRING = (
    "DRIVER={ODBC Driver 17 for SQL Server};"
    "SERVER=localhost\\SQLEXPRESS;"
    "DATABASE=SGMVC;"
    "Trusted_Connection=yes;"
    "TrustServerCertificate=yes;"
)


def _load_local_env():
    env_path = os.path.join(os.getcwd(), ".env")
    if not os.path.exists(env_path):
        return

    with open(env_path, "r", encoding="utf-8") as env_file:
        for line in env_file:
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, value = line.split("=", 1)
            os.environ.setdefault(key.strip(), value.strip().strip('"').strip("'"))


_load_local_env()


def get_connection_string():
    return os.getenv("SGMVC_DB_CONNECTION", DEFAULT_CONNECTION_STRING)


def get_default_user_id():
    try:
        return int(os.getenv("SGMVC_DEFAULT_USER_ID", "1"))
    except ValueError:
        return 1


def get_default_branch_id():
    try:
        return int(os.getenv("SGMVC_DEFAULT_SUCURSAL_ID", "1"))
    except ValueError:
        return 1
