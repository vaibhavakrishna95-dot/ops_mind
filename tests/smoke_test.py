"""End-to-end smoke test: python tests/smoke_test.py"""
import sys, os, time, threading
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "app"))
import app

threading.Thread(target=app.loop, daemon=True).start()
time.sleep(5)
c = app.app.test_client()
assert c.get("/").status_code == 200
assert c.post("/api/inject", json={"kind": "dependency_failure"}).json["ok"]
time.sleep(8)
s = c.get("/api/state").json
assert s["ready"] and s["events"], "agent produced no events"
print("diagnosis:", s["diagnosis"] and s["diagnosis"]["cause"])
print("chat:", c.post("/api/chat", json={"q": "status?"}).json["answer"])
print("ALL OK")
