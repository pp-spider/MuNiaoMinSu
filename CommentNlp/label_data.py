import pandas as pd

# 读取 CSV 文件
data = pd.read_csv('./data1/all_datas.csv', encoding='utf-8')

# 获取行数
rows = data.shape[0]

# 如果 label 列不存在，先创建一列（显式指定为字符串类型）
if 'label' not in data.columns:
    data['label'] = ''

# 确保 label 列为字符串类型
data['label'] = data['label'].astype(str)

# 初始化退出标志
quit_flag = False

# 遍历每一行，显示 review 并让用户输入 label
for i in range(rows):
    review = data.at[i, 'review']  # 获取当前行的 review
    label = data.at[i, 'label']
    if int(label) != 2: continue
    print(f"Review {i + 1}/{rows}:")
    print(review)
    print(label)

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
    data.at[i, 'label'] = str(user_input)

# 保存更新后的数据到新的 CSV 文件
data.to_csv('./data/labeled_datas.csv', index=False, encoding='utf-8')
print("Labeling complete. Updated data saved to './data/labeled_datas.csv'")