import json
import matplotlib.pyplot as plt
import os
import numpy as np

# 定义文件结构（test和train两组数据）
files = [
    [  # Test Accuracy
        ("BILSTM_BERT_MULTI_ATTENTION_2025-04-12-19-20-51.json", "BiLSTM + BERT + Multi-Attention"),
        ("BILSTM_2025-04-12-18-48-56.json", "BiLSTM"),
        ("BILSTM_MULTI_ATTENTION_2025-04-12-19-05-02.json", "BiLSTM + Multi-Attention")
    ],
    [  # Train Accuracy（文件名含(1)）
        ("BILSTM_BERT_MULTI_ATTENTION_2025-04-12-19-20-51 (1).json", "BiLSTM + BERT + Multi-Attention"),
        ("BILSTM_2025-04-12-18-48-56 (1).json", "BiLSTM"),
        ("BILSTM_MULTI_ATTENTION_2025-04-12-19-05-02 (1).json", "BiLSTM + Multi-Attention")
    ]
]

plt.figure(figsize=(14, 7))
colors = ['#1f77b4', '#ff7f0e', '#2ca02c']  # 每个模型对应颜色
line_styles = ['-', '--']  # 实线=测试，虚线=训练

# 遍历每个模型（三个模型）
for model_idx in range(3):
    # 提取当前模型的名称和颜色
    model_name = files[0][model_idx][1]
    color = colors[model_idx]

    # 分别读取test和train数据
    for data_type_idx in range(2):
        file_name, _ = files[data_type_idx][model_idx]
        file_name = os.path.join('./results/model_data', file_name)
        with open(file_name, 'r') as f:
            data = json.load(f)

        # 提取步骤和准确率
        steps = [entry[1] for entry in data]
        acc = [entry[2] for entry in data]

        # 绘制线条（test用实线，train用虚线）
        label = f"{model_name} ({'Test' if data_type_idx == 0 else 'Train'})"
        plt.plot(
            steps, acc,
            linestyle=line_styles[data_type_idx],
            color=color,
            linewidth=2,
            marker='o' if data_type_idx == 0 else 's',  # 测试数据用圆形标记，训练用方形
            markersize=5,
            label=label
        )

# 图表样式优化
plt.title('Training vs Testing Accuracy Comparison', fontsize=16)
plt.xlabel('Training Steps', fontsize=15)
plt.ylabel('Accuracy (%)', fontsize=15)
plt.ylim(75, 100)
plt.grid(True, linestyle='--', alpha=0.6)
plt.legend(bbox_to_anchor=(1.05, 1), loc='upper left')  # 图例放在右侧
plt.tight_layout()
# 保存图片（关键修改点）
plt.savefig(
    'accuracy_comparison.png',  # 文件名
    dpi=300,                     # 分辨率
    bbox_inches='tight'          # 避免图例被截断
)
plt.show()
