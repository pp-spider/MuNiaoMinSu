import time
import re
import requests
import random
from LoginWeb.CodeVaild import Vaild
import numpy as np
import cv2
from lxml import etree
import json
from LoginWeb.ToMysql import Mslq
import threading
from datetime import datetime
from threading import Lock
from LoginWeb.add_province import get_pro_city
from LoginWeb.add_province import provinces

crawl_flag = False
mutex = Lock()

session = requests.session()
session.headers = {
    "Origin": "https://www.muniao.com",
    'Referer': 'https://www.muniao.com/',
    'User-Agent': 'Mozilla/5.0(WindowsNT10.0;Win64;x64)AppleWebKit/537.36(KHTML,likeGecko)Chrome/101.0.4951.64Safari/537.36',
}
Prev = Vaild()
pattern = r'\d+(?:\.\d+)?'

list_city = ['beijing', 'shanghai', 'qinhuangdao', 'qingdao', 'chengdu', 'hangzhou', 'dalian', 'chongqing',
             'guangzhou', 'nanjing', 'xian', 'sanya', 'shenzhen', 'weihai', 'wuhan', 'yantai', 'suzhou',
             'tianjin', 'changsha', 'xiamen'
             ]
# benxi
list_city1 = ['yinchuan', 'shizuishan', 'wuzhong', 'guyuan', 'zhongwei', 'wulumuqi', 'kelamayi', 'lasa', 'huhehaote',
              'baotou', 'wuhai', 'chifeng', 'tongliao', 'eerduosi', 'hulunbeier', 'bayannaoer', 'wulanchabu', 'nanning',
              'liuzhou', 'guilin', 'wuzhou', 'beihai', 'chongzuo', 'laibin', 'hezhou', 'yulin', 'baise', 'hechi',
              'qinzhou',
              'fangchenggang', 'guigang', 'haerbin', 'daqing', 'qiqihaer', 'jiamusi', 'jixi', 'hegang', 'shuangyashan',
              'mudanjiang', 'yichun', 'qitaihe', 'heihe', 'suihua', 'changchun', 'jilin', 'siping', 'liaoyuan',
              'tonghua',
              'baishan', 'songyuan', 'baicheng', 'shenyang', 'anshan', 'fushun', 'benxi', 'dandong', 'jinzhou',
              'yingkou',
              'fuxin', 'liaoyang', 'panjin', 'tieling', 'chaoyang', 'huludao', 'shijiazhuang', 'tangshan', 'handan',
              'qinhuangdao', 'baoding', 'zhangjiakou', 'chengde', 'langfang', 'cangzhou', 'hengshui', 'xingtai',
              'jinan',
              'zibo', 'zaozhuang', 'dongying', 'weifang', 'jining', 'taian', 'rizhao', 'laiwu', 'linyi', 'dezhou',
              'liaocheng',
              'heze', 'binzhou', 'zhenjiang', 'changzhou', 'wuxi', 'xuzhou', 'lianyungang', 'huaian', 'yancheng',
              'yangzhou',
              'taizhou', 'nantong', 'suqian', 'hefei', 'bengbu', 'wuhu', 'huainan', 'bozhou', 'fuyang', 'huaibei',
              'chuzhou',
              'anqing', 'chaohu', 'maanshan', 'xuancheng', 'huangshan', 'chizhou', 'tongling', 'jiaxing', 'huzhou',
              'ningbo',
              'jinhua', 'wenzhou', 'lishui', 'shaoxing', 'quzhou', 'zhoushan', 'fuzhou', 'quanzhou', 'sanming',
              'nanping',
              'zhangzhou', 'putian', 'ningde', 'longyan', 'shantou', 'huizhou', 'zhuhai', 'jieyang', 'foshan', 'heyuan',
              'yangjiang', 'maoming', 'zhanjiang', 'meizhou', 'zhaoqing', 'shaoguan', 'chaozhou', 'dongguan',
              'zhongshan',
              'qingyuan', 'jiangmen', 'shanwei', 'yunfu', 'haikou', 'kunming', 'qujing', 'yuxi', 'baoshan', 'zhaotong',
              'lijiang', 'puer', 'lincang', 'guiyang', 'liupanshui', 'zunyi', 'anshun', 'mianyang', 'deyang',
              'guangyuan',
              'zigong', 'panzhihua', 'leshan', 'nanchong', 'neijiang', 'suining', 'guangan', 'luzhou', 'dazhou',
              'meishan',
              'yibin', 'yaan', 'ziyang', 'zhuzhou', 'xiangtan', 'hengyang', 'yueyang', 'chenzhou', 'yongzhou',
              'shaoyang',
              'huaihua', 'changde', 'yiyang', 'zhangjiajie', 'loudi', 'xiangfan', 'yichang', 'huangshi', 'ezhou',
              'suizhou',
              'jingzhou', 'jingmen', 'shiyan', 'xiaogan', 'huanggang', 'xianning', 'zhengzhou', 'luoyang', 'kaifeng',
              'luohe',
              'anyang', 'xinxiang', 'zhoukou', 'sanmenxia', 'jiaozuo', 'pingdingshan', 'xinyang', 'nanyang', 'hebi',
              'puyang',
              'xuchang', 'shangqiu', 'zhumadian', 'taiyuan', 'datong', 'xinzhou', 'yangquan', 'changzhi', 'jincheng',
              'shuozhou',
              'jinzhong', 'yuncheng', 'linfen', 'lvliang', 'xianyang', 'tongchuan', 'yanan', 'baoji', 'weinan',
              'ankang', 'shangluo', 'lanzhou', 'tianshui', 'pingliang', 'jiuquan', 'jiayuguan', 'jinchang', 'wuwei',
              'zhangye', 'qingyang', 'dingxi', 'longnan', 'xining', 'nanchang', 'jiujiang', 'ganzhou', 'jian',
              'yingtan',
              'shangrao', 'pingxiang', 'jingdezhen', 'xinyu']

