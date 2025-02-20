import torch
import cv2
import os
from torchvision import datasets, transforms
import numpy as np
from PIL import Image
from 木鸟民宿.VaildatePicture.models.SelfNet import SelfNet
from 木鸟民宿.VaildatePicture.models.LeNet import LeNet5


class Vaild:
    def __init__(self):
        self.labels = ['0', '1', '2', '3', '4', '5', '6', '7', '8', '9', 'a', 'b', 'c', 'd', 'e', 'f', 'g',
                       'h', 'i', 'j', 'k', 'l', 'm', 'n', 'o', 'p', 'q', 'r', 's', 't', 'u', 'v', 'w', 'x', 'y', 'z']
        self.model = LeNet5()
        self.model.load_state_dict(torch.load(r'F:\pythonProject\木鸟民宿\VaildatePicture\models\model_state_dict\LeNet_89.46.pth'))
        self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        self.model.to(self.device)

        self.transform = transforms.Compose([
            transforms.Grayscale(num_output_channels=3),
            transforms.ToTensor(),
            transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225])
        ])

    def Process(self, image):
        pic = image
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

        xs = []
        ys = []
        ws = []
        hs = []
        for contour in contours:
            area = cv2.contourArea(contour)
            if area < 20:
                continue
            x, y, w, h = cv2.boundingRect(contour)
            xs.append(x)
            ys.append(y)
            ws.append(w)
            hs.append(h)
        ws_sort = sorted(ws)
        min_w_sum = (ws_sort[0] + ws_sort[1]) / 2 * 1.3
        count = 0
        image_split = []
        for i in range(len(xs)):
            if len(ws) == 3:
                if ws[i] == ws_sort[-1]:  # 不正常3张
                    # 分割
                    w = int(ws[i] / 2)
                    cv2.rectangle(pic, (xs[i], ys[i]), (xs[i] + w, ys[i] + hs[i]), (0, 255, 0), 1)
                    cv2.rectangle(pic, (xs[i]+w, ys[i]), (xs[i] + ws[i], ys[i] + hs[i]), (0, 255, 0), 1)
                    newImage1 = cv2.resize(imgMedianFilter[ys[i]:ys[i] + hs[i], xs[i]:xs[i] + w + 1], (32, 32))
                    newImage2 = cv2.resize(imgMedianFilter[ys[i]:ys[i] + hs[i], xs[i] + w + 1:xs[i] + ws[i]], (32, 32))
                    image_split.append((xs[i], ys[i], newImage1))
                    image_split.append((xs[i]+w, ys[i], newImage2))
                    count += 2
                else:
                    cv2.rectangle(pic, (xs[i], ys[i]), (xs[i] + ws[i], ys[i] + hs[i]), (0, 255, 0), 1)
                    newImage = cv2.resize(imgMedianFilter[ys[i]:ys[i] + hs[i], xs[i]:xs[i] + ws[i]], (32, 32))
                    image_split.append((xs[i], ys[i], newImage))
                    count += 1
            else:  # 正常4张
                cv2.rectangle(pic, (xs[i], ys[i]), (xs[i] + ws[i], ys[i] + hs[i]), (0, 255, 0), 1)
                newImage = cv2.resize(imgMedianFilter[ys[i]:ys[i] + hs[i], xs[i]:xs[i] + ws[i]], (32, 32))
                image_split.append((xs[i], ys[i], newImage))
                count += 1


        # 绘制矩形
        # for contour in contours:
        #     area = cv2.contourArea(contour)
        #     if area < 20:
        #         continue
        #     # 计算轮廓的边界矩形
        #     x, y, w, h = cv2.boundingRect(contour)
        #     # 在原图上绘制矩形
        #     # cv2.rectangle(pic, (x, y), (x + w, y + h), (0, 255, 0), 1)
        #     newImage = cv2.resize(imgMedianFilter[y:y + h, x:x + w], (30, 30))
        #     image_split.append((x, y, newImage))

        # 根据x, y坐标排序
        image_split.sort(key=lambda x: (x[0], x[1]))  # 根据x排序，如果x相同则根据y排序

        # 提取排序后的图像
        sorted_images = [img[2] for img in image_split]
        return pic, sorted_images

    def test(self, image):
        code_list = []
        oriImage, images = self.Process(image)
        self.model.eval()  # 设置模型为评估模式
        with torch.no_grad():
            for data in images:
                data = Image.fromarray(data)
                data = self.transform(data)
                data = torch.unsqueeze(data, 0)
                data = data.to(self.device)
                output = self.model(data)
                _, prev = torch.max(output, 1)
                code_list.append(self.labels[prev.item()])
        return oriImage, code_list


if __name__ == '__main__':
    v = Vaild()
    for i in os.listdir('../VaildatePicture/data/VaildData'):
        image = cv2.imread(f'../VaildatePicture/data/VaildData/{i}', cv2.IMREAD_GRAYSCALE)
        ori, resp = v.test(image)
        print(i + ": " + ''.join(resp))
        cv2.imshow('test', ori)
        cv2.waitKey(0)

