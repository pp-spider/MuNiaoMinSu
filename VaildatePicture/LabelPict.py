import os
import cv2


existFiles = []
if os.path.exists('./data/LabelData'):
    for dirpath, dirnames, filenames in os.walk('./data/LabelData'):
        for filename in filenames:
            # 构建完整的文件路径
            existFiles.append(filename)
else:
    os.makedirs('./data/LabelData')

files = os.listdir("./data/CutData")
count = 0
for filename in files:
    if filename in existFiles:
        count += 1
        print(f"第{count}张图片...")
        continue
    path = os.path.join('./data/CutData', filename)
    im = cv2.imread(path)
    cv2.imshow("image", im)
    key = cv2.waitKey(0)
    if key == 27:
        continue
    key2 = cv2.waitKey(0)
    if key2 == 32:
        key3 = cv2.waitKey(0)
        char = chr(key3)
        filename_root = f"./data/LabelData/{char}"
        outpath = os.path.join(filename_root, filename)
        if not os.path.exists(filename_root):
            os.makedirs(filename_root)
        cv2.imwrite(outpath, im)
        count += 1
        print(f"第{count}张图片...")
    elif key2 == 13:
        char = chr(key)
        filename_root = f"./data/LabelData/{char}"
        outpath = os.path.join(filename_root, filename)
        if not os.path.exists(filename_root):
            os.makedirs(filename_root)
        cv2.imwrite(outpath, im)
        count += 1
        print(f"第{count}张图片...")
