from transformers import BertTokenizer, BertModel

# 下载分词器和模型
tokenizer = BertTokenizer.from_pretrained("bert-base-chinese")
model = BertModel.from_pretrained("bert-base-chinese")

# 保存到本地
tokenizer.save_pretrained("./bert-base-chinese")
model.save_pretrained("./bert-base-chinese")