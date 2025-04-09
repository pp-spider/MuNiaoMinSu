import torch.nn as nn
import torch.optim as optim
import torch
import numpy as np
import pandas as pd
from torch.utils.data import Dataset, DataLoader
from gensim.models import Word2Vec
import random
import json
from configs import args
from datetime import datetime
from torchmetrics import Precision, Recall, F1Score, AUROC
from sklearn.metrics import roc_auc_score, confusion_matrix
from models.model_code.bilstm import BiLSTMClassifier
from models.model_code.bilstm_attention import BiLSTMClassifier_Attention
from models.model_code.bilstm_multi_attention import BiLSTMClassifier_Multi_Attention
from models.model_code.bilstm_bert_multi_attention import BiLSTMClassifier_Bert_Multi_Attention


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
        word_vectors_np = np.array(word_vectors)
        text_tensor = torch.tensor(word_vectors_np, dtype=torch.float32)  # 形状: (seq_len, feature_size)
        label_tensor = torch.tensor(label, dtype=torch.long)

        return text_tensor, label_tensor


# 定义早停法类
class EarlyStopping:
    def __init__(self, patience=5, delta=0.0, path='checkpoint.pt'):
        """
        :param patience: 允许模型性能不提升的 epoch 数量
        :param delta: 验证集性能提升的最小阈值
        :param path: 模型保存路径
        """
        self.patience = patience
        self.delta = delta
        self.path = path
        self.best_score = None
        self.early_stop = False
        self.counter = 0

    def __call__(self, val_acc, model):
        score = val_acc  # 使用准确率作为性能指标，越大越好

        if self.best_score is None:
            self.best_score = score
            self.save_checkpoint(model)
        elif score < self.best_score + self.delta:
            self.counter += 1
            print(f"EarlyStopping counter: {self.counter} out of {self.patience}")
            if self.counter >= self.patience:
                self.early_stop = True
        else:
            self.best_score = score
            self.save_checkpoint(model)
            self.counter = 0

    def save_checkpoint(self, model):
        """保存当前最佳模型"""
        torch.save(model.state_dict(), self.path)
        print(f"Model saved to {self.path}")


def create_dataloaders(train_file, test_file, word2vec_model, batch_size, seq_len):
    train_dataset = TextDataset(train_file, word2vec_model, seq_len=seq_len)
    test_dataset = TextDataset(test_file, word2vec_model, seq_len=seq_len)

    train_loader = DataLoader(train_dataset, batch_size=batch_size, shuffle=True)
    test_loader = DataLoader(test_dataset, batch_size=batch_size, shuffle=False)

    return train_loader, test_loader


