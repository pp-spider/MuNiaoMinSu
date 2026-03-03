import time


# 模拟爬虫任务
def run_crawler(province):
    # 模拟爬虫过程
    count = 0
    for i in range(5):
        count += 1
        time.sleep(1)  # 模拟爬虫耗时
    return f"爬虫获取数据{count}"
