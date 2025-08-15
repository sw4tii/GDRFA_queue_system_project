import threading
import requests

def send_checkin():
    payload = {
        "name": "Edward Richtofen",
        "age": 30,
        "service": "Consultation",
        "health_issues": "None",
        "center": "center1"
    }
    r = requests.post("http://127.0.0.1:5000/api/center3/checkin", json=payload)
    print(r.json())

threads = []

for i in range(10):
    t = threading.Thread(target=send_checkin)
    threads.append(t)
    t.start()

for t in threads:
    t.join()
