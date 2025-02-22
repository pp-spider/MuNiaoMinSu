import torch.nn as nn


class BiLSTMClassifier(nn.Module):
    def __init__(self, input_dim, hidden_dim, output_dim, num_layers=1):
        super(BiLSTMClassifier, self).__init__()
        self.name = 'BILSTM'
        self.bilstm = nn.LSTM(input_dim, hidden_dim, num_layers, batch_first=True, bidirectional=True)
        self.fc = nn.Linear(hidden_dim * 2, output_dim)  # 输出维度翻倍，因为是双向

    def forward(self, x):
        # x 的形状: (batch_size, seq_len, input_dim)
        bilstm_out, _ = self.bilstm(x)  # bilstm_out 的形状: (batch_size, seq_len, hidden_dim * 2)
        bilstm_out = bilstm_out[:, -1, :]  # 取最后一个时间步的输出，形状为 (batch_size, hidden_dim * 2)
        out = self.fc(bilstm_out)  # 全连接层
        return out


    def get_name(self):
        return self.name
