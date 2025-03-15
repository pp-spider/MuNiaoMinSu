import json
import pandas as pd
import jieba
import re
import random
import jieba.posseg as pseg

# 定义情感词和名词的词性
EMOTIONAL_POS = ["a", "v"]  # 形容词和动词
NOUN_POS = ["n", "ns", "nr"]  # 名词、地名、人名


def change_syno(text_):
    text_ = ''.join(re.findall(r'[\u4e00 -\u9fa5]', text_))
    words = pseg.cut(text_)
    augmented_words = []
    for word, pos in words:
        # 检查是否为情感词或名词
        if pos in EMOTIONAL_POS or pos in NOUN_POS:
            if word in data_json:
                syno_words = data_json[word]
                word = random.choice(syno_words)  # 随机选择一个同义词
        augmented_words.append(word)

    # 重新组合句子
    augmented_sentence = ''.join(augmented_words)
    print("Original Sentence:", text_)
    print("Augmented Sentence:", augmented_sentence)
    return augmented_sentence


if __name__ == '__main__':
    # label = 0
    data = pd.read_csv(f'../../data16/bad_words.csv', encoding='utf-8')
    with open('../../syno/synonyms.json', 'r', encoding='utf-8')as f:
        data_json = json.loads(f.read())
    new_data = pd.DataFrame(columns=["review", "label"])
    try:
        for i in range(0, data.shape[0]):
            new_text = change_syno(data.iloc[i, 0])
            new_data.loc[i] = [new_text, data.iloc[i, 1]]
    except Exception as e:
        print(e)
        new_data.to_csv(f'../../data16/bad_words_.csv', index=False, encoding='utf-8')
    new_data.to_csv(f'../../data16/bad_words_.csv', index=False, encoding='utf-8')