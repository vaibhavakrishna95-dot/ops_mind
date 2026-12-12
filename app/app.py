"""
OpsMind - an operational intelligence platform (Flask)

Layers
  1. Operational intelligence : live telemetry stream, KPIs, incident timeline
  2. Data science             : rolling stats, z-scores, IsolationForest, forecasting
  3. Deep learning            : PyTorch autoencoder on sliding windows (reconstruction error)
  4. Reasoning agent          : perceive -> diagnose -> plan -> act loop with explanations
                                (optional LLM via ANTHROPIC_API_KEY for natural-language Q&A)

Note: "strong AI" (human-level general intelligence) does not exist yet. The agent layer
here is an autonomous, explainable decision loop - the closest practical building block.
"""
import os, threading, time, math, random
from collections import deque

import numpy as np
from flask import Flask, jsonify, render_template, request
from sklearn.ensemble import IsolationForest

try:
    import torch, torch.nn as nn
    HAS_TORCH = True
except Exception:
    HAS_TORCH = False

app = Flask(__name__)

FEATURES = ["cpu", "latency", "errors", "throughput"]
WINDOW = 8
LOCK = threading.Lock()

# ------------------------------------------------------------------ telemetry
class Telemetry:
    """Simulated production system with injectable incidents."""
    def __init__(self):
        self.t = 0
        self.incident = None       # (kind, ticks_left)

    def tick(self):
        self.t += 1
        day = math.sin(self.t / 40.0)
        cpu = 45 + 8 * day + random.gauss(0, 2)
        thr = 1000 + 150 * day + random.gauss(0, 25)
        lat = 120 + 0.6 * (cpu - 45) + random.gauss(0, 5)
        err = max(0, 0.8 + random.gauss(0, 0.15))
        if self.incident:
            kind, left = self.incident
            if kind == "cpu_saturation":
                cpu += 40; lat += 220
            elif kind == "traffic_surge":
                thr *= 2.1; cpu += 25; lat += 120
            elif kind == "dependency_failure":
                err += 9; thr *= 0.55; lat += 60
            elif kind == "slow_database":
                lat += 350
            self.incident = (kind, left - 1) if left > 1 else None
        return dict(t=self.t, ts=time.time(), cpu=min(cpu, 100), latency=lat,
                    errors=err, throughput=max(thr, 0))

SIM = Telemetry()
HISTORY = deque(maxlen=600)
EVENTS = deque(maxlen=50)
STATE = dict(ready=False, ae_threshold=None, mu=None, sd=None, status="training",
             last_diag=None, auto_remediate=True)

# ------------------------------------------------------------------ models
class AE(nn.Module if HAS_TORCH else object):
    def __init__(self, d):
        super().__init__()
        self.net = nn.Sequential(nn.Linear(d, 24), nn.ReLU(), nn.Linear(24, 6), nn.ReLU(),
                                 nn.Linear(6, 24), nn.ReLU(), nn.Linear(24, d))
    def forward(self, x): return self.net(x)

MODELS = {}

def vec(rows):  # list of dict -> (n, 4)
    return np.array([[r[f] for f in FEATURES] for r in rows], dtype=np.float32)

def windows(z):
    return np.stack([z[i:i + WINDOW].ravel() for i in range(len(z) - WINDOW + 1)])

def train_models():
    warm = [SIM.tick() for _ in range(700)]
    X = vec(warm)
    STATE["mu"], STATE["sd"] = X.mean(0), X.std(0) + 1e-6
    Z = (X - STATE["mu"]) / STATE["sd"]
    MODELS["iforest"] = IsolationForest(n_estimators=150, contamination=0.01, random_state=0).fit(Z)
    if HAS_TORCH:
        W = torch.tensor(windows(Z))
        ae = AE(W.shape[1]); opt = torch.optim.Adam(ae.parameters(), 1e-2)
        for _ in range(250):
            opt.zero_grad(); loss = ((ae(W) - W) ** 2).mean(); loss.backward(); opt.step()
        with torch.no_grad():
            err = ((ae(W) - W) ** 2).mean(1).numpy()
        STATE["ae_threshold"] = float(np.percentile(err, 99.5) * 1.5)
        MODELS["ae"] = ae
    HISTORY.extend(warm[-120:])
    STATE.update(ready=True, status="monitoring")

