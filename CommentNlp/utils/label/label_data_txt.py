import pandas as pd

with open('./data/label_words.txt', 'r', encoding='utf-8')as f:
    data = f.read().strip().split('\n')

# 获取行数
rows = len(data)


# 初始化退出标志
quit_flag = False

# 遍历每一行，显示 review 并让用户输入 label
for i in range(rows):
    if '**##' in data[i]:
        continue
    review = data[i]
    print(f"Review {i + 1}/{rows}:")
    print(review)

    # 提示用户输入 label 或退出
    user_input = input("Enter label for this review (or 'q' to quit): ").strip()

    if user_input.lower() == 'q':
        quit_flag = True
        print("Quitting...")
        break

    if not user_input:
        print("Label cannot be empty. Please enter a valid label.")
        continue

    # 显式将 label 转换为字符串类型并赋值
    data[i] = review+"**##"+str(user_input)

# 保存更新后的数据到新的 CSV 文件
with open('./data/label_words.txt', 'w', encoding='utf-8')as f:
    f.write('\n'.join(data))
print("Labeling complete. Updated data saved to './data/label_words.txt'")