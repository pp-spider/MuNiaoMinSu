import json
import re
import pandas as pd
import jieba
from gensim.models import Word2Vec
import numpy as np
from sklearn.model_selection import train_test_split


# 1. 读取CSV文件
def load_data(file_path):
    # 假设CSV文件有两列：'review'（评论文本）和'label'（情感标签）
    data = pd.read_csv(file_path, encoding='utf-8')
    return data


# 2. 加载停用词
def load_stopwords(stopwords_path):
    with open(stopwords_path, 'r', encoding='utf-8') as f:
        stopwords = set([line.strip() for line in f.readlines()])
    return stopwords


# 3. 分词并去除停用词
def preprocess_text(text, stopwords):
    try:
        # 匹配中文汉字
        text = ''.join(re.findall(r'[\u4e00 -\u9fa5]', text))
        # 使用jieba进行分词
        words = jieba.lcut(text)
        # 去除停用词
        filtered_words = [word for word in words if word not in stopwords and word.strip()]
    except AttributeError:
        print(text)
        return []
    return filtered_words


def preprocess_text_1(text, stopwords):
    try:
        # 匹配中文汉字
        text = ''.join(re.findall(r'[\u4e00 -\u9fa5]', text))
        # 使用jieba进行分词
        words = jieba.lcut(text)
        # 去除停用词
        filtered_words = [word for word in words if word not in stopwords and word.strip()]
    except AttributeError:
        print(text)
        return []
    return ''.join(filtered_words)


# 4. 构建数据集
def build_dataset(data, stopwords):
    # 对每条评论进行分词和去停用词
    data = data.dropna(subset=['review'])
    data['words'] = data['review'].apply(lambda x: preprocess_text(x, stopwords))
    data['review'] = data['review'].apply(lambda x: preprocess_text_1(x, stopwords))
    return data


# 5. 构建词向量模型
def build_word2vec_model(data, vector_size=100, window=5, min_count=1):
    # 提取所有分词后的文本
    sentences = data['words'].tolist()
    # 训练Word2Vec模型
    model = Word2Vec(sentences=sentences, vector_size=vector_size, window=window, min_count=min_count, workers=4)
    return model


# 6. 将文本转换为词向量
def text_to_vectors(data, model):
    # 初始化词向量矩阵
    vectors = []
    for words in data['words']:
        word_vectors = [model.wv[word] for word in words if word in model.wv]
        if word_vectors:
            vectors.append(np.mean(word_vectors, axis=0))  # 取平均值作为文本的向量表示
        else:
            vectors.append(np.zeros(model.vector_size))  # 如果没有词向量，则用零向量填充
    return np.array(vectors)


# 7. 划分训练集和测试集
def split_train_test(data, test_size=0.2, random_state=42):
    X_train, X_test, y_train, y_test = train_test_split(
        data['words'], data['label'], test_size=test_size, random_state=random_state,
    )
    return X_train, X_test, y_train, y_test


# 主程序
if __name__ == "__main__":
    # 文件路径
    csv_file_path = '../../data18/total_words.csv'  # 替换为你的CSV文件路径
    stopwords_path = '../../stopwords-master/hit_stopwords.txt'  # 替换为你的停用词文件路径

    # 加载数据和停用词
    data = load_data(csv_file_path)
    stopwords = load_stopwords(stopwords_path)

    # 构建数据集
    data = build_dataset(data, stopwords)

    # 构建词向量模型
    word2vec_model = build_word2vec_model(data)

    # 将文本转换为词向量
    # vectors = text_to_vectors(data, word2vec_model)

    X_train, X_test, y_train, y_test = split_train_test(data)

    data['words'] = data['words'].apply(lambda x: json.dumps(x, ensure_ascii=False))


    # 输出结果
    # 输出结果
    print("训练集词向量矩阵形状:", X_train.shape)
    print("测试集词向量矩阵形状:", X_test.shape)
    print("训练集标签形状:", y_train.shape)
    print("测试集标签形状:", y_test.shape)
    # 保存词向量模型
    word2vec_model.save("../../data18/word2vec_model.bin")

    train_data = pd.DataFrame({'review': data['review'][y_train.index], 'words': data['words'][y_train.index], 'label': y_train})
    test_data = pd.DataFrame({'review': data['review'][y_test.index], 'words': data['words'][y_test.index], 'label': y_test})
    train_data.to_csv("../../data18/train_data.csv", index=False, encoding='utf-8')
    test_data.to_csv("../../data18/test_data.csv", index=False, encoding='utf-8')
