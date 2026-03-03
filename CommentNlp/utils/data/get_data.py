from LoginWeb.ToMysql import Mslq
import json
import re


msql = Mslq()
conn = msql.connect()
cursor = conn.cursor()
sql = """
SELECT
    comment
FROM homestay_new
WHERE JSON_LENGTH(`comment`)!=0
"""
cursor.execute(sql)
result = cursor.fetchall()
cursor.close()
conn.close()

with open('./Words_new.txt', 'a', encoding='utf-8')as f:
    for i in result:
        j_arr = json.loads(i[0])
        for j in j_arr:
            text_without_newlines = re.sub(r"\s+", "", j)
            print(text_without_newlines)