import random
import pandas as pd
# 定义范围和数量
start = 0
end = 11913
num_samples = 2000

datas = pd.read_csv('./data/data_1.csv', encoding='utf-8')

# 使用 random.sample() 生成不重复的随机数字
random_numbers = random.sample(range(start, end), num_samples)

datas_selected = datas.iloc[random_numbers, :]
print(datas_selected.shape)
datas_selected.to_csv('./data/data_1_2000.csv', index=False, encoding='utf-8')
