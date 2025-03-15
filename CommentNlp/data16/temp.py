import random

s = '空间真大#美女房东#房东服务周到#购物吃饭方便#小区环境好#房子好找#房东热情好客#全天热水#房东是个活地图#睡的很香#地铁交通便利#可以做饭#设施齐全#不想走了#性价比高#干净卫生#像家一样#下次还住这#停车方便#可以看海'
s_ = s.split('#')

for i in range(20):
    r_int = random.randint(0, len(s_))
    for j in range(5):
        temp = []
        for k in range(r_int):
            temp.append(s_[random.randint(0, len(s_)-1)])
        print('#'.join(temp) + ",1")
