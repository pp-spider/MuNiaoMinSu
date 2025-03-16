from LoginWeb.ToMysql import Mslq
from pymysql.cursors import Cursor
import json
from CommentNlp.valid_api import valid_data
from datetime import datetime


mysql = Mslq()
conn = mysql.connect()


def label_data():
    # 全量更新，清空表
    cur = conn.cursor()
    cur.execute("TRUNCATE TABLE comment_label;")
    temp_truncate = cur.fetchall()
    cur.close()
    print(temp_truncate)

    sentiment_word_cloud = """
    SELECT
        `hid`,
        `comment`
    FROM mnhomestay.homestay_new
    WHERE JSON_LENGTH(`comment`) != 0;
    """
    cur: Cursor = conn.cursor()
    cur.execute(sentiment_word_cloud)
    resp = cur.fetchall()

    now = datetime.now()
    formatted_time = now.strftime("%Y-%m-%d %H:%M:%S")
    insert_sql = """
    insert into comment_label(hid, comment, comment_words, label, created) VALUES (%s,%s,%s,%s,%s)
    """
    temp_list = []
    for i in resp:
        hid = i[0]
        comments = i[1]
        for text in json.loads(comments):
            _, label, words = valid_data(text)
            temp_list.append([hid, text, json.dumps(words, ensure_ascii=False), label, formatted_time])
            if len(temp_list) == 500:
                cur.executemany(insert_sql, temp_list)
                conn.commit()
                temp_list = []
            print(text, label)
    cur.close()



if __name__ == '__main__':
    label_data()
    conn.close()
