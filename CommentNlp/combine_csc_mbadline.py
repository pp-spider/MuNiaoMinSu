import pandas as pd

# 读取原始数据
data = pd.read_csv('./data/ChnSentiCorp_htl_all.csv', encoding='utf-8')
print(data.shape)
# 读取 bad_lines.txt 文件
with open('./data/bad_lines.txt', 'r', encoding='utf8') as f:
    text = f.read()

# 将新行数据存储到列表中
new_rows = []
for i in text.split('\n'):
    line = i.split('**##')
    if len(line) == 2:  # 确保每行数据格式正确
        new_rows.append({'label': line[1], 'review': line[0]})

# 一次性创建新的 DataFrame
new_data = pd.DataFrame(new_rows)

# 拼接原始数据和新数据
data = pd.concat([data, new_data], ignore_index=True)
data.to_csv("./data/datas.csv", index=False, encoding='utf-8')
print(data.shape)