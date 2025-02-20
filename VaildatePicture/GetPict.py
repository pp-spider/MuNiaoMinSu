import time
import requests
import random
import cv2
import numpy as np


def getpic():
    random_time = random.random()
    url = f'https://www.muniao.com/Login/SDKEUD_VerifyCode?{random_time}'
    headers = {
        'Referer': 'https://www.muniao.com/',
        'User-Agent': 'Mozilla/5.0(WindowsNT10.0;Win64;x64)AppleWebKit/537.36(KHTML,likeGecko)Chrome/101.0.4951.64Safari/537.36',
    }
    resp = requests.get(url, headers=headers)
    print(resp.status_code)
    with open(f'./data/OriginData/{random_time}.png', mode='wb') as f:
        f.write(resp.content)


def image_len3():
    random_time = random.random()
    url = f'https://www.muniao.com/Login/SDKEUD_VerifyCode?{random_time}'
    headers = {
        'Referer': 'https://www.muniao.com/',
        'User-Agent': 'Mozilla/5.0(WindowsNT10.0;Win64;x64)AppleWebKit/537.36(KHTML,likeGecko)Chrome/101.0.4951.64Safari/537.36',
    }
    resp = requests.get(url, headers=headers)
    image_array = np.asarray(bytearray(resp.content), dtype="uint8")
    image = cv2.imdecode(image_array, cv2.IMREAD_GRAYSCALE)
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
    if len(contours) == 3:
        with open(f'./data/Len3Data/{random_time}.png', 'wb') as f:
            f.write(resp.content)
        print(f'{random_time}.png 写入完成...')
    else:
        print("长度为4...")


if __name__ == '__main__':
    for i in range(100):
        image_len3()
        time.sleep(0.5)
    # for i in range(200):
    #     getpic()
    #     time.sleep(0.5)