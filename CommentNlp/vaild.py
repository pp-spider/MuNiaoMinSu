import torch.nn as nn
import torch
import numpy as np
import jieba
from gensim.models import Word2Vec

label_dict = {
    '1': '正面情绪',
    '0': '负面情绪'
}


class LSTMClassifier(nn.Module):
    def __init__(self, input_dim, hidden_dim, output_dim, num_layers=2):
        super(LSTMClassifier, self).__init__()
        self.lstm = nn.LSTM(input_dim, hidden_dim, num_layers, batch_first=True)
        self.fc = nn.Linear(hidden_dim, output_dim)

    def forward(self, x):
        # x 的形状: (batch_size, seq_len, input_dim)
        lstm_out, _ = self.lstm(x)  # lstm_out 的形状: (batch_size, seq_len, hidden_dim)
        lstm_out = lstm_out[:, -1, :]  # 取最后一个时间步的输出
        out = self.fc(lstm_out)  # 全连接层
        return out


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

    text_tensor = torch.tensor(word_vectors, dtype=torch.float32)

    return text_tensor



def vaild(text: str, stop_words, seq_len):
    inputs = text_to_vec(process_words(text, stop_words), seq_len)
    model.eval()
    with torch.no_grad():
        inputs = inputs.unsqueeze(0)
        outputs = model(inputs)
        _, predicted = torch.max(outputs, 1)
    return label_dict[str(predicted.item())]


def load_stopwords(stopwords_path):
    with open(stopwords_path, 'r', encoding='utf-8') as f:
        stopwords = set([line.strip() for line in f.readlines()])
    return stopwords


if __name__ == '__main__':
    # 加载 Word2Vec 模型
    word2vec_model = Word2Vec.load("word2vec_model.bin")

    input_dim = word2vec_model.vector_size
    hidden_dim = 128
    output_dim = 2  # 假设是二分类问题
    seq_len = 100

    model = LSTMClassifier(input_dim, hidden_dim, output_dim)
    model.load_state_dict(torch.load('./models/model.pth'))

    stopwords = load_stopwords('./stopwords-master/hit_stopwords.txt')
    s = ''
    resp = vaild(s, stopwords, seq_len)
    print(s, resp)