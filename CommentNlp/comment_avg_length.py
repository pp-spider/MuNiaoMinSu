import pandas as pd
import json
import numpy as np
import jieba
from gensim.utils import mock_data
from scipy import stats

def cut_words(text):
    try:
        # 使用jieba进行分词
        words = jieba.lcut(text)
        # 去除停用词
        filtered_words = [word for word in words if word not in stopwords and word.strip()]
        return len(filtered_words)
    except AttributeError:
        return -1


def process_words(texts):
    length_arr = []
    for i in texts:
        length = cut_words(i)
        if length < 0: continue
        length_arr.append(length)
    data = np.array(length_arr)
    avg = np.mean(data)
    med = np.median(data)
    ma = np.max(data)
    mi = np.min(data)
    mode = stats.mode(length_arr)
    print("平均数：", avg)
    print("中位数：",med)
    print("最大值：", ma)
    print("最小值", mi)
    print("众数：", mode)


def load_stopwords(stopwords_path):
    with open(stopwords_path, 'r', encoding='utf-8') as f:
        stopwords = set([line.strip() for line in f.readlines()])
    return stopwords


if __name__ == '__main__':
    stopwords_path = './stopwords-master/hit_stopwords.txt'
    stopwords = load_stopwords(stopwords_path)
    datas = pd.read_csv('./data/data_2.csv', encoding='utf-8')
    reviews = datas['review']
    process_words(reviews)
