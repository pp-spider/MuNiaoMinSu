import torch
import torch.nn as nn
import torch.nn.functional as F


# 定义注意力机制
class Attention(nn.Module):
    def __init__(self, hidden_size):
        super(Attention, self).__init__()
        self.hidden_size = hidden_size
        self.att_weights = nn.Linear(hidden_size, 1)

    def forward(self, lstm_outputs):
        # lstm_outputs: (batch_size, seq_length, hidden_size * 2)
        # 计算注意力权重
        weights = self.att_weights(lstm_outputs).squeeze(-1)  # (batch_size, seq_length)
        weights = F.softmax(weights, dim=1).unsqueeze(1)  # (batch_size, 1, seq_length)
        # 加权求和
        weighted = torch.bmm(weights, lstm_outputs)  # (batch_size, 1, hidden_size * 2)
        return weighted.squeeze(1)  # (batch_size, hidden_size * 2)


class BiLSTMClassifier_Attention(nn.Module):
    def __init__(self, input_dim, hidden_dim, output_dim, num_layers):
        super(BiLSTMClassifier_Attention, self).__init__()
        self.name = 'BILSTM_ATTTENTION'
        self.bilstm = nn.LSTM(input_dim, hidden_dim, num_layers, batch_first=True, bidirectional=True)
        self.attention = Attention(hidden_dim * 2)
        self.fc = nn.Linear(hidden_dim * 2, output_dim)  # 输出维度翻倍，因为是双向

    def forward(self, x):
        # x 的形状: (batch_size, seq_len, input_dim)
        bilstm_out, _ = self.bilstm(x)  # bilstm_out 的形状: (batch_size, seq_len, hidden_dim * 2)
        weighted = self.attention(bilstm_out)
        out = self.fc(weighted)  # 全连接层
        return out


    def get_name(self):
        return self.name
