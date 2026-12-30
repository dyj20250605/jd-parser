import os

import pymysql
from dotenv import load_dotenv
from dbutils.pooled_db import PooledDB

load_dotenv()

pool = PooledDB(
    creator=pymysql,
    maxconnections=10,
    blocking=True,
    host=os.environ.get("DB_HOST", "127.0.0.1"),
    port=int(os.environ.get("DB_PORT", 3306)),
    user=os.environ["DB_USER"],
    password=os.environ["DB_PASSWORD"],
    database=os.environ["DB_NAME"],
    charset="utf8mb4",
    cursorclass=pymysql.cursors.DictCursor,
)


def get_connection():
    """从连接池借一个连接"""
    return pool.connection()


def find_by_title(conn, title):
    """通过title找到id,title，并通过参数化查询防注入"""
    with conn.cursor() as cursor:
        cursor.execute("SELECT id, title FROM parse_records WHERE title = %s", (title,))
    return cursor.fetchall()


def find_by_skill(conn, skill_name):
    with conn.cursor() as cursor:
        cursor.execute(
            "SELECT p.id, p.title "
            "FROM parse_records p "
            "JOIN jd_skills js ON p.id = js.jd_id "
            "JOIN skills s ON js.skill_id = s.id "
            "WHERE s.name = %s",
            (skill_name,),
        )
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
        st = set()
        for name in skills:
            st.add(name.lower())
        record_id = insert_record(conn, jd_text, title, years_required, parser_used, fallback)
        for name in st:
            skill_id = get_or_create_skill(conn, name)
            create_jd_skills(conn, record_id, skill_id)
        conn.commit()
        return record_id
    except Exception:
        conn.rollback()
        raise

def work(n):
    for i in range(2):
        conn = get_connection()
        try:
            with conn.cursor() as cursor:
                cursor.execute("SELECT CONNECTION_ID() AS cid, SLEEP(1)")
                row = cursor.fetchone()
                print(f"任务 {n}，进程号 {os.getpid()}，连接 {row['cid']}")
        finally:
            conn.close()


if __name__ == "__main__":
    import threading

    for n in range(8):
        threading.Thread(target=work, args=(n,)).start()
