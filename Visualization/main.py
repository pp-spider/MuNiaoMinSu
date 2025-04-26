import json
import os
import time

from crawler import run_crawler
from flask import Flask, render_template, jsonify, request, Response, send_file, stream_with_context
from Visualization.core.data_pro import *
from pyecharts.charts import Bar, Line, Pie, Map
from LoginWeb.main import api_crawl, get_flag, set_flag


labels, comment_rate = get_sentiment_data_()

app = Flask(__name__)


@app.route('/')
def index():
    return render_template('index.html')


# 民宿数量、价格分析
@app.route('/prices')
def prices():
    resp = get_price_min_avg_max()
    return_dict = {
        'total': resp[0],
        'max': resp[1],
        'min': resp[2],
        'avg': resp[3],

    }
    return return_dict


#
@app.route('/sentiments')
def sentiments():
    # labels, comment_rate = get_sentiment_data()
    return {"labels": labels, "comment_rate": comment_rate}


@app.route('/roomtype')
def roomtype():
    resp = get_pop_top_4_avg_price()
    return resp


@app.route('/mapdistribution')
def mapdistribution():
    resp = get_top_4_province_avg_price()
    return resp


@app.route('/chart1')
def chart1():
    resp = get_price_range_count()
    x_ = [str(i[0]) for i in resp]
    y_ = [int(i[1]) for i in resp]

    chart1 = Line(
        init_opts=opts.InitOpts(width='650px', height='330px', is_horizontal_center=True, js_host='../static/'))
    chart1.add_xaxis(x_)
    chart1.add_yaxis('民宿数量', y_)
    chart1.set_global_opts(
        title_opts=opts.TitleOpts(title='房价区间数量统计'),
        tooltip_opts=opts.TooltipOpts(trigger='axis', axis_pointer_type='cross'),
        legend_opts=opts.LegendOpts(pos_top="top", pos_left='right'),
        xaxis_opts=opts.AxisOpts(name='价格/元'),
        yaxis_opts=opts.AxisOpts(name='民宿数量')
    )
    chart1.set_series_opts(label_opts=opts.LabelOpts(is_show=False))
    return chart1.render_embed()


@app.route('/chart2')
def chart2():
    resp = get_room_type_rate()
    chart2 = Pie(
        init_opts=opts.InitOpts(width='650px', height='330px', is_horizontal_center=True, js_host='../static/'))
    chart2.add(
        '民宿类型',
        resp,
        radius=['40%', '70%'],
    )
    chart2.set_global_opts(title_opts=opts.TitleOpts(title='名宿类型人气Top分布占比'),
                           legend_opts=opts.LegendOpts(type_="scroll", pos_left='right', orient="vertical"))
    chart2.set_series_opts(tooltip_opts=opts.TooltipOpts(trigger='item', formatter='{a} <br/>{b}: {c} ({d}%)'))
    chart2_html = chart2.render_embed()
    return chart2_html


@app.route('/chart3')
def chart3():
    resp = get_room_map_data()
    chart3 = Map(
        init_opts=opts.InitOpts(width='650px', height='330px', is_horizontal_center=True, js_host='../static/'))
    chart3.add(
        '民宿分布',
        resp,
        'china',
    )
    chart3.set_global_opts(
        title_opts=opts.TitleOpts(title='民宿地域分布'),
        visualmap_opts=opts.VisualMapOpts(max_=3000, is_piecewise=True, split_number=6,
                                          range_color=[
                                              "#ffeedd",  # 浅黄色
                                              "#ffcc99",  # 橙黄色
                                              "#ff9966",  # 橙色
                                              "#ff6633",  # 深橙色
                                              "#ff3300"  # 深红色
                                          ]),
        legend_opts=opts.LegendOpts(pos_top="top", pos_left='right'),
    )
    chart3.set_series_opts(label_opts=opts.LabelOpts(is_show=False, ),
                           itemstyle_opts=opts.ItemStyleOpts(color='transparent'))
    chart3_html = chart3.render_embed()
    return chart3_html


@app.route('/chart4')
def chart4():
    # labels, comment_rate = get_sentiment_data()
    total_comment = labels['positive'] + labels['negative']
    positive = round(labels['positive'] / total_comment * 100, 2)
    negative = round(labels['negative'] / total_comment * 100, 2)
    # 图表4: 评论情感分析柱状图
    chart4 = Bar(
        init_opts=opts.InitOpts(width='650px', height='330px', is_horizontal_center=True, js_host='../static/'))
    chart4.add_xaxis(['正面评价', '负面评价'])
    chart4.add_yaxis('占比', [positive, negative])
    chart4.set_global_opts(
        title_opts=opts.TitleOpts(title='评论情感分析'),
        yaxis_opts=opts.AxisOpts(name='百分比 (%)'),
        legend_opts=opts.LegendOpts(pos_top="top", pos_left='right')
    )
    chart4.set_series_opts(label_opts=opts.LabelOpts(is_show=False))
    return chart4.render_embed()


@app.route('/analyze_sentiment', methods=["POST"])
def sentiment():
    data = request.json
    comment = data.get('comment', '')
    model = data.get('model', '')
    print(data)
    text, sentiment, words = valid_data(str(comment).strip(), model)
    sentiment_ = ['negative', 'positive']

    return jsonify({'sentiment': sentiment_[sentiment], 'text': text, 'words': words})


@app.route('/generate/<label>')
def generate(label):
    img_io = get_word_cloud(int(label))
    return send_file(img_io, mimetype='image/png')


@app.route('/models/results')
def mdoels_res():
    jsons = [i for i in os.listdir('../CommentNlp/results') if 'json' in i]
    result_json = []
    for i in jsons:
        with open(f'../CommentNlp/results/{i}', 'r', encoding='utf-8') as f:
            json_obj = json.loads(f.read())
            result_json.append(json_obj)
    return json.dumps(result_json, ensure_ascii=False)





@app.route('/data/crawl/start', methods=["POST"])   # methods=["POST"]
def crawl_start():
    if get_flag():  # 为True有正在运行的任务，设置为false值结束该任务，然后执行新的任务
        set_flag(False)
        time.sleep(2)
    data = request.json
    province = data.get("province", "")
    print(province)
    return Response(stream_with_context(api_crawl([province])), mimetype='text/event-stream')


@app.route('/data/crawl/stop')   # methods=["POST"]
def crawl_stop():
    set_flag(False)
    return "关闭成功"


if __name__ == '__main__':
    app.run()
