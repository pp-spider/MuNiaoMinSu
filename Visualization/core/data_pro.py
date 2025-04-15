import time
from LoginWeb.ToMysql import Mslq
from LoginWeb.ToMysql import Cursor
from Visualization.core.sqls import *
from CommentNlp.valid_api import valid_data
import json
import threading
from pyecharts.charts import WordCloud
from pyecharts import options as opts
import jieba
from stylecloud import gen_stylecloud
import re
from PIL import Image
import io

mysql = Mslq()


def get_city_top10_price(sql: str):
    conn = mysql.connect()
    cur: Cursor = conn.cursor()
    cur.execute(sql)
    resp = cur.fetchall()
    for i in resp:
        print(i)
    cur.close()


def get_price_range_count():
    conn = mysql.connect()
    cur: Cursor = conn.cursor()
    cur.execute(price_range_count)
    resp = cur.fetchall()
    cur.close()
    return resp


def get_price_min_avg_max():
    conn = mysql.connect()
    cur: Cursor = conn.cursor()
    cur.execute(price_min_avg_max)
    resp = cur.fetchall()
    cur.close()
    return [str(i) for i in resp[0]]


def get_sentiment_data():
    conn = mysql.connect()
    cur: Cursor = conn.cursor()
    cur.execute(sentiment_data)
    resp = cur.fetchall()
    cur.close()
    comment_rate = ''
    labels = {
        'positive': 0,
        'negative': 0,
    }
    for i in resp:
        comment_rate = i[1]
        for text in json.loads(i[0]):
            _, label, words = valid_data(text=text)
            if label == 0:
                labels['negative'] += 1
            elif label == 1:
                labels['positive'] += 1

    return labels, comment_rate


def get_sentiment_data_():
    conn = mysql.connect()
    cur: Cursor = conn.cursor()
    cur.execute(sentiment_data_)
    resp = cur.fetchall()
    comment_rate = resp[0][0]

    cur.execute(comment_label)
    resp = cur.fetchall()

    labels = {
        'positive': 0,
        'negative': 0,
    }
    for i in resp:
        label = i[3]
        if label == 0:
            labels['negative'] += 1
        else:
            labels['positive'] += 1

    return labels, comment_rate


def get_sentiment_data_multi_thread():
    conn = mysql.connect()
    cur: Cursor = conn.cursor()
    cur.execute(sentiment_data)
    resp = cur.fetchall()
    cur.close()
    comment_rate = ''
    comments = []
    labels = {
        'positive': 0,
        'negative': 0,
        'neutral': 0
    }
    for i in resp:
        comment_rate = i[1]
        comments += json.loads(i[0])

    def run_(comments_):
        for text in comments_:
            _, label = valid_data(text=text)
            if label == 0:
                labels['negative'] += 1
            elif label == 1:
                labels['positive'] += 1
            else:
                labels['neutral'] += 1

    comments_length = len(comments)
    thread_n = 5
    tasks = []
    for i in range(thread_n):
        if i == thread_n - 1:
            task = threading.Thread(target=run_,
                                    args=(comments[i * int(comments_length / 5):],))
            task.start()
            tasks.append(task)
        else:
            task = threading.Thread(target=run_, args=(
                comments[i * int(comments_length / 5):(i + 1) * int(comments_length / 5)],))
            task.start()
            tasks.append(task)
    print(tasks)
    for i in tasks:
        i.join()

    return labels, comment_rate


def get_word_cloud(label):
    conn = mysql.connect()
    cur: Cursor = conn.cursor()
    cur.execute(comment_label)
    resp = cur.fetchall()
    cur.close()
    filtered_words = []
    # 总词云
    if label == 2:
        for i in resp:
            filtered_words += [i for i in json.loads(i[2])]
    else:
        for i in resp:
            if i[3] == label:
                filtered_words += [i for i in json.loads(i[2])]

    result = ' '.join(filtered_words)

    picture_lable = {
        '0': 'car',
        '1': 'home',
        '2': 'plane'
    }

    gen_stylecloud(text=result,
                   font_path='C:\\Windows\\Fonts\\simhei.ttf',
                   # background_color= 'black',
                   palette='cartocolors.diverging.Fall_4',
                   icon_name=f'fas fa-{picture_lable[str(label)]}',
                   icon_dir=fr'F:\mu-niao-min-su\Visualization\icon-temp\{label}.png',
                   output_name=fr'F:\mu-niao-min-su\Visualization\temp\{label}.png',
                   collocations=False,
                   size=360
                   )
    # 从临时文件读取图像数据到内存
    with open(fr'F:\mu-niao-min-su\Visualization\temp\{label}.png', "rb") as f:
        image_bytes = f.read()

    return io.BytesIO(image_bytes)


def get_room_type_rate():
    conn = mysql.connect()
    cur: Cursor = conn.cursor()
    cur.execute(room_type_rate)
    resp = cur.fetchall()
    cur.close()
    return [[i[0], i[1]] for i in resp]


def get_pop_top_4_avg_price():
    conn = mysql.connect()
    cur: Cursor = conn.cursor()
    cur.execute(pop_top_4_avg_price)
    resp = cur.fetchall()
    cur.close()
    return [[i[0], i[2]] for i in resp]


def get_room_map_data():
    conn = mysql.connect()
    cur: Cursor = conn.cursor()
    cur.execute(map_room_data)
    resp = cur.fetchall()
    cur.close()
    return [i for i in resp]


def get_top_4_province_avg_price():
    conn = mysql.connect()
    cur: Cursor = conn.cursor()
    cur.execute(top_4_province_avg_price)
    resp = cur.fetchall()
    cur.close()
    return [[i[0], i[2]] for i in resp]


if __name__ == '__main__':
    print(get_sentiment_data_())