def score_latest():
    """Return anomaly info for the newest window."""
    rows = list(HISTORY)[-WINDOW:]
    if len(rows) < WINDOW: return None
    Z = (vec(rows) - STATE["mu"]) / STATE["sd"]
    out = dict(zscores={f: float(Z[-1][i]) for i, f in enumerate(FEATURES)})
    out["iforest"] = float(-MODELS["iforest"].score_samples(Z[-1:].astype(np.float32))[0])
    out["iforest_flag"] = bool(MODELS["iforest"].predict(Z[-1:])[0] == -1)
    if HAS_TORCH:
        w = torch.tensor(Z.ravel()[None, :])
        with torch.no_grad():
            rec = MODELS["ae"](w)
        per = ((rec - w) ** 2).reshape(WINDOW, 4).mean(0).numpy()
        out["ae_error"] = float(per.mean())
        out["ae_flag"] = bool(per.mean() > STATE["ae_threshold"])
        out["feature_error"] = {f: float(per[i]) for i, f in enumerate(FEATURES)}
    out["anomaly"] = out["iforest_flag"] and (out.get("ae_flag", True))
    return out

def forecast(metric="cpu", horizon=15):
    y = np.array([r[metric] for r in list(HISTORY)[-40:]])
    x = np.arange(len(y))
    a, b = np.polyfit(x, y, 1)
    resid = y - (a * x + b)
    pred = [float(a * (len(y) + h) + b) for h in range(horizon)]
    band = float(resid.std() * 1.96)
    return dict(metric=metric, pred=pred, band=band, slope=float(a))

# ------------------------------------------------------------------ reasoning agent
KNOWLEDGE = {
    "cpu_saturation": dict(
        evidence=lambda z: z["cpu"] + 0.5 * z["latency"] - 0.3 * max(z["throughput"], 0),
        action="Scale out compute / restart hot workers", why="CPU and latency rose without a matching traffic increase"),
    "traffic_surge": dict(
        evidence=lambda z: z["throughput"] + 0.4 * z["cpu"] + 0.2 * z["latency"],
        action="Enable autoscaling and rate-limit low-priority clients", why="Throughput spiked and load followed it"),
    "dependency_failure": dict(
        evidence=lambda z: z["errors"] - 0.6 * z["throughput"],
        action="Open circuit breaker, fail over, roll back last deploy", why="Errors jumped while throughput dropped"),
    "slow_database": dict(
        evidence=lambda z: z["latency"] - 0.8 * abs(z["cpu"]) - 0.5 * abs(z["errors"]),
        action="Kill long queries, add read replica, check indexes", why="Latency rose in isolation (no CPU/error signal)"),
}

def diagnose(info):
    z = info["zscores"]
    raw = {k: v["evidence"](z) for k, v in KNOWLEDGE.items()}
    m = max(raw.values())
    exp = {k: math.exp(min(v - m, 0) * 0.6) for k, v in raw.items()}   # softmax-style belief
    s = sum(exp.values())
    ranked = sorted(((k, exp[k] / s) for k in exp), key=lambda kv: -kv[1])
    top, conf = ranked[0]
    return dict(
        cause=top, confidence=round(conf, 3),
        hypotheses=[dict(cause=k, p=round(p, 3)) for k, p in ranked],
        action=KNOWLEDGE[top]["action"], reasoning=KNOWLEDGE[top]["why"],
        signals={k: round(v, 2) for k, v in z.items()})