list_thread_index = [[0, 4], [4, 8], [8, 12], [12, 16], [16, 20]]

xxx = int(len(list_city + list_city1) / 5)
citys_split = [[0, xxx], [xxx, 2 * xxx], [2 * xxx, 3 * xxx], [3 * xxx, 4 * xxx], [4 * xxx, len(list_city + list_city1)]]

msql = Mslq()


def set_flag(f):
    global crawl_flag
    crawl_flag = f
    print('set', crawl_flag)


def get_flag():
    return crawl_flag


def CheckLogin(code):
    url = 'https://www.muniao.com/Login/CheckLogin'
    data = {
        'Account': '17376372303',
        'ValidCode': code,
        'Password': 'lg123456',
    }
    resp = session.post(url, data=data)
    try:
        resp_j = json.loads(resp.json())
        state = resp_j['state']
        print(resp_j)
        if state != 1:
            time.sleep(8)
            CheckLogin(VaildCode())
    except:
        print(resp.text)


def VaildCode():
    random_time = random.random()
    url = f'https://www.muniao.com/Login/SDKEUD_VerifyCode?id={random_time}'
    resp = session.get(url)
    # 确保请求成功
    if resp.status_code == 200:
        image_array = np.asarray(bytearray(resp.content), dtype="uint8")
        image = cv2.imdecode(image_array, cv2.IMREAD_GRAYSCALE)
        oriImage, codeList = Prev.test(image)
        print(codeList)
        cv2.imshow('test', oriImage)
        cv2.waitKey(2000)
        return ''.join(codeList)
    else:
        print(f"请求失败，状态码：{resp.status_code}")
        return None


def getTotalPage(city):
    url = f'https://www.muniao.com/{city}/?tn=mn19091015'
    resp = session.get(url)
    Html = etree.HTML(resp.text)
    try:
        totalpage = Html.xpath('//div[@class="s_mn_page_bar"]/a[last()]/@title')[0]
        return int(totalpage)
    except IndexError:
        print(resp.text)
        print('页数获取失败')
        return 0


def CityRoomList(city, page):
    url = f'https://www.muniao.com/{city}/null-0-0-0-0-0-0-0-{page}.html?tn=mn19091015'
    resp = session.get(url)
    Html = etree.HTML(resp.text)
    data_ids = Html.xpath('//*[@id="Lmain_con"]//li/@data-id')
    data_titles = Html.xpath('//*[@id="Lmain_con"]//li/@data-title')
    return data_ids, data_titles


