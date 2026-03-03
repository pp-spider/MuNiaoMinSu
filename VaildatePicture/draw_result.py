import json
import matplotlib.pyplot as plt


# 加载数据
def load_data(filename):
    with open(filename) as f:
        data = json.load(f)
    steps = [entry[1] for entry in data]
    values = [entry[2] for entry in data]
    return steps, values


# 加载三个数据集
train_steps, train_loss = load_data("./results/model_data/train_loss.json")
test_steps, test_acc = load_data("./results/model_data/test_acc.json")
test_steps_loss, test_loss = load_data("./results/model_data/test_loss.json")

# 创建画布和子图
plt.figure(figsize=(14, 8))

# 子图1：损失曲线
ax1 = plt.subplot(2, 1, 1)  # 2行1列，第1个子图
ax1.plot(train_steps, train_loss, 'b-o', markersize=5, label='Train Loss')
ax1.plot(test_steps_loss, test_loss, 'r--s', markersize=5, label='Test Loss')
ax1.set_title('LeNet-5 Training & Testing Loss', fontsize=14)
ax1.set_xlabel('Training Steps', fontsize=12)
ax1.set_ylabel('Loss Value', fontsize=12)
ax1.grid(True, linestyle='--', alpha=0.6)
ax1.legend()
ax1.set_ylim(0, max(train_loss + test_loss) * 1.1)  # 自动调整纵轴范围

# 子图2：准确率曲线
ax2 = plt.subplot(2, 1, 2)  # 2行1列，第2个子图
ax2.plot(test_steps, test_acc, 'g-D', markersize=5, label='Test Accuracy')
ax2.set_title('LeNet-5 Testing Accuracy', fontsize=14)
ax2.set_xlabel('Training Steps', fontsize=12)
ax2.set_ylabel('Accuracy (%)', fontsize=12)
ax2.grid(True, linestyle='--', alpha=0.6)
ax2.legend(loc='lower right')
ax2.set_ylim(60, 100)  # 固定准确率范围

# 调整布局并保存
plt.tight_layout(pad=3.0)
plt.savefig('lenet5_performance.png', dpi=300, bbox_inches='tight')
plt.show()
