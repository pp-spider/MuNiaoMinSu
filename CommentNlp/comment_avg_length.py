import pandas as pd
import json


def process_words(texts: list):
    total = 0
    count = 0
    for i in texts:
        arr = json.loads(i)
        total += len(arr)
        count += 1
    print(total / count)


if __name__ == '__main__':
    datas = pd.read_csv('./data1/train_data.csv', encoding='utf-8')
    reviews = datas['words']
    process_words(list(reviews))