def RoomDetailData(city, id_, title_):
    # 获取省份和城市中文名称
    try:
        city_name, province = get_pro_city(city)
    except Exception as e:
        city_name, province = None, None
        print("Error: ", city, id_)

    url = f'https://www.muniao.com/room/{id_}.html'
    resp = session.get(url)
    Html = etree.HTML(resp.text)
    roomTypes = Html.xpath('//*[@id="fjxx"]//li/div/span/text()')
    roomTypes[4] = re.findall(pattern, roomTypes[4])[0]
    roomTypes[5] = re.findall(pattern, roomTypes[5])[0]
    roomTypes[6] = re.findall(pattern, roomTypes[6])[0]
    roomTypes[7] = re.findall(pattern, roomTypes[7])[0]
    roomTypes_data = roomTypes[0:8]
    roomTypes_orders = roomTypes[8:]
    room_maintt = Html.xpath('//*[@id="ptss"]/li/span[2]/text()')
    # room_evaluate = Html.xpath('//*[@class="room_evaluate"]/li/div[2]/div[2]/text()')
    room_near = Html.xpath('//*[@id="room_near"]/div[2]/text()')
    surrounding_facilities = room_near[0]
    bus_line = room_near[1]
    room_position = Html.xpath('//*[@class="room-mapPosition"]/div[2]/span[1]/text()')
    room_comments_num = re.findall(pattern, Html.xpath('//*[@id="room_eva"]/div[1]/span/text()')[0])[0]
    room_master_comment_num = re.findall(pattern, Html.xpath('//*[@id="room_eva"]/div[1]/text()')[0])[0]
    room_master_info_url = Html.xpath('//*[@class="room_Rfdimg w_fLeft"]/a/@href')[0]
    room_master_info_name = Html.xpath('//*[@class="room_Rfdimg w_fLeft"]/a/@title')[0]
    price = Html.xpath('//div[@class="room_price"]/span[1]/text()')[0]
    try:
        good_rat = \
            re.findall(pattern, Html.xpath('//div[@class="room_Escorebox"]/div[@class="room_Egood"]/div/text()')[0])[0]
        socres = Html.xpath('//div[@class="room_Escorebox"]/ul[@class="room_Escoremid"]//li/div[3]/@data-score')
        total_score = \
            re.findall(pattern,
                       Html.xpath('//div[@class="room_Escorebox"]/div[@class="room_Escoreright"]/div/text()')[0])[
                0]
    except IndexError:
        good_rat = '-1'
        socres = ['-1', '-1', '-1', '-1']
        total_score = '-1'
    data = [id_, province, city_name, city, title_, room_position, url, price, good_rat,
            total_score] + socres + roomTypes_data
    data.append(surrounding_facilities)
    data.append(bus_line)
    data.append(room_comments_num)
    data.append(room_master_info_url)
    data.append(room_master_info_name)
    data.append(room_master_comment_num)
    data.append(json.dumps(roomTypes_orders))
    data.append(json.dumps(room_maintt))
    # 递归获取所有评论
    room_evaluate = []
    get_all_comments(hid=id_, page=1, temp_list=room_evaluate)
    data.append(json.dumps(room_evaluate))
    return data


def bad_comments(hid, page):
    # url = f'https://www.muniao.com/room/{id_}.html'
    # resp = session.get(url)
    # Html = etree.HTML(resp.text)
    # bad_comments = []
    # try:
    #     room_evaluate = Html.xpath('//*[@class="room_evaluate"]/li/div[2]/div[2]/text()')
    #     socres = Html.xpath('//div[@class="w_fLeft f12"]/span[@class="red"]/text()')
    #     ratings = [int(r) for r in socres]
    #     # 计算每组4个评分的平均值
    #     group_size = 4
    #     average_ratings = []
    #     for i in range(0, len(ratings), group_size):
    #         group = ratings[i:i + group_size]
    #         average = sum(group) / len(group)
    #         average_ratings.append(average)
    #     # 将评论和对应的平均评分组合
    #     results = list(zip(room_evaluate, average_ratings))
    #     for i in results:
    #         if i[1] <= 3:
    #             bad_comments.append(i[0])
    #     return bad_comments
    # except ZeroDivisionError:
    #     return None

    url = f'https://www.muniao.com/Home/GetMoreRaise?roomid={hid}&page={page}'
    resp = session.get(url)
    try:
        data_json = resp.json()
        nextpage = data_json['nextpage']
        comment_list = data_json['list']
        for i in comment_list:
            pingyu = i['pingyu'].replace('\n', ',')
            zhuanghuang = i['zhuanghuang']
            tupian = i['tupian']
            weisheng = i['weisheng']
            fuwu = i['fuwu']
            with mutex:
                if (zhuanghuang + tupian + weisheng + fuwu) / 4 <= 3:
                    with open('./Bad_Words2.txt', 'a', encoding='utf-8') as f:
                        f.write(pingyu + "\n")
                else:
                    with open('./Good_Words2.txt', 'a', encoding='utf-8') as f:
                        f.write(pingyu + "\n")
        if nextpage:
            bad_comments(hid, page + 1)
        else:
            return
    except Exception as e:
        return


