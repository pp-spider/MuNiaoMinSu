from flask import Flask, render_template, jsonify, request
from pyecharts.charts import Line, Pie, Map, Bar
from pyecharts import options as opts
from pyecharts.commons.utils import JsCode
import random
from CommentNlp.valid_api import valid_data


app = Flask(__name__)


@app.route('/')
def index():
    return render_template('homestay.html')


@app.route('/chart1')
def chart1():
    chart1 = Line(init_opts=opts.InitOpts(width='650px', height='330px', is_horizontal_center=True, js_host='../static/'))
    chart1.add_xaxis(['1月', '2月', '3月', '4月', '5月', '6月'])
    chart1.add_yaxis('预订数', [120, 132, 101, 134, 90, 230])
    chart1.add_yaxis('收益', [12000, 13200, 10100, 13400, 9000, 23000], yaxis_index=1)
    chart1.extend_axis(yaxis=opts.AxisOpts(name='收益', type_='value', position='right'))
    chart1.set_global_opts(
        title_opts=opts.TitleOpts(title='核心指标趋势'),
        yaxis_opts=opts.AxisOpts(name='预订数'),
        tooltip_opts=opts.TooltipOpts(trigger='axis', axis_pointer_type='cross')
    )
    chart1.set_series_opts(label_opts=opts.LabelOpts(is_show=False))
    return chart1.render_embed()


@app.route('/chart2')
def chart2():
    chart2 = Pie(init_opts=opts.InitOpts(width='650px', height='330px', is_horizontal_center=True, js_host='../static/'))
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
    chart2.set_global_opts(title_opts=opts.TitleOpts(title='预订来源分布'))
    chart2.set_series_opts(tooltip_opts=opts.TooltipOpts(trigger='item', formatter='{a} <br/>{b}: {c} ({d}%)'))
    chart2_html = chart2.render_embed()
    return chart2_html


@app.route('/chart3')
def chart3():
    chart3 = Map(init_opts=opts.InitOpts(width='650px', height='330px', is_horizontal_center=True, js_host='../static/'))
    chart3.add(
        '客人来源',
        [['北京', 120], ['上海', 230], ['广州', 180], ['深圳', 150], ['成都', 100]],
        'china'
    )
    chart3.set_global_opts(
        title_opts=opts.TitleOpts(title='客人地域分布'),
        visualmap_opts=opts.VisualMapOpts(max_=200, is_piecewise=True)
    )
    chart3.set_series_opts(label_opts=opts.LabelOpts(is_show=False))
    chart3_html = chart3.render_embed()
    return chart3_html


@app.route('/chart4')
def chart4():
    # 图表4: 评论情感分析柱状图
    chart4 = Bar(init_opts=opts.InitOpts(width='650px', height='330px', is_horizontal_center=True, js_host='../static/'))
    chart4.add_xaxis(['正面评价', '中性评价', '负面评价'])
    chart4.add_yaxis('占比', [72, 18, 10])
    chart4.set_global_opts(
        title_opts=opts.TitleOpts(title='评论情感分析'),
        yaxis_opts=opts.AxisOpts(name='百分比 (%)')
    )
    return chart4.render_embed()


@app.route('/analyze_sentiment', methods=["POST"])
def sentiment():
    data = request.json
    comment = data.get('comment', '')
    text, sentiment = valid_data(str(comment).strip())
    sentiment_ = ['negative', 'positive', 'neutral']

    return jsonify({'sentiment': sentiment_[sentiment], 'text': text})


if __name__ == '__main__':
    app.run(debug=True)