import torch
import torch.nn as nn
import cv2
import os
from torchvision import datasets, transforms
import numpy as np
from PIL import Image
from models.LeNet import LeNet5
from models.SelfNet import SelfNet
from models.AlexNet import AlexNet


class Vaild:
    def __init__(self):
        self.labels = ['0', '1', '2', '3', '4', '5', '6', '7', '8', '9', 'a', 'b', 'c', 'd', 'e', 'f', 'g',
                       'h', 'i', 'j', 'k', 'l', 'm', 'n', 'o', 'p', 'q', 'r', 's', 't', 'u', 'v', 'w', 'x', 'y', 'z']
        self.model = LeNet5()
        self.model.load_state_dict(torch.load('models/model_state_dict/LeNet_94.27.pth'))
        self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        self.model.to(self.device)

        self.transform = transforms.Compose([
            transforms.Grayscale(num_output_channels=3),
            transforms.ToTensor(),
            transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225])
        ])


    def Process(self, root, name):
        path = os.path.join(root, name)
        pic = cv2.imread(path, cv2.IMREAD_GRAYSCALE)
        # 设置全局阈值
        threshold_value = 180
        # 应用全局阈值进行二值化
        # 0 表示低于阈值的像素值，255 表示高于阈值的像素值
        _, binary_image = cv2.threshold(pic, threshold_value, 255, cv2.THRESH_BINARY)

        # 中值滤波
        img_h = binary_image.shape[0]
        img_w = binary_image.shape[1]
        # 设定核W的大小
        m, n = 3, 3
        # 边缘填充
        hPad = int((m - 1) / 2)
        wPad = int((n - 1) / 2)
        # 上下左右各填充1
        imgPad = np.pad(binary_image.copy(), ((hPad, hPad), (wPad, wPad)), mode="edge")

        imgMedianFilter = np.zeros(binary_image.shape)
        for i in range(img_h):
            for j in range(img_w):
                # # 1. 中值滤波器 (median filter)
                pad = imgPad[i:i + m, j:j + n]
                imgMedianFilter[i, j] = np.median(pad)
        # 浮点型转成整形
        imgMedianFilter = imgMedianFilter.astype(np.uint8)
        imgMedianFilter = cv2.bitwise_not(imgMedianFilter)

        # 图片分割
        # 查找轮廓
        contours, _ = cv2.findContours(imgMedianFilter, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

        image_split = []
        # 绘制矩形
        for contour in contours:
            area = cv2.contourArea(contour)
            if area < 20:
                continue
            # 计算轮廓的边界矩形
            x, y, w, h = cv2.boundingRect(contour)
            # 在原图上绘制矩形
            # cv2.rectangle(pic, (x, y), (x + w, y + h), (0, 255, 0), 1)
            newImage = cv2.resize(imgMedianFilter[y:y + h, x:x + w], (32, 32))
            image_split.append((x, y, newImage))

        # 根据x, y坐标排序
        image_split.sort(key=lambda x: (x[0], x[1]))  # 根据x排序，如果x相同则根据y排序

        # 提取排序后的图像
        sorted_images = [img[2] for img in image_split]
        return sorted_images

    def test(self, root, image_name):
        images = self.Process(root, image_name)
        self.model.eval()  # 设置模型为评估模式
        with torch.no_grad():
            for data in images:
                data = Image.fromarray(data)
                data = self.transform(data)
                data = torch.unsqueeze(data, 0)
                data = data.to(self.device)
                output = self.model(data)
                _, prev = torch.max(output, 1)
                print(self.labels[prev.item()], end=' ')
        # path = os.path.join('./data/VaildData', image_name)
        # image = cv2.imread(path)
        # cv2.imshow(image_name, image)
        # cv2.waitKey(0)


if __name__ == '__main__':
    vv = Vaild()
    for i in os.listdir('./data/VaildData'):
        print(i+": ", end='')
        vv.test('./data/VaildData', i)
        print()