def FangDongDetail(url):
    master_id = url.split('/')[-2]
    resp = session.get(url)
    Html = etree.HTML(resp.text)
    try:
        name = Html.xpath('//div[@class="w_landlord_leftp"]/div[@class="w_landlord_name"]/div[1]/text()')[0]
        good_ration = \
            Html.xpath('//div[@class="w_landlord_leftp"]/div[@class="w_landlord_percent"]/div[1]/span/text()')[0]
        good_ration = good_ration[:good_ration.index('%')]
        reply_ration = \
            Html.xpath('//div[@class="w_landlord_leftp"]/div[@class="w_landlord_percent"]/div[2]/span/text()')[0]
        reply_ration = reply_ration[:reply_ration.index('%')]
        reciveOrder_ration = \
            Html.xpath('//div[@class="w_landlord_leftp"]/div[@class="w_landlord_percent"]/div[3]/span/text()')[0]
        reciveOrder_ration = reciveOrder_ration[:reciveOrder_ration.index('%')]
        hids = []
        hids_length = len(Html.xpath('//*[@id="panes"]/div[1]/*'))
        for i in range(hids_length):
            hids.append(Html.xpath(f'//*[@id="panes"]/div[1]/div[{i + 1}]/@data-id')[0])
    except IndexError:
        name = None
        good_ration = None
        reply_ration = None
        reciveOrder_ration = None
        hids = []

    data = [master_id, name, good_ration, reply_ration, reciveOrder_ration, json.dumps(hids)]
    return data


def start_page(citys, full=None):
    # 城市的
    if not full:
        sql_citys = 'SELECT cname FROM homestay_new GROUP BY cname'
        search_conn = msql.connect()
        exisit_citys = msql.search(search_conn, sql_citys)
        list_exisit_citys = []
        for i in exisit_citys:
            list_exisit_citys.append(i[0])
        final_list = [i for i in citys if i not in list_exisit_citys]
    else:
        final_list = citys
    final_list = citys
    # 省份的
    # if not full:
    #     sql_province = 'select province from homestay_new group by province'
    #     search_conn = msql.connect()
    #     exisit_province = [i[0] for i in msql.search(search_conn, sql_province)]
    #     province_city = []
    #     for i in citys:
    #         try:
    #             city_name, province = get_pro_city(i)
    #             province_city.append([i, province])
    #         except TypeError:
    #             print('Error:', i)
    #             continue
    #     final_list = [i[0] for i in province_city if i[1] not in exisit_province]
    #     sql_citys = 'select cname from homestay_new group by cname'
    #     conn = msql.connect()
    #     cur = conn.cursor()
    #     cur.execute(sql_citys)
    #     exists_cities = cur.fetchall()
    #     cur.close()
    #     conn.close()
    #     final_list = [i for i in final_list if i not in exists_cities]
    # else:
    #     final_list = citys

    xxx_ = int(len(final_list) / 10)
    citys_split_ = [[0, xxx_], [xxx_, 2 * xxx_], [2 * xxx_, 3 * xxx_], [3 * xxx_, 4 * xxx_],
                    [4 * xxx_, 5 * xxx_], [5 * xxx_, 6 * xxx_], [6 * xxx_, 7 * xxx_], [7 * xxx_, 8 * xxx_],
                    [8 * xxx_, 9 * xxx_], [9 * xxx_, len(final_list)]]

    conns = []
    for i in range(len(citys_split_)):
        conns.append((msql.connect(), f"Thread_{i}"))

    def start(idx, conn, thread_name):
        sql = "INSERT INTO house (hid,province,city,cname,name,position,url,price,good_ration,total_score,hygiene_score,attitude_score,picture_matching_score,facilities_score,type,house,rent,bed,bed_num,people_num,toilet_num,area,surrounding_facilities,bus_line,room_comments_num,room_master_info_url,room_master_info_name,room_master_comment_num,orders,installation,comment, created) VALUES" \
              " (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)"
        for j in final_list[idx[0]:idx[1]]:
            totalpage = getTotalPage(j)
            for k in range(totalpage):
                data_ids, data_titles = CityRoomList(j, k + 1)
                datas = []
                print(
                    f"\nCity: {j},\tTotalPage: {totalpage},\tCurrentPage: {k + 1} is crwaling,\tDetailList: {len(data_ids)}")
                for i in range(len(data_ids)):
                    data = RoomDetailData(j, data_ids[i], data_titles[i])
                    data.append(formatted_date)
                    datas.append(data)
                    print(f"Data: {data_titles[i]} over,\tNum: {i + 1}")
                    # time.sleep(random.uniform(1, 3))
                    time.sleep(1)
                if len(datas) == 300:
                    msql.write_manay(conn, datas, sql)
                    datas = []
                if k + 1 == totalpage:
                    msql.write_manay(conn, datas, sql)

                print(f"\nCity: {j},\tTotalPage: {totalpage},\tCurrentPage: {k + 1} is over")

    tasks = []
    for i in range(len(citys_split_)):
        tasks.append(threading.Thread(target=start, args=(citys_split_[i], conns[i][0], conns[i][1])))
    for i in tasks:
        i.start()
    for i in tasks:
        i.join()


