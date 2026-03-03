import pymysql
from pymysql.cursors import Cursor


class Mslq:
    def __init__(self):
        self.host = 'localhost'
        self.port = 3306
        self.user = 'root'
        self.password = '123456'
        self.database = 'mnhomestay'

    def connect(self):
        try:
            conn = pymysql.connect(host=self.host, port=self.port, user=self.user, password=self.password,
                                   database=self.database)
            return conn
        except pymysql.MySQLError as e:
            print(e)

    def write(self, conn, data, sql):
        try:
            cursor = conn.cursor()
            # 执行SQL语句
            cursor.execute(sql, data)
            # 提交事务
            conn.commit()
            print("数据插入成功")
        except pymysql.MySQLError as e:
            print(e)
            # 发生异常时回滚事务
            conn.rollback()

    def write_manay(self, conn, datas, sql):
        try:
            cursor: Cursor = conn.cursor()
            # 执行SQL语句
            cursor.executemany(sql, datas)
            # 提交事务
            conn.commit()
            print("数据插入成功")
        except pymysql.MySQLError as e:
            print(e)
            # 发生异常时回滚事务
            conn.rollback()

    def search(self, conn: pymysql.Connection, sql: str):
        with conn.cursor() as cursor:
            cursor.execute(sql)
            result = cursor.fetchall()
        cursor.close()
        conn.close()
        return result

    def close(self, conn):
        if conn:
            conn.close()
            print("MySQL连接已关闭")


if __name__ == '__main__':
    mysql = Mslq()
    conn = mysql.connect()
    sql = """
        SELECT
            cname,
            COUNT(DISTINCT hid) as cnt
        FROM homestay
        GROUP BY cname
        HAVING cnt<260
        order by cnt desc
    """
    resp = mysql.search(conn, sql)
    print(resp)
