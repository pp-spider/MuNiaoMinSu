# 木鸟民宿数据分析与情感分析平台 (MuNiaoMinSu)

![Python](https://img.shields.io/badge/Python-3.12-blue.svg)
![PyTorch](https://img.shields.io/badge/PyTorch-2.0+-orange.svg)
![Flask](https://img.shields.io/badge/Flask-2.0+-green.svg)
![License](https://img.shields.io/badge/License-MIT-yellow.svg)

## 📋 项目简介

本项目是一个基于木鸟民宿网站的综合性数据分析与情感分析平台。通过自动化数据采集、深度学习情感分析、交互式可视化等技术手段，实现了对民宿行业数据的全面挖掘与智能分析。

> ⚠️ **重要提示**：本项目包含网络爬虫功能，**仅供学习、研究和教育目的使用**。请在使用前阅读 [免责声明](DISCLAIMER.md)。

项目涵盖四大核心模块：
- **数据采集模块**：多线程爬虫，覆盖100+城市
- **验证码识别模块**：自定义CNN模型自动识别登录验证码
- **情感分析模块**：基于BiLSTM+Attention+BERT的深度情感分析
- **数据可视化模块**：交互式Web仪表盘，支持实时数据展示与分析

---

## 🎯 项目目标

1. **数据获取自动化**：突破反爬机制，实现木鸟民宿网站数据的大规模自动采集
2. **情感智能分析**：构建高精度中文评论情感分析模型，识别用户情感倾向
3. **数据价值挖掘**：通过可视化手段展现民宿行业价格分布、地域特征、用户评价等多维信息
4. **交互式体验**：提供友好的Web界面，支持模型选择、实时分析、动态数据采集等功能

---

## 🏗️ 技术架构

### 整体架构图

```
┌─────────────────────────────────────────────────────────────────────────┐
│                           前端展示层 (Presentation)                       │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐  ┌─────────────────┐ │
│  │   数据概览   │  │  情感分析   │  │  数据采集   │  │   可视化图表     │ │
│  │   Dashboard │  │   ChatBot   │  │   Crawler   │  │   Charts/Maps   │ │
│  └─────────────┘  └─────────────┘  └─────────────┘  └─────────────────┘ │
└─────────────────────────────────────────────────────────────────────────┘
                                    │
                                    ▼
┌─────────────────────────────────────────────────────────────────────────┐
│                           Web服务层 (Flask API)                          │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐  ┌─────────────────┐ │
│  │ /prices     │  │/analyze_sent│  │/data/crawl/*│  │   /chart[1-4]   │ │
│  │ /sentiments │  │ /models/*   │  │  /generate  │  │ /mapdistribution│ │
│  └─────────────┘  └─────────────┘  └─────────────┘  └─────────────────┘ │
└─────────────────────────────────────────────────────────────────────────┘
                                    │
          ┌─────────────────────────┼─────────────────────────┐
          ▼                         ▼                         ▼
┌─────────────────┐    ┌─────────────────────┐    ┌─────────────────────┐
│   数据处理层     │    │    深度学习层        │    │    数据采集层        │
│  ┌───────────┐  │    │  ┌───────────────┐  │    │  ┌───────────────┐  │
│  │ PyEcharts │  │    │  │  BiLSTM       │  │    │  │  Requests     │  │
│  │ WordCloud │  │    │  │  + Attention  │  │    │  │  XPath        │  │
│  │ Jieba分词 │  │    │  │  + BERT       │  │    │  │  多线程爬虫    │  │
│  │ SQL处理   │  │    │  │  Word2Vec     │  │    │  │  验证码识别    │  │
│  └───────────┘  │    │  └───────────────┘  │    │  └───────────────┘  │
└─────────────────┘    └─────────────────────┘    └─────────────────────┘
          │                         │                         │
          └─────────────────────────┼─────────────────────────┘
                                    ▼
                    ┌─────────────────────────────┐
                    │       数据存储层             │
                    │  ┌─────────────────────┐   │
                    │  │     MySQL 8.0+      │   │
                    │  │  (mnhomestay DB)    │   │
                    │  └─────────────────────┘   │
                    └─────────────────────────────┘
```

### 技术栈详解

| 层级 | 技术/框架 | 用途 |
|------|----------|------|
| **前端** | HTML5/CSS3/JavaScript | 用户界面构建 |
| | ECharts | 交互式图表可视化 |
| **后端** | Flask | Web服务框架 |
| | PyMySQL | MySQL数据库连接 |
| **深度学习** | PyTorch | 神经网络框架 |
| | Transformers | BERT预训练模型 |
| | Gensim | Word2Vec词向量训练 |
| | Jieba | 中文分词 |
| **数据处理** | Pandas/NumPy | 数据清洗与处理 |
| | PyEcharts | Python图表生成 |
| | StyleCloud | 词云生成 |
| **爬虫** | Requests | HTTP请求 |
| | lxml/XPath | HTML解析 |
| | OpenCV | 图像处理/验证码识别 |
| **数据库** | MySQL 8.0+ | 数据持久化存储 |

---

## 📁 项目结构

```
mu-niao-min-su/
├── CommentNlp/                     # 评论情感分析模块 (NLP)
│   ├── configs.py                  # 模型配置文件
│   ├── train.py                    # 模型训练脚本
│   ├── train_bert.py               # BERT模型训练
│   ├── valid_api.py                # 模型推理API
│   ├── vaild.py                    # 模型验证工具
│   ├── draw_result.py              # 训练结果可视化
│   ├── label_data_to_sql.py        # 标签数据入库
│   ├── data/                       # 训练数据集
│   │   ├── ChnSentiCorp_htl_all.csv    # 酒店评论数据集
│   │   ├── data_*.csv              # 各类处理数据
│   │   └── Words.txt               # 情感词典
│   ├── data17/                     # 17分类数据集
│   ├── data18/                     # 18分类数据集(主用)
│   │   ├── train_data.csv          # 训练集
│   │   ├── test_data.csv           # 测试集
│   │   ├── word2vec_model.bin      # 预训练词向量
│   │   └── pro_data.py             # 数据预处理
│   ├── models/                     # 模型目录
│   │   ├── model_*.pth             # 训练好的模型文件
│   │   └── model_code/             # 模型架构定义
│   │       ├── lstm.py             # LSTM基础模型
│   │       ├── bilstm.py           # BiLSTM模型
│   │       ├── bilstm_attention.py # BiLSTM+注意力
│   │       ├── bilstm_multi_attention.py  # 多头注意力
│   │       └── bilstm_bert_multi_attention.py  # BERT融合
│   ├── results/                    # 训练结果
│   │   ├── metrics_*.json          # 评估指标
│   │   ├── roc_curve_*.png         # ROC曲线
│   │   └── tensorboard/            # 训练日志
│   ├── stopwords-master/           # 停用词表
│   ├── syno/                       # 同义词扩展
│   └── utils/                      # 工具函数
│       ├── data/                   # 数据处理工具
│       └── label/                  # 标签处理工具
│
├── LoginWeb/                       # 数据采集模块
│   ├── main.py                     # 爬虫主程序(多线程)
│   ├── ToMysql.py                  # MySQL操作封装
│   ├── CodeVaild.py                # 验证码识别调用
│   ├── add_province.py             # 省市数据映射
│   └── sort_data.py                # 数据排序工具
│
├── VaildatePicture/                # 验证码识别模块
│   ├── GetPict.py                  # 验证码图片获取
│   ├── LabelPict.py                # 验证码标注工具
│   ├── ProcessPict.py              # 图片预处理
│   ├── combine_pic.py              # 图片合成
│   ├── Train.py                    # CNN模型训练
│   ├── Vaild.py                    # 验证码识别推理
│   ├── draw_result.py              # 训练结果绘图
│   └── models/                     # 模型定义
│       ├── SelfNet.py              # 自定义CNN网络
│       ├── LeNet.py                # LeNet架构
│       └── AlexNet.py              # AlexNet架构
│
└── Visualization/                  # 可视化与Web服务
    ├── main.py                     # Flask应用主入口
    ├── crawler.py                  # 爬虫调度接口
    ├── core/                       # 核心模块
    │   ├── data_pro.py             # 数据处理与可视化
    │   └── sqls.py                 # SQL语句集合
    ├── templates/                  # HTML模板
    │   ├── index.html              # 主界面
    │   └── homestay.html           # 民宿详情页
    └── static/                     # 静态资源
        ├── *.css                   # 样式文件
        ├── *.js                    # 脚本文件
        └── images/                 # 图片资源
```

---

## ⚖️ 法律声明与使用须知

本项目涉及网络爬虫技术，**仅供个人学习、学术研究和教育交流使用**。

### 使用限制
- 🚫 **禁止商业用途**：不得将爬取的数据用于任何商业活动
- 🚫 **禁止大规模爬取**：请控制请求频率，避免对目标网站造成负担
- ✅ **遵守法律法规**：使用本项目即表示您同意遵守《网络安全法》《数据安全法》等相关法律

### 免责声明
详细的责任限制、侵权处理流程和法律合规要求，请参阅 **[免责声明 (DISCLAIMER.md)](DISCLAIMER.md)**。

**使用本项目即表示您已阅读并同意上述条款。**

---

## 🚀 核心功能实现

### 1. 数据采集系统

#### 1.1 多线程爬虫架构
- **覆盖范围**：全国100+城市（北京、上海、杭州、成都、三亚等）
- **采集内容**：
  - 房源基础信息（价格、位置、房型、面积）
  - 用户评价数据（评分、评论内容）
  - 房东信息（好评率、回复率、接单率）
  - 周边设施信息
- **技术特点**：
  - 10线程并发采集，提升效率
  - Session保持登录状态
  - 验证码自动识别突破反爬
  - 自动去重与增量更新

#### 1.2 验证码识别 (CNN)
- **模型架构**：自定义CNN (SelfNet)
- **输入**：28x28 灰度图像
- **输出**：36个类别（0-9, a-z）
- **准确率**：>95%

```python
# SelfNet 架构
Conv2d(3->32) -> ReLU -> MaxPool ->
Conv2d(32->64) -> ReLU -> MaxPool ->
FC(64*7*7->128) -> ReLU -> FC(128->36)
```

### 2. 情感分析系统

#### 2.1 模型演进路线

| 模型 | 架构特点 | 准确率 | F1 Score | AUC |
|------|---------|--------|----------|-----|
| **BiLSTM** | 双向LSTM基础版 | ~88% | ~0.89 | ~0.93 |
| **BiLSTM+Multi-Attention** | 融合多头注意力机制 | **92.15%** | **0.950** | **0.971** |
| **BiLSTM+BERT+Multi-Attention** | 融合BERT预训练模型 | ~91% | ~0.94 | ~0.96 |

#### 2.2 BiLSTM+Multi-Attention 模型详解

```python
# 模型结构
Input (seq_len=64, embed_dim=100)
    ↓
BiLSTM (hidden_dim=128, num_layers=1)
    ↓ (output: batch, seq_len, 256)
Multi-Head Self-Attention (num_heads=2)
    ↓
Fully Connected (256 -> 2)
    ↓
Softmax -> Output (Positive/Negative)
```

**核心组件**：
- **Word2Vec**：预训练100维词向量
- **BiLSTM**：捕获双向语义依赖
- **多头注意力**：聚焦关键情感词汇
- **早停机制**：防止过拟合，patience=8

#### 2.3 数据增强策略
- 同义词替换（基于同义词林）
- 回译增强（中文->英文->中文）
- 情感词典辅助标注

### 3. 可视化系统

#### 3.1 数据概览面板
- **价格分析**：最高价、最低价、平均价统计
- **价格区间分布**：折线图展示价格-数量关系
- **民宿类型占比**：环形图展示房型分布
- **地域分布**：中国地图热力图

#### 3.2 情感分析面板
- **交互式聊天界面**：输入评论实时分析情感
- **分词可视化**：展示Jieba分词结果
- **模型性能对比**：准确率、AUC、F1指标
- **训练过程曲线**：Loss/Accuracy趋势

#### 3.3 词云生成
- 基于StyleCloud生成艺术化词云
- 支持积极/消极/全部三种模式
- 图标形状映射（汽车/房屋/飞机）

### 4. 数据库设计

**主表结构**：
```sql
-- 房源信息表 house
CREATE TABLE house (
    hid VARCHAR(20) PRIMARY KEY,          -- 房源ID
    province VARCHAR(50),                  -- 省份
    city VARCHAR(50),                      -- 城市
    cname VARCHAR(50),                     -- 城市拼音
    name VARCHAR(200),                     -- 房源名称
    position VARCHAR(200),                 -- 位置
    url VARCHAR(500),                      -- 链接
    price DECIMAL(10,2),                   -- 价格
    good_ration VARCHAR(10),               -- 好评率
    total_score DECIMAL(3,1),              -- 总分
    hygiene_score DECIMAL(3,1),            -- 卫生评分
    attitude_score DECIMAL(3,1),           -- 态度评分
    picture_matching_score DECIMAL(3,1),   -- 图片匹配度
    facilities_score DECIMAL(3,1),         -- 设施评分
    type VARCHAR(50),                      -- 房型
    house VARCHAR(50),                     -- 户型
    rent VARCHAR(50),                      -- 出租方式
    bed VARCHAR(20),                       -- 床型
    bed_num INT,                           -- 床数量
    people_num INT,                        -- 可容纳人数
    toilet_num INT,                        -- 卫生间数
    area VARCHAR(20),                      -- 面积
    surrounding_facilities TEXT,           -- 周边设施
    bus_line TEXT,                         -- 公交线路
    room_comments_num INT,                 -- 评论数
    room_master_info_url VARCHAR(500),     -- 房东链接
    room_master_info_name VARCHAR(100),    -- 房东名称
    room_master_comment_num INT,           -- 房东评论数
    orders JSON,                           -- 订单规则
    installation JSON,                     -- 设施列表
    comment JSON,                          -- 评论列表
    created DATE                           -- 创建日期
);
```

---

## 📊 实现成果

### 1. 数据采集成果
- ✅ 覆盖 **100+** 城市
- ✅ 采集房源数据 **100,000+**
- ✅ 用户评论数据 **500,000+**
- ✅ 支持增量更新与自动去重

### 2. 模型性能指标

#### BiLSTM + Multi-Attention 最佳模型
```json
{
    "model_name": "BILSTM_MULTI_ATTENTION",
    "test_accuracy": 92.15,
    "test_precision": 0.949,
    "test_recall": 0.952,
    "test_f1": 0.950,
    "test_auroc": 0.971,
    "confusion_matrix": [[211, 51], [47, 939]]
}
```

#### 模型对比

![模型准确率对比](CommentNlp/accuracy_comparison.png)

### 3. 可视化效果

#### 数据概览面板
![数据概览](img.png)

#### 情感分析面板
![情感分析](img1.png)

#### 实时数据采集
![数据采集](img2.png)

---

## 🔧 部署与运行

> ⚠️ **再次提醒**：在开始部署和使用前，请务必阅读 [免责声明](DISCLAIMER.md)。本项目仅供学习交流，请勿用于商业用途或大规模数据爬取。

### 环境要求

- Python 3.12+
- MySQL 8.0+
- CUDA 11.8+ (GPU训练可选)
- 内存：16GB+ (推荐)

### 安装依赖

```bash
# 创建conda环境
conda create -n muniao python=3.12
conda activate muniao

# 安装核心依赖
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118
pip install flask pymysql pandas numpy
pip install transformers gensim jieba pyecharts
pip install opencv-python lxml requests stylecloud
pip install torchmetrics scikit-learn matplotlib
```

### 数据库配置

```python
# LoginWeb/ToMysql.py 修改数据库配置
self.host = 'localhost'
self.port = 3306
self.user = 'root'
self.password = 'your_password'
self.database = 'mnhomestay'
```

### 启动服务

```bash
# 1. 启动Web可视化服务
cd Visualization
python main.py

# 2. 启动数据采集 (单独终端)
cd LoginWeb
python main.py

# 3. 训练情感分析模型 (可选)
cd CommentNlp
python train.py
```

### 访问地址

- Web界面：http://localhost:5000
- API接口：http://localhost:5000/api/

---

## 📈 未来展望

### 功能扩展
- [ ] 引入多模态分析（图片+文本）
- [ ] 实时数据流处理（Spark Streaming）
- [ ] 用户画像与推荐系统
- [ ] 价格预测模型

### 模型优化
- [ ] 尝试ERNIE、RoBERTa等中文预训练模型
- [ ] 引入对抗训练提升鲁棒性
- [ ] 模型量化与部署优化

### 工程优化
- [ ] Docker容器化部署
- [ ] 分布式爬虫架构
- [ ] 引入Redis缓存层

---

## 📄 许可证

本项目采用 [MIT License](LICENSE) 开源许可证。

---

## 🙏 致谢

- [木鸟民宿](https://www.muniao.com/) 提供数据源
- [BERT-base-Chinese](https://huggingface.co/bert-base-chinese) 预训练模型
- [哈尔滨工业大学停用词表](https://github.com/goto456/stopwords)

---

**项目作者**：MuNiaoMinSu Team
**更新时间**：2025年
