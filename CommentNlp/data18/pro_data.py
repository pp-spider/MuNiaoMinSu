import pandas as pd

with open('./Bad_Words_sort.txt', 'r', encoding='utf-8') as f:
    bad_lines = f.readlines()
    bad_pd_list = [[i.strip(), 0] for i in bad_lines]

with open('./Good_Words2_5000.txt', 'r', encoding='utf-8') as f:
    good_lines = f.readlines()
    good_pd_list = [[i.strip(), 1] for i in good_lines]


bad_pd = pd.DataFrame(bad_pd_list, columns=['review', 'label'])
good_pd = pd.DataFrame(good_pd_list, columns=['review', 'label'])
total_pd = pd.DataFrame(good_pd_list+bad_pd_list, columns=['review', 'label'])
bad_pd.to_csv('./bad_words.csv', index=False, encoding='utf-8')
good_pd.to_csv('./good_words.csv', index=False, encoding='utf-8')
total_pd.to_csv('./total_words.csv', index=False, encoding='utf-8')