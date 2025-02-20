from 木鸟民宿.LoginWeb.ToMysql import Mslq
import json
import re
from snownlp import SnowNLP

msql = Mslq()
conn = msql.connect()
cursor = conn.cursor()
sql = """
SELECT
    comment
FROM homestay
WHERE JSON_LENGTH(`comment`)!=0
"""
cursor.execute(sql)
result = cursor.fetchall()
cursor.close()
conn.close()
print(len(result))

with open('./Words.txt', 'a', encoding='utf-8')as f:
    for i in result:
        j_arr = json.loads(i[0])
        for j in j_arr:
            text_without_newlines = re.sub(r"\s+", "", j)
            sentiment = SnowNLP(text_without_newlines).sentiments
            if sentiment < 0.5:
                print(text_without_newlines, sentiment)