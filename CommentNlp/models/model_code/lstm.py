import torch.nn as nn


class LSTMClassifier(nn.Module):
    def __init__(self, input_dim, hidden_dim, output_dim, num_layers=1):
        super(LSTMClassifier, self).__init__()
        self.name = 'LSTM'
        self.lstm = nn.LSTM(input_dim, hidden_dim, num_layers, batch_first=True)
        self.fc = nn.Linear(hidden_dim, output_dim)

    def forward(self, x):
        # x 的形状: (batch_size, seq_len, input_dim)
        lstm_out, _ = self.lstm(x)  # lstm_out 的形状: (batch_size, seq_len, hidden_dim)
        lstm_out = lstm_out[:, -1, :]  # 取最后一个时间步的输出,我们对 LSTM 的输出感兴趣的是 序列的最终状态，而不是整个序列的所有时间步的输出 文本分类：通常只需要最后一个时间步的输出来表示整个句子的语义。
        out = self.fc(lstm_out)  # 全连接层
        return out

    def get_name(self):
        return self.name
