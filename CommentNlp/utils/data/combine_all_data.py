import pandas as pd


data_0 = pd.read_csv('../../data/data_0.csv', encoding='utf-8')
data_1 = pd.read_csv('../../data/data_1_2000.csv', encoding='utf-8')
# data_2 = pd.read_csv('../../data/data_2.csv', encoding='utf-8')

# combine_data = pd.concat([data_1, data_2, data_0], ignore_index=True)
combine_data = pd.concat([data_1, data_0], ignore_index=True)
print(combine_data.shape)
combine_data.to_csv('../../data15/all_datas.csv', encoding='utf-8', index=False)