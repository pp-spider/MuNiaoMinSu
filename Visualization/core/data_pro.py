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
    comments = []
    labels = {
        'positive': 0,
        'negative': 0,
        'neutral': 0
    }
    for i in resp:
        comment_rate = i[1]
        comments += json.loads(i[0])
        for text in json.loads(i[0]):
            _, label = valid_data(text=text)
            if label == 0:
                labels['negative'] += 1
            elif label == 1:
                labels['positive'] += 1
            else:
                labels['neutral'] += 1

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


def get_temp():
    # 示例文本数据
    text = "Python 词云生成示例，这是一个用于展示如何使用 pyecharts 创建词云的文本。"

    # 使用 jieba 进行中文分词
    words = jieba.lcut(text)

    # 统计词频
    word_freq = {}
    for word in words:
        if len(word) > 1:  # 过滤单字词
            word_freq[word] = word_freq.get(word, 0) + 1

    # 将词频数据转换为 pyecharts 所需的格式
    data = list(word_freq.items())

    # 创建词云对象
    wordcloud = (
        WordCloud()
        .add(
            series_name="词云图",
            data_pair=data,
            word_size_range=[10, 50],  # 设置词的大小范围
            shape="circle",  # 设置词云形状，如 "circle", "cardioid", "diamond" 等
        )
        .set_global_opts(
            title_opts=opts.TitleOpts(
                title="Python 词云示例",
                title_textstyle_opts=opts.TextStyleOpts(font_size=24),
            ),
            tooltip_opts=opts.TooltipOpts(is_show=True),  # 启用提示框
        )
    )

    # 渲染生成 HTML 文件
    wordcloud.render("wordcloud.html")


if __name__ == '__main__':
    get_temp()
