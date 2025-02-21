import pandas as pd

with open('./data/label_words.txt', 'r', encoding='utf-8')as f:
    lines = f.read().split('\n')

data_0 = []
data_1 = []
data_2 = []

for i in lines:
    review_label = i.split('**##')
    try:
        review = review_label[0]
        label = review_label[1]
        if int(label) == 0:
            data_0.append(review_label)
        elif int(label) == 1:
            data_1.append(review_label)
        else:
            data_2.append(review_label)
    except IndexError:
        continue

df_0 = pd.DataFrame(data_0, columns=['review', 'label'])
df_1 = pd.DataFrame(data_1, columns=['review', 'label'])
df_2 = pd.DataFrame(data_2, columns=['review', 'label'])
print(df_0.shape)
print(df_1.shape)
print(df_2.shape)
# df_0.to_csv('./data/data_0.csv', index=False, encoding='utf-8')
# df_1.to_csv('./data/data_1.csv', index=False, encoding='utf-8')
# df_2.to_csv('./data/data_2.csv', index=False, encoding='utf-8')
