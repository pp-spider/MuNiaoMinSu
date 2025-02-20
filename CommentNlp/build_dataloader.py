import pandas as pd
import numpy as np
import torch
from torch.utils.data import Dataset, DataLoader


# 加载预构建的词汇表和数据集
def load_vocab(vocab_path):
    with open(vocab_path, 'r', encoding='utf-8') as f:
        vocab = {line.strip(): idx for idx, line in enumerate(f)}
    return vocab


def load_data(data_path):
    data = pd.read_csv(data_path, encoding='utf-8')
    return data


# 将文本转换为数值序列
def text_to_sequence(text, vocab, max_len=50):
    words = text.split()  # 假设文本已经分词并保存为以空格分隔的字符串
    sequence = [vocab.get(word, vocab['<UNK>']) for word in words]
    sequence = sequence[:max_len] + [vocab['<PAD>']] * (max_len - len(sequence))
    return sequence


# 定义数据集
class TextDataset(Dataset):
    def __init__(self, data, vocab, max_len):
        self.data = data
        self.vocab = vocab
        self.max_len = max_len

    def __len__(self):
        return len(self.data)

    def __getitem__(self, idx):
        text = self.data.iloc[idx, 0]
        label = self.data.iloc[idx, 1]
        sequence = text_to_sequence(text, self.vocab, self.max_len)
        return torch.tensor(sequence, dtype=torch.long), torch.tensor(label, dtype=torch.float)


# 主程序
if __name__ == "__main__":
    # 替换为你的本地文件路径
    vocab_path = 'vocab.txt'  # 词汇表文件路径
    train_data_path = 'train_data.csv'  # 训练数据文件路径
    test_data_path = 'test_data.csv'  # 测试数据文件路径

    # 加载词汇表和数据
    vocab = load_vocab(vocab_path)
    train_data = load_data(train_data_path)
    test_data = load_data(test_data_path)

    # 创建数据集
    train_dataset = TextDataset(train_data, vocab, max_len=50)
    test_dataset = TextDataset(test_data, vocab, max_len=50)

    # 创建数据加载器
    train_loader = DataLoader(train_dataset, batch_size=32, shuffle=True)
    test_loader = DataLoader(test_dataset, batch_size=32, shuffle=False)

    # 接下来可以继续定义模型、训练和验证等步骤
