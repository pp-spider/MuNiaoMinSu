import random


# def s(x):
#     return len(x)
#
#
# with open('./Good_Words_2000.txt', 'r', encoding='utf-8') as f:
#     text = f.readlines()
# text.sort(key=s)
# with open('./Good_Words_2000_sort.txt', 'a', encoding='utf-8')as f:
#     for i in text:
#         f.write(i)

# with open('./Good_Words_2000_sort.txt', 'r', encoding='utf-8')as f:
#     text = f.readlines()
#
# temp_list = []
# with open('./Good_Words_2000_sort.txt', 'a', encoding='utf-8')as f:
#     for i in text:
#         if '#' in i.strip():
#             continue
#         else:
#             f.write(i)
#
# print(list(set(temp_list)))
# s = '#'.join(['空间真大', '美女房东', '房东服务周到', '购物吃饭方便', '小区环境好', '房子好找', '房东热情好客', '全天热水', '房东是个活地图', '睡的很香', '地铁交通便利', '可以做饭', '设施齐全', '不想走了', '性价比高', '干净卫生', '像家一样', '下次还住这', '停车方便', '可以看海'])
# print(s)

with open('./Good_Words.txt', 'r', encoding='utf-8')as f:
    lines = f.readlines()

with open('../CommentNlp/data16/Good_Words_10000.txt', 'a', encoding='utf-8')as f:
    for i in range(10000):
        f.write(lines[i])