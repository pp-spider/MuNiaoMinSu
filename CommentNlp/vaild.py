import torch
import numpy as np
import jieba
from gensim.models import Word2Vec
from configs import args
from models.model_code.bilstm import BiLSTMClassifier
from models.model_code.bilstm_attention import BiLSTMClassifier_Attention
from models.model_code.bilstm_multi_attention import BiLSTMClassifier_Multi_Attention
from models.model_code.bilstm_bert_multi_attention import BiLSTMClassifier_Bert_Multi_Attention
import pandas as pd
import re
from LoginWeb.ToMysql import Mslq
import json

label_dict = {
    '1': '正面情绪',
    '0': '负面情绪'
}


def process_words(text: str,  stopwords: list):
    words = jieba.lcut(text)
    filtered_words = [word for word in words if word not in stopwords and word.strip()]
    return ''.join(filtered_words), filtered_words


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
    text_ = ''.join(re.findall(r'[\u4e00 -\u9fa5]', text)).strip()
    text_, words = process_words(text_, stop_words)
    inputs = text_to_vec(words, seq_len)
    model.eval()
    with torch.no_grad():
        inputs = inputs.unsqueeze(0)
        if 'BERT' in model.get_name():
            outputs = model([text_], inputs)
        else:
            outputs = model(inputs)
        _, predicted = torch.max(outputs, 1)
    return text, predicted.item()


def load_stopwords(stopwords_path):
    with open(stopwords_path, 'r', encoding='utf-8') as f:
        stopwords = set([line.strip() for line in f.readlines()])
    return stopwords


def test_test_data():
    datas = pd.read_csv('./data18/test_data.csv')
    count = 0
    point = 0
    label_0 = {'0': 0, '1': 0}
    label_1 = {'0': 0, '1': 0}
    for i in range(datas.shape[0]):
        text = datas.iloc[i, 0]
        label = datas.iloc[i, 2]
        # label = datas.iloc[i, 1]
        _, resp = vaild(text, stopwords, seq_len)
        if resp == label:
            point += 1
        else:
            if label == 0:
                print(text)
        if label == 0:
            label_0[str(resp)] += 1
        if label == 1:
            label_1[str(resp)] += 1
        count += 1
    print(f"准确率：{point / count: .2f}")
    print("标签0：{0} 准确率：{1}".format(label_0, label_0['0'] / sum(label_0.values())))
    print("标签1：{0} 准确率：{1}".format(label_1, label_1['1'] / sum(label_1.values())))


def valid_sql_data():
    msql = Mslq()
    conn = msql.connect()
    cursor = conn.cursor()
    sql = """
    SELECT
        comment
    FROM homestay
    WHERE JSON_LENGTH(`comment`)!=0
    """
    cursor.execute(sql)
    result = cursor.fetchall()
    cursor.close()
    conn.close()
    for i in result:
        for j in json.loads(i[0]):
            text, label = vaild(j, stopwords, seq_len)
            if label == 0:
                print(text, label_dict[str(label)])


def valid_data(text):
    text, resp = vaild(text, stopwords, seq_len)
    print(label_dict[str(resp)])


if __name__ == '__main__':
    # 加载 Word2Vec 模型
    word2vec_model = Word2Vec.load(args['w2v_model'])

    input_dim = word2vec_model.vector_size
    hidden_dim = args['hidden_dim']
    output_dim = args['output_dim']
    seq_len = args['sql_len']

    # model = BiLSTMClassifier(input_dim, hidden_dim, output_dim, args['num_layers'])
    # model = BiLSTMClassifier_Attention(input_dim, hidden_dim, output_dim, args['num_layers'])
    # model = BiLSTMClassifier_Multi_Attention(input_dim, hidden_dim, output_dim, args['num_layers'])
    model = BiLSTMClassifier_Bert_Multi_Attention(input_dim, hidden_dim, output_dim, args['num_layers'])
    model.load_state_dict(torch.load('./models/model_BILSTM_BERT_MULTI_ATTENTION_0.001_128_label_2_1_2025-04-09-22-10-22_32_cuda.pth'))

    stopwords = load_stopwords(args['stop_words'])

    # test_test_data()

    valid_data('很方便，距离游乐园北门很静，到北门不开，所以很安静。到动物园和游乐园其他门也很方便，网约车都很方便。房间相当宽敞，干净，封闭小区，也很安全。')

    # valid_sql_data()