def start_master():
    conn = msql.connect()
    sql = "INSERT INTO room_master_new (master_id, name, good_ration, reply_ration, reciveOrder_ration, hids, created) VALUES (%s, %s, %s, %s, %s, %s, %s)"
    urls = msql.search(conn,
                       "SELECT room_master_info_url FROM homestay_new GROUP BY room_master_info_url")
    length = len(urls)
    xx = int(length / 5)
    urls_split = [[0, xx], [xx, 2 * xx], [2 * xx, 3 * xx], [3 * xx, 4 * xx], [4 * xx, length]]
    conns = []
    for i in range(5):
        conns.append(msql.connect())

    def start(conn_, idx):
        for ii in range(idx[0], idx[1]):
            data = FangDongDetail(urls[ii][0])
            msql.write(conn_, data, sql)
            print(f"Over: [{ii + 1}/{length}]...")
            time.sleep(0.3)

    tasks = []
    for i in range(5):
        tasks.append(threading.Thread(target=start, args=(conns[i], urls_split[i])))
    for i in tasks:
        i.start()
    for i in tasks:
        i.join()


def start_bad_comments(citys):
    def start(idx):
        for j in citys[idx[0]:idx[1]]:
            totalpage = getTotalPage(j)
            for k in range(totalpage):
                data_ids, data_titles = CityRoomList(j, k + 1)
                print(
                    f"\nCity: {j},\tTotalPage: {totalpage},\tCurrentPage: {k + 1} is crwaling,\tDetailList: {len(data_ids)}")
                e_temp.append((j, k + 1))
                for i in range(len(data_ids)):
                    bad_comments(data_ids[i], page=1)
                    time.sleep(random.uniform(1, 3))

    tasks = []
    for i in range(len(citys_split)):
        tasks.append(threading.Thread(target=start, args=(citys_split[i],)))
    for i in tasks:
        i.start()
    for i in tasks:
        i.join()


def get_all_comments(hid, page, temp_list: list):
    url = f'https://www.muniao.com/Home/GetMoreRaise?roomid={hid}&page={page}'
    resp = session.get(url)
    try:
        data_json = resp.json()
        nextpage = data_json['nextpage']
        comment_list = data_json['list']
        for i in comment_list:
            pingyu = i['pingyu']
            temp_list.append(pingyu)
        if nextpage:
            get_all_comments(hid, page + 1, temp_list)
        else:
            return
    except Exception as e:
        return


def comment_supplement():
    hid_sql = """
    SELECT
        DISTINCT
        hid
    FROM homestay_new;
    """
    conn = msql.connect()
    cur = conn.cursor()
    cur.execute(hid_sql)
    update_sql = """
            UPDATE homestay_new
            SET comment = %s
            WHERE hid = %s
            """
    hids = [i[0] for i in cur.fetchall()]
    for i in hids:
        temp_list = []
        get_all_comments(hid=i, page=1, temp_list=temp_list)
        cur.execute(update_sql, (json.dumps(temp_list, ensure_ascii=False), i))
        conn.commit()
        print(f'{i} 更新成功')
    cur.close()
    conn.cursor()


