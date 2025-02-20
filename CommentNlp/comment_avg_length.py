import pandas as pd
import jieba


def load_stopwords(stopwords_path):
    with open(stopwords_path, 'r', encoding='utf-8') as f:
        stopwords = set([line.strip() for line in f.readlines()])
    return stopwords


def process_words(texts: list,  stopwords: list):
    total = 0
    count = 0
    for i in texts:
        if isinstance(i, float):
            continue
        words = jieba.lcut(i)
        filtered_words = [word for word in words if word not in stopwords and word.strip()]
        total += len(filtered_words)
        count += 1
    print(total / count)


if __name__ == '__main__':
    stopwords = load_stopwords('./stopwords-master/hit_stopwords.txt')
    datas = pd.read_csv('./data/datas.csv', encoding='utf-8')
    reviews = datas['review']
    process_words(list(reviews), stopwords)
