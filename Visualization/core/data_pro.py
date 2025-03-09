from LoginWeb.ToMysql import Mslq
from LoginWeb.ToMysql import Cursor
import pyecharts
from sqls import *

mysql = Mslq()
conn = mysql.connect()


def get_city_top10_price(sql: str):
    cur: Cursor = conn.cursor()
    cur.execute(sql)
    resp = cur.fetchall()
    for i in resp:
        print(i)
    cur.close()


def get_temp_data():
    sql = """
    SELECT
        hid,
        cname,
        name,
        position,
        url,
        price,
        type,
        house,
        rent,
        bed,
        area
    FROM homestay
    ORDER BY JSON_LENGTH(comment) DESC, good_ration DESC
    LIMIT 10;
    """
    cur: Cursor = conn.cursor()
    cur.execute(sql)
    resp = cur.fetchall()
    results = []
    for i in resp:
        temp = [str(j).strip() for j in i]
        results.append(temp)
    return results


if __name__ == '__main__':
    print(get_temp_data())