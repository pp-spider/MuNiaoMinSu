import os
import torch
import torch.nn as nn
import torch.optim as optim
from torchvision import datasets, transforms
from torch.utils.data import Dataset, DataLoader, random_split
from PIL import Image
import numpy as np
import random
from models.SelfNet import SelfNet
from models.AlexNet import AlexNet
from models.LeNet import LeNet5
from torch.utils.tensorboard import SummaryWriter
from datetime import datetime

# 设置随机种子
seed = 42
random.seed(seed)
torch.manual_seed(seed)
torch.cuda.manual_seed(seed)
torch.cuda.manual_seed_all(seed)  # 如果使用多GPU
np.random.seed(seed)

# labels = ['0', '1', '2', '3', '4', '5', '6', '7', '8', '9', 'a', 'b', 'c', 'd', 'e', 'f', 'g',
#           'h', 'i', 'j', 'k', 'l', 'm', 'n', 'o', 'p', 'q', 'r', 's', 't', 'u', 'v', 'w', 'x', 'y', 'z']

labels = ['2', '3', '4', '5', '6', '8', '9', 'a', 'b', 'd', 'e', 'f',
          'h', 'k', 'm', 'n', 'r', 't', 'w', 'x', 'y']

# 创建一个字典来映射标签到整数
label_mapping = {label: idx for idx, label in enumerate(labels)}


class SelfDataSet(Dataset):
    def __init__(self, image_dir, transform=None):
        self.image_dir = image_dir
        self.transform = transform
        self.dataList = []
        for dirpath, dirnames, filenames in os.walk(self.image_dir):
            for filename in filenames:
                # 构建完整的文件路径
                self.dataList.append((dirpath[-1], filename))

    def __len__(self):
        return len(self.dataList)

    def __getitem__(self, idx):
        label = self.dataList[idx][0]
        label = label_mapping[label]
        # label = torch.tensor(label)
        image_path = os.path.join(self.image_dir, '/'.join(self.dataList[idx]))
        image = Image.open(image_path).convert("L")
        if self.transform:
            image = self.transform(image)
        return image, label


# 数据预处理
transform = transforms.Compose([
    transforms.Grayscale(num_output_channels=3),
    transforms.ToTensor(),
    transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225])
])

# 加载训练数据集
dataset = SelfDataSet(image_dir="./data/LabelData", transform=transform)

# 数据集划分
train_size = int(0.8 * len(dataset))
test_size = len(dataset) - train_size
train_dataset, test_dataset = random_split(dataset, [train_size, test_size])

train_loader = DataLoader(dataset=train_dataset, batch_size=32, shuffle=True)
test_loader = DataLoader(dataset=test_dataset, batch_size=32, shuffle=False)
print("TrainDataSetLen:", train_size)
print("TestDataSetLen:", test_size)

# 实例化模型
model = LeNet5()

# 定义损失函数和优化器
criterion = nn.CrossEntropyLoss()
optimizer = optim.Adam(model.parameters(), lr=0.001)


# 训练模型
# def train(model, device, train_loader, optimizer, epoch):
#     model.train()
#     total_loss = 0
#     count = 0
#     for batch_idx, (data, target) in enumerate(train_loader):
#         data, target = data.to(device), target.to(device)
#         optimizer.zero_grad()
#         output = model(data)
#         loss = criterion(output, target)
#         total_loss += loss.item()
#         loss.backward()
#         optimizer.step()
#         count += 1
#     print(
#         f'Train Epoch: {epoch}\tAvgLoss: {total_loss / count:.6f}')


def train(model, device, train_loader, epoch, writer):
    model.train()
    total_loss = 0
    total_samples = 0  # 用于正确计算平均损失

    for batch_idx, (data, target) in enumerate(train_loader):
        data, target = data.to(device), target.to(device)
        optimizer.zero_grad()
        output = model(data)
        loss = criterion(output, target)
        loss.backward()
        optimizer.step()

        # 累计损失（乘以样本数，考虑不同batch大小的情况）
        total_loss += loss.item() * data.size(0)
        total_samples += data.size(0)

    # 计算平均训练损失
    avg_loss = total_loss / total_samples
    # 记录到TensorBoard
    writer.add_scalar('Loss/Train', avg_loss, epoch)
    print(f'Train Epoch: {epoch}\tAvgLoss: {avg_loss:.6f}')


# def test(model, device, test_loader, criterion):
#     model.eval()  # 设置模型为评估模式
#     test_loss = 0
#     correct = 0
#     with torch.no_grad():  # 禁用梯度计算
#         for data, target in test_loader:
#             data, target = data.to(device), target.to(device)
#             output = model(data)
#             loss = criterion(output, target)
#             test_loss += loss.item()
#             pred = output.argmax(dim=1, keepdim=True)  # 获取最大log-probability的索引
#             correct += pred.eq(target.view_as(pred)).sum().item()
#
#     test_loss /= len(test_loader.dataset)
#     accuracy = 100. * correct / len(test_loader.dataset)
#     print(f'Test set: Average loss: {test_loss:.4f}, Accuracy: {correct}/{len(test_loader.dataset)} ({accuracy:.2f}%)')
#     return test_loss, accuracy


def test(model, device, test_loader, epoch, writer):
    model.eval()
    test_loss = 0
    correct = 0
    all_preds = []
    all_targets = []

    with torch.no_grad():
        for data, target in test_loader:
            data, target = data.to(device), target.to(device)
            output = model(data)
            loss = criterion(output, target)

            # 累计测试损失（乘以样本数）
            test_loss += loss.item() * data.size(0)

            # 获取预测结果
            pred = output.argmax(dim=1)  # 形状为 [B]
            correct += pred.eq(target).sum().item()

            # 收集预测和标签
            all_preds.append(pred.cpu())
            all_targets.append(target.cpu())

    # 计算指标
    test_loss /= len(test_loader.dataset)  # 平均测试损失
    accuracy = 100. * correct / len(test_loader.dataset)

    # 合并所有预测和标签
    all_preds = torch.cat(all_preds).numpy()
    all_targets = torch.cat(all_targets).numpy()

    # 记录到TensorBoard
    writer.add_scalar('Loss/Test', test_loss, epoch)
    writer.add_scalar('Accuracy/Test', accuracy, epoch)

    print(f'Test set: Avg loss: {test_loss:.4f}, Accuracy: {accuracy:.2f}%')
    return test_loss, accuracy


# 选择设备
device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
model.to(device)

# 当前日期和时间
now = datetime.now()
# 格式化日期和时间
formatted_date = now.strftime("%Y-%m-%d-%H-%M-%S")
writer = SummaryWriter(f'./results')

# 训练模型
num_epochs = 30
max_acc = 0
for epoch in range(1, num_epochs + 1):
    train(model, device, train_loader, epoch, writer)
    test_loss, test_accuracy = test(model, device, test_loader, epoch, writer)
    if test_accuracy > max_acc:
        torch.save(model.state_dict(), f"models/model_state_dict/{model.get_name()}_{test_accuracy:.2f}_{device}_{formatted_date}.pth")

writer.close()