def start_page_(citys, full=None):
    # 城市的
    if not full:
        sql_citys = 'SELECT cname FROM homestay_new GROUP BY cname'
        search_conn = msql.connect()
        exisit_citys = msql.search(search_conn, sql_citys)
        list_exisit_citys = []
        for i in exisit_citys:
            list_exisit_citys.append(i[0])
        final_list = [i for i in citys if i not in list_exisit_citys]
    else:
        final_list = citys
    final_list = citys

    conn = msql.connect()

    sql = "INSERT INTO house (hid,province,city,cname,name,position,url,price,good_ration,total_score,hygiene_score,attitude_score,picture_matching_score,facilities_score,type,house,rent,bed,bed_num,people_num,toilet_num,area,surrounding_facilities,bus_line,room_comments_num,room_master_info_url,room_master_info_name,room_master_comment_num,orders,installation,comment, created) VALUES" \
          " (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)"
    for j in final_list:
        totalpage = getTotalPage(j)
        for k in range(totalpage):
            data_ids, data_titles = CityRoomList(j, k + 1)
            datas = []
            print(
                f"\nCity: {j},\tTotalPage: {totalpage},\tCurrentPage: {k + 1} is crwaling,\tDetailList: {len(data_ids)}")
            for i in range(len(data_ids)):
                data = RoomDetailData(j, data_ids[i], data_titles[i])
                data.append(formatted_date)
                datas.append(data)
                print(f"Data: {data_titles[i]} over,\tNum: {i + 1}")
                # time.sleep(random.uniform(1, 3))
                time.sleep(1)
            if len(datas) == 300:
                msql.write_manay(conn, datas, sql)
                datas = []
            if k + 1 == totalpage:
                msql.write_manay(conn, datas, sql)
            yield f"\nCity: {j},\tTotalPage: {totalpage},\tCurrentPage: {k + 1} is over"
            print(f"\nCity: {j},\tTotalPage: {totalpage},\tCurrentPage: {k + 1} is over")


def api_crawl(pros):
    set_flag(True)
    # 当前日期和时间
    now = datetime.now()
    # 格式化日期和时间
    formatted_date = now.strftime("%Y-%m-%d")
    for i in pros:
        if not get_flag():
            break
        final_list = [i[1] for i in provinces[i]]

        conn = msql.connect()

        sql = "INSERT INTO house (hid,province,city,cname,name,position,url,price,good_ration,total_score,hygiene_score,attitude_score,picture_matching_score,facilities_score,type,house,rent,bed,bed_num,people_num,toilet_num,area,surrounding_facilities,bus_line,room_comments_num,room_master_info_url,room_master_info_name,room_master_comment_num,orders,installation,comment, created) VALUES" \
              " (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)"
        for j in final_list:
            if not get_flag():
                break
            totalpage = getTotalPage(j)
            for k in range(totalpage):
                if not get_flag():
                    break
                data_ids, data_titles = CityRoomList(j, k + 1)
                datas = []
                print(
                    f"\nCity: {j},\tTotalPage: {totalpage},\tCurrentPage: {k + 1} is crwaling,\tDetailList: {len(data_ids)}")
                for i in range(len(data_ids)):
                    print(crawl_flag, i)
                    if not get_flag():
                        break
                    data = RoomDetailData(j, data_ids[i], data_titles[i])
                    data.append(formatted_date)
                    datas.append(data)
                    print(f"Data: {data_titles[i]} over,\tNum: {i + 1}")
                    yield f"Data: {data_titles[i]} over,\tNum: {i + 1}"
                    # time.sleep(random.uniform(1, 3))
                    time.sleep(1)
                if len(datas) == 300:
                    msql.write_manay(conn, datas, sql)
                    datas = []
                if k + 1 == totalpage:
                    msql.write_manay(conn, datas, sql)
                yield f"\nCity: {j},\tTotalPage: {totalpage},\tCurrentPage: {k + 1} is over"
                print(f"\nCity: {j},\tTotalPage: {totalpage},\tCurrentPage: {k + 1} is over")


code = VaildCode()
CheckLogin(code)


if __name__ == '__main__':
    # 当前日期和时间
    now = datetime.now()
    # 格式化日期和时间
    formatted_date = now.strftime("%Y-%m-%d")
    code = VaildCode()
    CheckLogin(code)
    # comment_supplement()
    # start_page(list_city + list_city1)

    e_temp = []
    try:
        start_bad_comments(list_city + list_city1)
        print(e_temp)
    except:
        print(e_temp)
