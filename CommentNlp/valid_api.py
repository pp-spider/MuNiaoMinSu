import torch
import numpy as np
import jieba
from gensim.models import Word2Vec
from CommentNlp.configs import args_vaild
from CommentNlp.models.model_code.bilstm_multi_attention import BiLSTMClassifier_Multi_Attention
from CommentNlp.models.model_code.bilstm import BiLSTMClassifier
from CommentNlp.models.model_code.bilstm_bert_multi_attention import BiLSTMClassifier_Bert_Multi_Attention
import re


label_dict = {
    '1': '正面情绪',
    '0': '负面情绪'
}



def load_stopwords(stopwords_path):
    with open(stopwords_path, 'r', encoding='utf-8') as f:
        stopwords = set([line.strip() for line in f.readlines()])
    return stopwords


# 加载 Word2Vec 模型
word2vec_model = Word2Vec.load(args_vaild['w2v_model'])
input_dim = word2vec_model.vector_size
hidden_dim = args_vaild['hidden_dim']
output_dim = args_vaild['output_dim']
seq_len = args_vaild['sql_len']
stopwords = load_stopwords(args_vaild['stop_words'])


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



def vaild(text: str, stop_words, seq_len, model):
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
    return text, predicted.item(), words



def valid_data(text, model_name):
    if model_name == 'bilstm':
        model = BiLSTMClassifier(input_dim, hidden_dim, output_dim, args_vaild['num_layers'])
        model.load_state_dict(torch.load(
            r'F:\mu-niao-min-su\CommentNlp\models\model_BILSTM_0.001_128_label_2_1_2025-04-09-21-36-04_32_cuda.pth'))
    elif model_name == 'bilstma':
        model = BiLSTMClassifier_Multi_Attention(input_dim, hidden_dim, output_dim, args_vaild['num_layers'])
        model.load_state_dict(torch.load(
            r'F:\mu-niao-min-su\CommentNlp\models\model_BILSTM_MULTI_ATTENTION_0.001_128_label_2_1_2025-04-09-15-16-38_32_cuda.pth'))
    else:
        print(model_name)
        model = BiLSTMClassifier_Bert_Multi_Attention(input_dim, hidden_dim, output_dim, args_vaild['num_layers'])
        print('b')
        model.load_state_dict(torch.load(
            r'F:\mu-niao-min-su\CommentNlp\models\model_BILSTM_BERT_MULTI_ATTENTION_0.001_128_label_2_1_2025-04-09-22-10-22_32_cuda.pth'))
        print(model.get_name())

    _, resp, words = vaild(text, stopwords, seq_len, model)
    return text, resp, words

