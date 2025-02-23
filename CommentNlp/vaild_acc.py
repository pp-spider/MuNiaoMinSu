import torch
import numpy as np
import jieba
from gensim.models import Word2Vec
from configs import args
import pandas as pd
from lstm import LSTMClassifier
from bilstm import BiLSTMClassifier


label_dict = {
    '2': '中性情绪',
    '1': '正面情绪',
    '0': '负面情绪'
}


def process_words(text: str,  stopwords: list):
    words = jieba.lcut(text)
    filtered_words = [word for word in words if word not in stopwords and word.strip()]
    return filtered_words


def text_to_vec(words: list, seq_len):
    word_vectors = [word2vec_model.wv[word] for word in words if word in word2vec_model.wv]

    # 如果没有词向量，则用零向量填充
    if not word_vectors:
        word_vectors = [np.zeros(word2vec_model.vector_size)]

        # 如果句子长度不足 seq_len，用零向量填充
    if len(word_vectors) < seq_len:
        word_vectors += [np.zeros(word2vec_model.vector_size)] * (seq_len - len(word_vectors))
    # 如果句子长度超过 seq_len，截断
    else:
        word_vectors = word_vectors[:seq_len]

    word_vectors_np = np.array(word_vectors)
    text_tensor = torch.tensor(word_vectors_np, dtype=torch.float32)

    return text_tensor



def vaild(text: str, stop_words, seq_len):
    inputs = text_to_vec(process_words(text, stop_words), seq_len)
    model.eval()
    with torch.no_grad():
        inputs = inputs.unsqueeze(0)
        outputs = model(inputs)
        _, predicted = torch.max(outputs, 1)
    return predicted.item()


def load_stopwords(stopwords_path):
    with open(stopwords_path, 'r', encoding='utf-8') as f:
        stopwords = set([line.strip() for line in f.readlines()])
    return stopwords


if __name__ == '__main__':
    data_0 = pd.read_csv('./data/data_0.csv', encoding='utf-8')
    data_1 = pd.read_csv('./data/data_1_2000.csv', encoding='utf-8')
    data_2 = pd.read_csv('./data/data_2.csv', encoding='utf-8')


    all_data = [data_0, data_1, data_2]
    # 加载 Word2Vec 模型
    word2vec_model = Word2Vec.load(args['w2v_model'])

    input_dim = word2vec_model.vector_size
    hidden_dim = args['hidden_dim']
    output_dim = args['output_dim']
    seq_len = args['sql_len']

    # model = LSTMClassifier(input_dim, hidden_dim, output_dim)
    model = BiLSTMClassifier(input_dim, hidden_dim, output_dim, args["num_layers"])
    model.load_state_dict(torch.load('./models/model_BILSTM_0.001_128_label_3_1_2025-02-23-16-50-11_cuda.pth'))
    stopwords = load_stopwords(args['stop_words'])
    for i in range(3):
        count = 0
        total = 0
        for j in all_data[i].values:
            try:
                resp = vaild(j[0], stopwords, seq_len)
            except AttributeError:
                print(j)
                print(count)
                exit()
            if resp == j[1]:
                total += 1
            # else:
                # print(j[0], resp)
            count += 1
        print(f"该数据集准确率：{total/count: .2f}%")
        print()