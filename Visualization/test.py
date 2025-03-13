import requests

url = 'http://127.0.0.1:5000/generate/1'
resp = requests.get(url)
print(resp.text)