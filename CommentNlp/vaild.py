import torch
import numpy as np
import jieba
from gensim.models import Word2Vec
from configs import args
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
    return label_dict[str(predicted.item())]


def load_stopwords(stopwords_path):
    with open(stopwords_path, 'r', encoding='utf-8') as f:
        stopwords = set([line.strip() for line in f.readlines()])
    return stopwords


if __name__ == '__main__':
    # 加载 Word2Vec 模型
    word2vec_model = Word2Vec.load(args['w2v_model'])

    input_dim = word2vec_model.vector_size
    hidden_dim = args['hidden_dim']
    output_dim = args['output_dim']
    seq_len = args['sql_len']

    # model = LSTMClassifier(input_dim, hidden_dim, output_dim)
    model = BiLSTMClassifier(input_dim, hidden_dim, output_dim)
    model.load_state_dict(torch.load('./models/model_BILSTM_0.001_128_label_3.pth'))

    stopwords = load_stopwords(args['stop_words'])

    from LoginWeb.ToMysql import Mslq
    import json
    import re

    msql = Mslq()
    conn = msql.connect()
    cursor = conn.cursor()
    sql = """
    SELECT
        comment
    FROM homestay_new
    WHERE JSON_LENGTH(`comment`)!=0
    """
    cursor.execute(sql)
    result = cursor.fetchall()
    cursor.close()
    conn.close()
    for i in result:
        j_arr = json.loads(i[0])
        for j in j_arr:
            text_without_newlines = re.sub(r"\s+", "", j)
            resp = vaild(text_without_newlines, stopwords, seq_len)
            print(text_without_newlines, resp)