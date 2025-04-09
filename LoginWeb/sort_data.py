import random

with open('./Good_Words2.txt', 'r', encoding='utf-8') as f:
    words = f.read().strip().split('\n')


def sort_(x):
    return len(x)


sort_words = sorted(words, key=sort_)

selected_data = random.sample(sort_words, 5000)

with open('./Good_Words2_5000.txt', 'w', encoding='utf-8') as f:
    f.write('\n'.join(selected_data))
