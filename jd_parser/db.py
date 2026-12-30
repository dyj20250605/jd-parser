import os

import pymysql
from dotenv import load_dotenv

load_dotenv()


def get_connection() -> pymysql.Connection:
    """创建并返回一个 MySQL 连接"""
    conn = pymysql.connect(
        host=os.environ.get("DB_HOST", "127.0.0.1"),
        port=int(os.environ.get("DB_PORT", 3306)),
        user=os.environ["DB_USER"],
        password=os.environ["DB_PASSWORD"],
        database=os.environ["DB_NAME"],
        charset="utf8mb4",
        cursorclass=pymysql.cursors.DictCursor,
    )
    return conn


def find_by_title(conn, title):
    """通过title找到id,title，并通过参数化查询防注入"""
    with conn.cursor() as cursor:
        cursor.execute("SELECT id, title FROM parse_records WHERE title = %s", (title,))
    return cursor.fetchall()


def insert_record(conn, jd_text, title, years_required, parser_used, fallback):
    with conn.cursor() as cursor:
        cursor.execute(
            "INSERT INTO parse_records (jd_text, title, years_required, parser_used, fallback) "
            "VALUES (%s, %s, %s, %s, %s)",
            (jd_text, title, years_required, parser_used, fallback),
        )
        return cursor.lastrowid


def get_or_create_skill(conn, name):
    with conn.cursor() as cursor:
        cursor.execute("INSERT IGNORE INTO skills (name) VALUES (%s)", (name,))
        cursor.execute("SELECT id FROM skills WHERE name = %s", (name,))
        row = cursor.fetchone()
        return row["id"]


def create_jd_skills(conn, record_id, skill_id):
    with conn.cursor() as cursor:
        cursor.execute(
            "INSERT INTO jd_skills (jd_id, skill_id) VALUES (%s, %s)",
            (record_id, skill_id),
        )


def save_parse_result(conn, jd_text, title, years_required, parser_used, fallback, skills):
    try:
        record_id = insert_record(conn, jd_text, title, years_required, parser_used, fallback)
        for name in skills:
            skill_id = get_or_create_skill(conn, name)
            create_jd_skills(conn, record_id, skill_id)
        conn.commit()
        return record_id
    except Exception:
        conn.rollback()
        raise


if __name__ == "__main__":
    conn = get_connection()
    print(find_by_title(conn, "DBA"))
    conn.close()
