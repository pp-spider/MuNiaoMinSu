import random

import cv2
import matplotlib.pyplot as plt
import os


# 设置 Matplotlib 全局字体为支持中文的字体
plt.rcParams['font.sans-serif'] = ['SimHei']  # 使用黑体
plt.rcParams['axes.unicode_minus'] = False  # 正确显示负号


def Process():
    images = os.listdir('./data/LabelData')
    labels = [images[random.randint(0, len(images)-1)] for i in range(9)]
    count = 1
    plt.figure(figsize=(12, 12))
    for i in labels:
        path = os.path.join(f'./data/LabelData', i)
        first_pic = os.listdir(path)[0]
        pic_path = os.path.join(f'./data/LabelData/{i}', first_pic)
        pic = cv2.imread(pic_path, cv2.IMREAD_GRAYSCALE)
        plt.subplot(3, 3, count), plt.title(i, fontsize=34), plt.axis('off')
        plt.imshow(pic, "gray", vmin=0, vmax=255)
        count += 1
    plt.savefig('./数据集展示.png', format='png', bbox_inches='tight')
    plt.show()


if __name__ == '__main__':
    Process()
