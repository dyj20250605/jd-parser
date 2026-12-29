import os

import pymysql
from dotenv import load_dotenv

load_dotenv()


def get_connection() -> pymysql.Connection:
    """创建并返回一个 MySQL 连接"""
    conn = pymysql.connect(
        host=os.environ.get("DB_HOST", "127.0.0.1"),
        port=int(os.environ.get("DB_PORT", 3306)),  # 注意 port 必须是整数 int，不能是字符串
        user=os.environ["DB_USER"],
        password=os.environ["DB_PASSWORD"],
        database=os.environ["DB_NAME"],
        charset="utf8mb4",
        cursorclass=pymysql.cursors.DictCursor,
    )


if __name__ == "__main__":
    conn = get_connection()
    with conn.cursor() as cursor:
        cursor.execute("SELECT id, title FROM parse_records")
        print(cursor.fetchall())
    conn.close()