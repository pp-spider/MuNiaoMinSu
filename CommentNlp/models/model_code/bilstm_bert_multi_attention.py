import torch
import torch.nn as nn
import math
import torch.nn.functional as F
from transformers import BertTokenizer, BertModel


# 定义多头自注意力机制
class MultiHeadSelfAttention(nn.Module):
    def __init__(self, model_dim, num_heads):
        super(MultiHeadSelfAttention, self).__init__()
        self.model_dim = model_dim
        self.num_heads = num_heads
        self.head_dim = model_dim // num_heads
        assert model_dim % num_heads == 0, "model_dim 必须能整除 num_heads"

        self.query_projection = nn.Linear(model_dim, model_dim)
        self.key_projection = nn.Linear(model_dim, model_dim)
        self.value_projection = nn.Linear(model_dim, model_dim)
        self.output_projection = nn.Linear(model_dim, model_dim)

    def forward(self, inputs):
        batch_size, seq_length, _ = inputs.shape

        # 计算 Q, K, V
        querys = self.query_projection(inputs).reshape(batch_size, seq_length, self.num_heads, self.head_dim).transpose(
            1, 2)
        keys = self.key_projection(inputs).reshape(batch_size, seq_length, self.num_heads, self.head_dim).transpose(1,
                                                                                                                    2)
        values = self.value_projection(inputs).reshape(batch_size, seq_length, self.num_heads, self.head_dim).transpose(
            1, 2)

        # 计算注意力得分
        attention_scores = torch.matmul(querys, keys.transpose(-2, -1)) / math.sqrt(self.head_dim)
        attention_probs = F.softmax(attention_scores, dim=-1)

        # 加权求和
        attention_output = torch.matmul(attention_probs, values).transpose(1, 2).reshape(batch_size, seq_length,
                                                                                         self.model_dim)

        # 输出投影
        return self.output_projection(attention_output)


class BiLSTMClassifier_Bert_Multi_Attention(nn.Module):
    def __init__(self, input_dim, hidden_dim, output_dim, num_layers, num_heads=2):
        super(BiLSTMClassifier_Bert_Multi_Attention, self).__init__()
        self.name = 'BILSTM_BERT_MULTI_ATTENTION'
        self.tokenizer = BertTokenizer.from_pretrained(r'F:\mu-niao-min-su\CommentNlp\bert-base-chinese')
        self.bert = BertModel.from_pretrained(r'F:\mu-niao-min-su\CommentNlp\bert-base-chinese')
        self.bert_output_dim = self.bert.config.hidden_size
        self.bilstm = nn.LSTM(input_dim, hidden_dim, num_layers, batch_first=True, bidirectional=True)
        self.attention = MultiHeadSelfAttention(hidden_dim * 2 + self.bert_output_dim, num_heads)
        self.fc = nn.Linear(hidden_dim * 2 + self.bert_output_dim, output_dim)  # 输出维度翻倍，因为是双向

    def forward(self, texts, x):
        input_ids, attention_mask = self.preprocess_text(texts)
        input_ids = input_ids.to(self.bert.device)
        attention_mask = attention_mask.to(self.bert.device)
        bert_outputs = self.bert(input_ids=input_ids, attention_mask=attention_mask)
        sequence_output = bert_outputs.last_hidden_state
        bilstm_out, _ = self.bilstm(x)
        combined_out = torch.cat([sequence_output, bilstm_out], dim=-1)
        attention_output = self.attention(combined_out)
        attention_output = attention_output[:, -1, :]
        logits = self.fc(attention_output)
        return logits

    def get_name(self):
        return self.name

    def preprocess_text(self, texts):
        # 对输入文本进行预处理，生成input_ids和attention_mask
        encoding = self.tokenizer(
            texts,
            padding="max_length",
            truncation=True,
            return_tensors='pt',
            max_length=64
        )
        input_ids = encoding['input_ids']
        attention_mask = encoding['attention_mask']
        return input_ids, attention_mask
