import torch
import torch.nn as nn
import torch.optim as optim
from torchmetrics import Precision, Recall, F1Score, AUROC
from sklearn.metrics import confusion_matrix, roc_auc_score, roc_curve
import numpy as np
import matplotlib.pyplot as plt
from torch.utils.tensorboard import SummaryWriter
import os
from datetime import datetime

# 确保目录存在
os.makedirs('models', exist_ok=True)
os.makedirs('results', exist_ok=True)

def train_model(train_loader, test_loader, model, epochs, learning_rate, patience=8, delta=0.001):
    # 定义损失函数和优化器
    criterion = nn.CrossEntropyLoss()
    optimizer = optim.Adam(model.parameters(), lr=learning_rate)

    model.to(device)

    # 初始化早停法
    early_stopping = EarlyStopping(patience=patience, delta=delta, path=f'models/model_{model.get_name()}_{learning_rate}_{formatted_date}_{device}.pth')

    # 初始化指标计算工具
    precision_metric = Precision(task="binary", num_classes=2).to(device)
    recall_metric = Recall(task="binary", num_classes=2).to(device)
    f1_metric = F1Score(task="binary", num_classes=2).to(device)
    auroc_metric = AUROC(task="binary")

    # 记录训练过程
    writer = SummaryWriter(log_dir=f'results/tensorboard/{formatted_date}')

    # 初始化最终指标变量
    best_test_accuracy = 0
    best_test_precision = 0
    best_test_recall = 0
    best_test_f1 = 0
    best_test_auroc = 0
    best_test_conf_matrix = None
    best_all_test_probs = []
    best_all_test_labels = []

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

        test_conf_matrix = confusion_matrix(test_labels, test_preds)
        print(
            f"Test Accuracy: {test_accuracy:.2f}%, Precision: {test_avg_precision:.4f}, Recall: {test_avg_recall:.4f}, F1: {test_avg_f1:.4f}, AUC-ROC: {test_avg_auroc:.4f}")
        print(f"Test Confusion Matrix:\n{test_conf_matrix}")

        # 更新最佳指标
        if test_accuracy > best_test_accuracy:
            best_test_accuracy = test_accuracy
            best_test_precision = test_avg_precision
            best_test_recall = test_avg_recall
            best_test_f1 = test_avg_f1
            best_test_auroc = test_avg_auroc
            best_test_conf_matrix = test_conf_matrix
            best_all_test_probs = all_test_probs
            best_all_test_labels = all_test_labels

        # 记录到TensorBoard
        writer.add_scalar('Loss/train', train_avg_loss, epoch)
        writer.add_scalar('Accuracy/train', train_accuracy, epoch)
        writer.add_scalar('Precision/train', train_avg_precision, epoch)
        writer.add_scalar('Recall/train', train_avg_recall, epoch)
        writer.add_scalar('F1/train', train_avg_f1, epoch)
        writer.add_scalar('AUC-ROC/train', train_avg_auroc, epoch)

        writer.add_scalar('Accuracy/test', test_accuracy, epoch)
        writer.add_scalar('Precision/test', test_avg_precision, epoch)
        writer.add_scalar('Recall/test', test_avg_recall, epoch)
        writer.add_scalar('F1/test', test_avg_f1, epoch)
        writer.add_scalar('AUC-ROC/test', test_avg_auroc, epoch)

        # 调用早停法
        early_stopping(test_accuracy, model)

        if early_stopping.early_stop:
            print("Early stopping triggered.")
            break

    # 保存最终模型的指标到本地文件
    final_metrics = {
        'test_accuracy': best_test_accuracy,
        'test_precision': best_test_precision,
        'test_recall': best_test_recall,
        'test_f1': best_test_f1,
        'test_auroc': best_test_auroc,
        'confusion_matrix': best_test_conf_matrix.tolist()
    }

    # 保存指标到JSON文件
    import json
    with open(f'results/metrics_{formatted_date}.json', 'w') as f:
        json.dump(final_metrics, f, indent=4)

    # 生成AUC-ROC图
    fpr, tpr, _ = roc_curve(best_all_test_labels, best_all_test_probs)
    plt.figure()
    plt.plot(fpr, tpr, color='darkorange', lw=2, label=f'ROC curve (area = {best_test_auroc:.2f})')
    plt.plot([0, 1], [0, 1], color='navy', lw=2, linestyle='--')
    plt.xlim([0.0, 1.0])
    plt.ylim([0.0, 1.05])
    plt.xlabel('False Positive Rate')
    plt.ylabel('True Positive Rate')
    plt.title('Receiver Operating Characteristic')
    plt.legend(loc="lower right")
    plt.savefig(f'results/roc_curve_{formatted_date}.png')
    plt.close()

    writer.close()