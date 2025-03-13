import requests

temp = {'username': 'Carter-MN541', 'contpic': 'http://assets.muniao.com/UploadFiles/appimg/header/29.png_150_150.jpg', 'userid': 3438003, 'ping': None, 'zhuanghuang': 5, 'tupian': 5, 'weisheng': 5, 'fuwu': 5, 'pingyu': '挺好的，环境也好，楼下就是小卖铺，吃饭都很方便', 'amount': None, 'orderid': 4075857, 'repingyu': '', 'pingjiatype': 0, 'images': [], 'bigimages': [], 'reimages': [], 'rebigimages': [], 'date': None, 'redate': None}

for i in temp.items():
    print(i)

zhuanghuang = temp['zhuanghuang']
tupian = temp['tupian']
weisheng = temp['weisheng']
fuwu = temp['fuwu']
pingyu = temp['pingyu']
