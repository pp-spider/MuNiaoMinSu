import torch
import torch.nn as nn
import torch.nn.functional as F
import random
import numpy as np

# 设置随机种子
seed = 42
random.seed(seed)
torch.manual_seed(seed)
torch.cuda.manual_seed(seed)
torch.cuda.manual_seed_all(seed)  # 如果使用多GPU
np.random.seed(seed)


class AlexNet(nn.Module):
    def __init__(self, num_classes=36):
        super(AlexNet, self).__init__()
        self.conv1 = nn.Conv2d(3, 64, kernel_size=3, stride=1, padding=1)
        # 第一池化层：最大池化，池化窗口大小为3x3，步长为2
        self.pool1 = nn.MaxPool2d(kernel_size=2, stride=2)
        # 第二卷积层：输入64通道，输出192通道，卷积核大小为5x5，步长为1，填充为2
        self.conv2 = nn.Conv2d(64, 192, kernel_size=3, padding=1)
        # 第二池化层：最大池化，池化窗口大小为3x3，步长为2
        self.pool2 = nn.MaxPool2d(kernel_size=3, stride=2)
        # 第三卷积层：输入192通道，输出384通道，卷积核大小为3x3，步长为1，填充为1
        self.conv3 = nn.Conv2d(192, 384, kernel_size=3, padding=1)
        # 第四卷积层：输入384通道，输出256通道，卷积核大小为3x3，步长为1，填充为1
        self.conv4 = nn.Conv2d(384, 256, kernel_size=3, padding=1)
        # 第五卷积层：输入256通道，输出256通道，卷积核大小为3x3，步长为1，填充为1
        self.conv5 = nn.Conv2d(256, 256, kernel_size=3, padding=1)
        # 第三池化层：最大池化，池化窗口大小为3x3，步长为2
        self.pool3 = nn.MaxPool2d(kernel_size=3, stride=2)
        # 第一个全连接层：输入维度是256*6*6，输出维度是4096
        self.fc1 = nn.Linear(256 * 3 * 3, 4096)
        # 第二个全连接层：输入维度是4096，输出维度是4096
        self.fc2 = nn.Linear(4096, 4096)
        # 第三个全连接层：输入维度是4096，输出维度是num_classes
        self.fc3 = nn.Linear(4096, num_classes)
        # 局部响应归一化
        self.local_response_norm = nn.LocalResponseNorm(size=5, alpha=0.0001, beta=0.75, k=2)

    def forward(self, x):
        # 前向传播函数定义网络的数据流向
        x = F.relu(self.local_response_norm(self.conv1(x)))
        x = self.pool1(x)
        x = F.relu(self.local_response_norm(self.conv2(x)))
        x = self.pool2(x)
        x = F.relu(self.local_response_norm(self.conv3(x)))
        x = F.relu(self.local_response_norm(self.conv4(x)))
        x = F.relu(self.local_response_norm(self.conv5(x)))
        x = self.pool3(x)
        x = x.view(-1, 256 * 3 * 3)  # 展平特征图
        x = F.relu(self.fc1(x))
        x = F.dropout(x, training=self.training)  # Dropout正则化
        x = F.relu(self.fc2(x))
        x = F.dropout(x, training=self.training)  # Dropout正则化
        x = self.fc3(x)
        return x

    @staticmethod
    def get_name():
        return "AlexNet"
