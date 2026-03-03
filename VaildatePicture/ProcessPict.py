import cv2
import matplotlib.pyplot as plt
import numpy as np
import os

# 设置 Matplotlib 全局字体为支持中文的字体
plt.rcParams['font.sans-serif'] = ['SimHei']  # 使用黑体
plt.rcParams['axes.unicode_minus'] = False  # 正确显示负号


def Process(name):
    path = os.path.join('./data/OriginData', name)
    pic = cv2.imread(path, cv2.IMREAD_GRAYSCALE)

    # 展示原图
    plt.figure(figsize=(12, 6))
    plt.subplot(151), plt.title('原图'), plt.axis('off')
    plt.imshow(pic, vmin=0, vmax=255)

    # 展示灰度图
    plt.subplot(152), plt.title('灰度图'), plt.axis('off')
    plt.imshow(pic, 'gray', vmin=0, vmax=255)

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
    for i in range(len(xs)):
        if len(ws) == 3:
            if ws[i] == ws_sort[-1]:  # 不正常3张
                # 分割
                w = int(ws[i] / 2)
                cv2.rectangle(pic, (xs[i], ys[i]), (xs[i] + w + 2, ys[i] + hs[i]), (0, 255, 0), 1)
                cv2.rectangle(pic, (xs[i] + w - 2, ys[i]), (xs[i] + ws[i], ys[i] + hs[i]), (0, 255, 0), 1)
                newImage1 = cv2.resize(imgMedianFilter[ys[i]:ys[i] + hs[i], xs[i]:xs[i] + w + 2], (32, 32))
                newImage2 = cv2.resize(imgMedianFilter[ys[i]:ys[i] + hs[i], xs[i] + w - 2:xs[i] + ws[i]], (32, 32))
                cv2.imwrite(f"./data/CutData/{name}{count}.png", newImage1)
                cv2.imwrite(f"./data/CutData/{name}{count + 1}.png", newImage2)
                count += 2
            else:
                cv2.rectangle(pic, (xs[i], ys[i]), (xs[i] + ws[i], ys[i] + hs[i]), (0, 255, 0), 1)
                newImage = cv2.resize(imgMedianFilter[ys[i]:ys[i] + hs[i], xs[i]:xs[i] + ws[i]], (32, 32))
                cv2.imwrite(f"./data/CutData/{name}{count}.png", newImage)
                count += 1
        else:  # 正常4张
            cv2.rectangle(pic, (xs[i], ys[i]), (xs[i] + ws[i], ys[i] + hs[i]), (0, 255, 0), 1)
            newImage = cv2.resize(imgMedianFilter[ys[i]:ys[i] + hs[i], xs[i]:xs[i] + ws[i]], (32, 32))
            cv2.imwrite(f"./data/CutData/{name}{count}.png", newImage)
            count += 1




    # 展示二值化
    plt.subplot(153), plt.title('二值化图'), plt.axis('off')
    plt.imshow(binary_image, 'gray', vmin=0, vmax=255)

    # 展示中值滤波
    plt.subplot(154), plt.title('中值滤波图'), plt.axis('off')
    plt.imshow(imgMedianFilter, 'gray', vmin=0, vmax=255)

    # 展示分割图片
    plt.subplot(155), plt.title('边缘检测图'), plt.axis('off')
    plt.imshow(pic, 'gray', vmin=0, vmax=255)
    # # 绘制矩形
    # count = 0
    # for contour in contours:
    #     area = cv2.contourArea(contour)
    #     if area < 20:
    #         continue
    #     # 计算轮廓的边界矩形
    #     x, y, w, h = cv2.boundingRect(contour)
    #     print(x, y, w, h)
    #     # 在原图上绘制矩形
    #     cv2.rectangle(pic, (x, y), (x + w, y + h), (0, 255, 0), 1)
    #     newImage = cv2.resize(imgMedianFilter[y:y + h, x:x + w], (30, 30))
    #     # cv2.imwrite(f"./data/CutData/{name}{count}.png", newImage)
    #     count += 1

    # plt.subplot(144), plt.title('Eroded Image'), plt.axis('off')
    # plt.imshow(eroded_image, 'gray', vmin=0, vmax=255)

    # 保存为 PNG 格式
    plt.savefig('./图片预处理流程图.png', format='png', bbox_inches='tight', dpi=300)
    plt.show()



if __name__ == '__main__':
    images = os.listdir('./data/OriginData')
    for i in images:
        Process(i)
        print(f"图片{i}切割完成...")
        break
