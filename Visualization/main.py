from flask import Flask, render_template, jsonify, request, Response, send_file
from Visualization.core.data_pro import *
from pyecharts.charts import Bar, Line, Pie, Map
import io

labels, comment_rate = get_sentiment_data()

# labels = {
#         'positive': 0,
#         'negative': 0,
#         'neutral': 0
#     }
# comment_rate = 0

app = Flask(__name__)


@app.route('/')
def index():
    return render_template('homestay.html')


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


@app.route('/sentiments')
def sentiments():
    # labels, comment_rate = get_sentiment_data()
    return {"labels": labels, "comment_rate": comment_rate}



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
    chart2 = Pie(
        init_opts=opts.InitOpts(width='650px', height='330px', is_horizontal_center=True, js_host='../static/'))
    chart2.add(
        '预订来源',
        [['线上平台', 55], ['线下渠道', 35], ['其他', 10]],
        radius=['40%', '70%'],
        label_opts=opts.LabelOpts(
            position='outside',
            formatter='{a|{a}}{ab|}\n{hr|}\n {b|{b}: }{c}  {d}%',
            background_color='#eee',
            border_width=1,
            border_radius=4,
            rich={
                'a': {'color': '#999', 'lineHeight': 22, 'align': 'center'},
                'ab': {'color': '#333', 'lineHeight': 22, 'align': 'center'},
                'hr': {'borderColor': '#aaa', 'width': '100%', 'borderWidth': 0.5, 'height': 0},
                'b': {'fontSize': 14, 'lineHeight': 33}
            }
        )
    )
    chart2.set_global_opts(title_opts=opts.TitleOpts(title='预订来源分布'), legend_opts=opts.LegendOpts(pos_top="top", pos_left='right'))
    chart2.set_series_opts(tooltip_opts=opts.TooltipOpts(trigger='item', formatter='{a} <br/>{b}: {c} ({d}%)'))
    chart2_html = chart2.render_embed()
    return chart2_html


@app.route('/chart3')
def chart3():
    chart3 = Map(
        init_opts=opts.InitOpts(width='650px', height='330px', is_horizontal_center=True, js_host='../static/'))
    chart3.add(
        '客人来源',
        [['北京', 120], ['上海', 230], ['广州', 180], ['深圳', 150], ['成都', 100]],
        'china'
    )
    chart3.set_global_opts(
        title_opts=opts.TitleOpts(title='客人地域分布'),
        visualmap_opts=opts.VisualMapOpts(max_=200, is_piecewise=True),
        legend_opts=opts.LegendOpts(pos_top="top", pos_left='right'),
    )
    chart3.set_series_opts(label_opts=opts.LabelOpts(is_show=False))
    chart3_html = chart3.render_embed()
    return chart3_html


@app.route('/chart4')
def chart4():
    # labels, comment_rate = get_sentiment_data()
    total_comment = labels['positive'] + labels['negative'] + labels['neutral']
    positive = round(labels['positive'] / total_comment * 100, 2)
    negative = round(labels['negative'] / total_comment * 100, 2)
    neutral = round(labels['neutral'] / total_comment * 100, 2)
    # 图表4: 评论情感分析柱状图
    chart4 = Bar(
        init_opts=opts.InitOpts(width='650px', height='330px', is_horizontal_center=True, js_host='../static/'))
    chart4.add_xaxis(['正面评价', '中性评价', '负面评价'])
    chart4.add_yaxis('占比', [positive, neutral, negative])
    chart4.set_global_opts(
        title_opts=opts.TitleOpts(title='评论情感分析'),
        yaxis_opts=opts.AxisOpts(name='百分比 (%)'),
        legend_opts=opts.LegendOpts(pos_top="top", pos_left='right')
    )
    chart4.set_series_opts(label_opts=opts.LabelOpts(is_show=False))
    return chart4.render_embed()


@app.route('/chart5')
def chart5():
    resp = get_price_range_count()
    x_ = [str(i[0]) for i in resp]
    y_ = [int(i[1]) for i in resp]

    chart1 = Line(
        init_opts=opts.InitOpts(width='800px', height='500px', is_horizontal_center=True, js_host='../static/'))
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


@app.route('/analyze_sentiment', methods=["POST"])
def sentiment():
    data = request.json
    comment = data.get('comment', '')
    text, sentiment, words = valid_data(str(comment).strip())
    sentiment_ = ['negative', 'positive', 'neutral']

    return jsonify({'sentiment': sentiment_[sentiment], 'text': text, 'words': words})


@app.route('/generate/<label>')
def generate(label):
    img_io = get_word_cloud(int(label))
    return send_file(img_io, mimetype='image/png')


if __name__ == '__main__':
    app.run()
