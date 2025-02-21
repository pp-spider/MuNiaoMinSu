import torch.nn as nn
import torch.optim as optim
import torch
import numpy as np
import pandas as pd
from torch.utils.data import Dataset, DataLoader
from gensim.models import Word2Vec
import random
import json



# 设置随机种子
seed = 42
random.seed(seed)
torch.manual_seed(seed)
torch.cuda.manual_seed(seed)
torch.cuda.manual_seed_all(seed)  # 如果使用多GPU
np.random.seed(seed)


class TextDataset(Dataset):
    def __init__(self, file_path, word2vec_model, seq_len):
        # 加载数据
        self.data = pd.read_csv(file_path, encoding='utf-8')
        self.word2vec_model = word2vec_model
        self.seq_len = seq_len

        # 将文本转换为词向量
        self.words = self.data['words'].tolist()
        self.labels = self.data['label'].values

    def __len__(self):
        return len(self.words)

    def __getitem__(self, idx):
        words = json.loads(self.words[idx])
        label = self.labels[idx]
        word_vectors = [self.word2vec_model.wv[word] for word in words if word in self.word2vec_model.wv]

        # 如果没有词向量，则用零向量填充
        if not word_vectors:
            word_vectors = [np.zeros(self.word2vec_model.vector_size)]

        # 如果句子长度不足 seq_len，用零向量填充
        if len(word_vectors) < self.seq_len:
            word_vectors += [np.zeros(self.word2vec_model.vector_size)] * (self.seq_len - len(word_vectors))
        # 如果句子长度超过 seq_len，截断
        else:
            word_vectors = word_vectors[:self.seq_len]

        # 转换为张量
        text_tensor = torch.tensor(word_vectors, dtype=torch.float32)  # 形状: (seq_len, feature_size)
        label_tensor = torch.tensor(label, dtype=torch.long)

        return text_tensor, label_tensor


def create_dataloaders(train_file, test_file, word2vec_model, batch_size, seq_len):
    train_dataset = TextDataset(train_file, word2vec_model, seq_len=seq_len)
    test_dataset = TextDataset(test_file, word2vec_model, seq_len=seq_len)

    train_loader = DataLoader(train_dataset, batch_size=batch_size, shuffle=True)
    test_loader = DataLoader(test_dataset, batch_size=batch_size, shuffle=False)

    return train_loader, test_loader



class LSTMClassifier(nn.Module):
    def __init__(self, input_dim, hidden_dim, output_dim, num_layers=1):
        super(LSTMClassifier, self).__init__()
        self.lstm = nn.LSTM(input_dim, hidden_dim, num_layers, batch_first=True)
        self.fc = nn.Linear(hidden_dim, output_dim)

    def forward(self, x):
        # x 的形状: (batch_size, seq_len, input_dim)
        lstm_out, _ = self.lstm(x)  # lstm_out 的形状: (batch_size, seq_len, hidden_dim)
        lstm_out = lstm_out[:, -1, :]  # 取最后一个时间步的输出,我们对 LSTM 的输出感兴趣的是 序列的最终状态，而不是整个序列的所有时间步的输出 文本分类：通常只需要最后一个时间步的输出来表示整个句子的语义。
        out = self.fc(lstm_out)  # 全连接层
        return out


def train_model(train_loader, test_loader, model, epochs, learning_rate):
    # 定义损失函数和优化器
    criterion = nn.CrossEntropyLoss()
    optimizer = optim.Adam(model.parameters(), lr=learning_rate)

    # 训练模型
    acc = 0
    correct = 0
    total = 0
    for epoch in range(epochs):
        model.train()
        total_loss = 0
        for batch in train_loader:
            inputs, labels = batch
            # inputs = inputs.view(32, 30, 100)   # (batch_size, seq_len, feature_size)
            # inputs = inputs.unsqueeze(1)
            inputs, labels = inputs.to(device), labels.to(device)
            outputs = model(inputs)
            _, predicted = torch.max(outputs, 1)
            loss = criterion(outputs, labels)
            optimizer.zero_grad()
            loss.backward()
            optimizer.step()
            total_loss += loss.item()
            total += labels.size(0)
            correct += (predicted == labels).sum().item()
        avg_loss = total_loss / len(train_loader)
        accuracy = 100 * correct / total
        print(f"Epoch {epoch + 1}/{epochs}, Loss: {avg_loss}, Accuracy: {accuracy:.2f}%")

        # 在测试集上评估模型
        model.eval()
        correct = 0
        total = 0
        with torch.no_grad():
            for batch in test_loader:
                inputs, labels = batch
                # inputs = inputs.unsqueeze(1)  # 添加序列长度维度
                inputs, labels = inputs.to(device), labels.to(device)
                outputs = model(inputs)
                _, predicted = torch.max(outputs, 1)
                total += labels.size(0)
                correct += (predicted == labels).sum().item()
        accuracy = 100 * correct / total
        if accuracy > acc:
            torch.save(model.state_dict(), f'models/model_label_3.pth')
        print(f"Test Accuracy: {accuracy:.2f}%")


if __name__ == "__main__":
    # 选择设备
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    print(device)
    # 加载 Word2Vec 模型
    word2vec_model = Word2Vec.load("./data1/word2vec_model.bin")

    # 创建 DataLoader
    sql_len = 100
    train_loader, test_loader = create_dataloaders(
        "./data1/train_data.csv", "./data1/test_data.csv", word2vec_model, batch_size=64, seq_len=sql_len
    )

    # 定义 LSTM 模型
    input_dim = word2vec_model.vector_size
    hidden_dim = 128
    output_dim = 3  # 假设是二分类问题
    model = LSTMClassifier(input_dim, hidden_dim, output_dim)
    model.to(device)
    # 训练模型
    train_model(train_loader, test_loader, model, epochs=100, learning_rate=0.001)
