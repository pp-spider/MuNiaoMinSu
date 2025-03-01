import time
from typing import TextIO
from openai import OpenAI
import json

# 设置 API 密钥和请求参数
api_key = "sk-YHjagxLOiAhtSQW8K737FeBIRgCBqfNL0h2nkjzDUNwCnlE6"
model = "moonshot-v1-8k"
url = "https://api.moonshot.cn/v1"  # 示例 API 地址，具体地址请参考官方文档

system_prompt = """
现在有一个评论情感分析打标签的任务：
数据是民宿酒店评论数据
标签：正面是1、负面是0、中性是2
样例：
    很好！房东回复很快，淋浴头固定的那里坏了说了一下马上就弄好了，房间也很不错！  1
    设施旧，和照片差距大，房顶发霉，墙纸卷起来，是蓝色的沙发，不够整洁，毛巾灰色的，有灰尘味。   0
    入住前建议问房东要一下实际图片（平台备注房源多，图片可能有出入），公寓户型相同，但装修效果大不相同，我们入住的装修和平台图片完全不一样，特别是卫生间，淋浴房里面放了马桶，洗澡马桶会湿（这一点比较隔应），其他还好。房子性价比高，周边商圈不错，楼下就有便利店，卫生状况可以。房东挺热情。   2

一次用户会提供50条评论的数组，请你一一回答

请使用如下 JSON 格式输出你的回复：
{
    "results": [[评论信息, 标签],[评论信息, 标签]],
}
"""

client = OpenAI(
    api_key=api_key,  # 在这里将 MOONSHOT_API_KEY 替换为你从 Kimi 开放平台申请的 API Key
    base_url=url,
)

with open('../../data/Words.txt', 'r', encoding='utf-8') as f:
    words_list = f.read().strip().split('\n')


def label(msg):
    completion = client.chat.completions.create(
        model="moonshot-v1-8k",
        messages=[
            {'role': "system", 'content': system_prompt},
            {"role": "user", "content": msg}
        ],
        temperature=0.6,
    )
    return completion.choices[0].message.content


def write_text(comments, ff: TextIO):
    for i in comments:
        ff.write(i[0] + "**##" + str(i[1]) + "\n")
        print(i[0] + "**##" + str(i[1]))


def run():
    split_length = 5
    ff = open('./data/label_words.txt', 'a', encoding='utf-8')
    for i in range(3000, len(words_list), split_length):
        group = words_list[i:i + split_length]
        text = json.dumps(group, ensure_ascii=False)
        content = ''
        try:
            content = label(text)
            resp_json = json.loads(content)['results']
        except Exception as e:
            if "results" in content:
                text_process = content[content.index('{'):content.index('}') + 1]
                try:
                    resp_json = json.loads(text_process)['results']
                except Exception as e:
                    print(text_process)
                    exit()
            else:
                exit()
        write_text(resp_json, ff)
        ff.flush()
    ff.close()


if __name__ == '__main__':
    run()