def agent_step(info):
    """perceive -> diagnose -> plan -> act"""
    if not info or not info["anomaly"]:
        if STATE["status"] == "incident": STATE["status"] = "monitoring"
        return
    d = diagnose(info)
    d["time"] = time.strftime("%H:%M:%S")
    if STATE["last_diag"] and STATE["last_diag"]["cause"] == d["cause"] \
       and time.time() - STATE["last_diag"].get("_ts", 0) < 15:
        return
    d["_ts"] = time.time()
    STATE["last_diag"] = d; STATE["status"] = "incident"
    EVENTS.appendleft(dict(time=d["time"], level="alert",
                           msg=f"Anomaly: {d['cause']} ({d['confidence']*100:.0f}%) -> {d['action']}"))
    if STATE["auto_remediate"] and d["confidence"] > 0.55 and SIM.incident:
        threading.Timer(4.0, remediate, args=(d["cause"],)).start()

def remediate(cause):
    with LOCK:
        if SIM.incident and SIM.incident[0] == cause:
            SIM.incident = None
            EVENTS.appendleft(dict(time=time.strftime("%H:%M:%S"), level="action",
                                   msg=f"Agent executed remediation for {cause}"))

def loop():
    train_models()
    while True:
        time.sleep(1)
        with LOCK:
            HISTORY.append(SIM.tick())
            info = score_latest()
            STATE["last_info"] = info
            agent_step(info)

# ------------------------------------------------------------------ API
@app.route("/")
def index(): return render_template("index.html")

@app.route("/api/state")
def api_state():
    with LOCK:
        hist = list(HISTORY)[-90:]
        info = STATE.get("last_info")
        return jsonify(ready=STATE["ready"], status=STATE["status"], torch=HAS_TORCH,
                       history=hist, info=info, events=list(EVENTS),
                       diagnosis={k: v for k, v in (STATE["last_diag"] or {}).items() if k != "_ts"} or None,
                       forecast=forecast("cpu") if len(HISTORY) > 40 else None,
                       auto=STATE["auto_remediate"],
                       incident=SIM.incident[0] if SIM.incident else None,
                       ae_threshold=STATE["ae_threshold"])

@app.post("/api/inject")
def api_inject():
    kind = (request.json or {}).get("kind")
    if kind not in KNOWLEDGE: return jsonify(error="unknown incident"), 400
    with LOCK:
        SIM.incident = (kind, 40)
        EVENTS.appendleft(dict(time=time.strftime("%H:%M:%S"), level="info", msg=f"Injected incident: {kind}"))
    return jsonify(ok=True)

@app.post("/api/auto")
def api_auto():
    STATE["auto_remediate"] = bool((request.json or {}).get("on"))
    return jsonify(auto=STATE["auto_remediate"])

@app.post("/api/chat")
def api_chat():
    q = (request.json or {}).get("q", "").strip()
    with LOCK:
        last = list(HISTORY)[-1] if HISTORY else {}
        ctx = dict(status=STATE["status"], metrics={k: round(last.get(k, 0), 1) for k in FEATURES},
                   diagnosis={k: v for k, v in (STATE["last_diag"] or {}).items() if k != "_ts"},
                   recent_events=list(EVENTS)[:5])
    key = os.getenv("ANTHROPIC_API_KEY")
    if key:
        try:
            import anthropic
            r = anthropic.Anthropic(api_key=key).messages.create(
                model=os.getenv("OPSMIND_MODEL", "claude-sonnet-5-5"), max_tokens=500,
                system="You are OpsMind, an SRE copilot. Answer briefly using only this live context: " + str(ctx),
                messages=[{"role": "user", "content": q}])
            return jsonify(answer=r.content[0].text, source="llm")
        except Exception as e:
            pass
    d = ctx["diagnosis"]
    if d:
        ans = (f"System is {ctx['status']}. Most likely cause: {d['cause']} ({d['confidence']*100:.0f}% confidence) - "
               f"{d['reasoning']}. Recommended action: {d['action']}.")
    else:
        ans = f"System is {ctx['status']}. Current metrics: {ctx['metrics']}. No anomalies detected."
    return jsonify(answer=ans, source="rules")

if __name__ == "__main__":
    threading.Thread(target=loop, daemon=True).start()
    app.run(host="0.0.0.0", port=5000, debug=False)