def train_model(train_loader, test_loader, model, epochs, learning_rate, patience=8, delta=0.001):
    # 定义损失函数和优化器
    criterion = nn.CrossEntropyLoss()
    optimizer = optim.Adam(model.parameters(), lr=learning_rate)

    model.to(device)

    # 初始化早停法
    early_stopping = EarlyStopping(patience=patience, delta=delta, path=f'models/model_{model.get_name()}_{args["lr"]}_{args["hidden_dim"]}_label_{args["output_dim"]}_{args["num_layers"]}_{formatted_date}_{args["batch_size"]}_{device}.pth')

    # 初始化指标计算工具
    precision_metric = Precision(task="binary", num_classes=2).to(device)
    recall_metric = Recall(task="binary", num_classes=2).to(device)
    f1_metric = F1Score(task="binary", num_classes=2).to(device)
    auroc_metric = AUROC(task="binary")

    # 训练模型
    acc = 0
    for epoch in range(epochs):
        model.train()
        total_loss = 0
        train_correct = 0
        train_total = 0

        train_precisions = []
        train_recalls = []
        train_f1s = []
        train_aurocs = []

        for batch in train_loader:
            inputs, labels = batch
            inputs, labels = inputs.to(device), labels.to(device)

            outputs = model(inputs)
            _, predicted = torch.max(outputs, 1)

            loss = criterion(outputs, labels)

            optimizer.zero_grad()
            loss.backward()
            optimizer.step()

            total_loss += loss.item()
            train_total += labels.size(0)
            train_correct += (predicted == labels).sum().item()

            # 计算精确率、召回率、F1分数
            precision = precision_metric(predicted, labels)
            recall = recall_metric(predicted, labels)
            f1 = f1_metric(predicted, labels)

            train_precisions.append(precision.item())
            train_recalls.append(recall.item())
            train_f1s.append(f1.item())

            # 计算AUC-ROC
            probs = torch.nn.functional.softmax(outputs, dim=1)[:, 1]
            auroc = auroc_metric(probs.cpu(), labels.cpu())
            train_aurocs.append(auroc.item())


        train_avg_loss = total_loss / len(train_loader)
        train_accuracy = 100 * train_correct / train_total

        train_avg_precision = np.mean(train_precisions)
        train_avg_recall = np.mean(train_recalls)
        train_avg_f1 = np.mean(train_f1s)
        train_avg_auroc = np.mean(train_aurocs)

        print(
            f"Epoch {epoch + 1}/{epochs}, Loss: {train_avg_loss}, Accuracy: {train_accuracy:.2f}%, Precision: {train_avg_precision:.4f}, Recall: {train_avg_recall:.4f}, F1: {train_avg_f1:.4f}, AUC-ROC: {train_avg_auroc:.4f}")
        # print(f"Epoch {epoch + 1}/{epochs}, Loss: {train_avg_loss}, Accuracy: {train_accuracy:.2f}%")

        # 在测试集上评估模型
        model.eval()
        test_correct = 0
        test_total = 0

        test_precisions = []
        test_recalls = []
        test_f1s = []
        test_aurocs = []
        all_test_probs = []
        all_test_labels = []

        test_preds = []
        test_labels = []

        with torch.no_grad():
            for batch in test_loader:
                inputs, labels = batch
                inputs, labels = inputs.to(device), labels.to(device)

                outputs = model(inputs)
                _, predicted = torch.max(outputs, 1)

                test_total += labels.size(0)
                test_correct += (predicted == labels).sum().item()

                # 计算精确率、召回率、F1分数
                precision = precision_metric(predicted, labels)
                recall = recall_metric(predicted, labels)
                f1 = f1_metric(predicted, labels)

                test_precisions.append(precision.item())
                test_recalls.append(recall.item())
                test_f1s.append(f1.item())

                # 计算AUC-ROC
                probs = torch.nn.functional.softmax(outputs, dim=1)[:, 1]
                all_test_probs.extend(probs.cpu().numpy())
                all_test_labels.extend(labels.cpu().numpy())

                # 记录预测值和真实值
                test_preds.extend(predicted.cpu().numpy())
                test_labels.extend(labels.cpu().numpy())

        test_accuracy = 100 * test_correct / test_total

        test_avg_precision = np.mean(test_precisions)
        test_avg_recall = np.mean(test_recalls)
        test_avg_f1 = np.mean(test_f1s)
        test_avg_auroc = roc_auc_score(all_test_labels, all_test_probs)

        # if test_accuracy > acc:
        #     acc = test_accuracy
        #     torch.save(model.state_dict(), f'models/model_{model.get_name()}_{args["lr"]}_{args["hidden_dim"]}_label_{args["output_dim"]}_{args["num_layers"]}_{formatted_date}_{args["batch_size"]}_{device}.pth')
        test_conf_matrix = confusion_matrix(test_labels, test_preds)
        print(
            f"Test Accuracy: {test_accuracy:.2f}%, Precision: {test_avg_precision:.4f}, Recall: {test_avg_recall:.4f}, F1: {test_avg_f1:.4f}, AUC-ROC: {test_avg_auroc:.4f}")
        print(f"Test Confusion Matrix:\n{test_conf_matrix}")
        # print(f"Test Accuracy: {test_accuracy:.2f}%")

        # 调用早停法
        early_stopping(test_accuracy, model)

        if early_stopping.early_stop:
            print("Early stopping triggered.")
            break


if __name__ == "__main__":
    # 当前日期和时间
    now = datetime.now()
    # 格式化日期和时间
    formatted_date = now.strftime("%Y-%m-%d-%H-%M-%S")
    # 选择设备
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    print(device)
    # 加载 Word2Vec 模型
    word2vec_model = Word2Vec.load(args['w2v_model'])

    # 创建 DataLoader
    train_loader, test_loader = create_dataloaders(
        args['train_data'], args['test_data'], word2vec_model, batch_size=args['batch_size'], seq_len=args['sql_len']
    )

    # 定义 LSTM 模型
    input_dim = word2vec_model.vector_size
    hidden_dim = args['hidden_dim']
    output_dim = args['output_dim']

    model = BiLSTMClassifier(input_dim, hidden_dim, output_dim, args['num_layers'])
    # model = BiLSTMClassifier_Attention(input_dim, hidden_dim, output_dim, args['num_layers'])
    # model = BiLSTMClassifier_Multi_Attention(input_dim, hidden_dim, output_dim, args['num_layers'])
    # 训练模型/
    train_model(train_loader, test_loader, model, epochs=args['epochs'], learning_rate=args['lr'])
