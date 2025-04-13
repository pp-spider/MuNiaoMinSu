import requests

url = 'http://127.0.0.1:5000/models/results'

resp = requests.get(url)
print(resp.text)
