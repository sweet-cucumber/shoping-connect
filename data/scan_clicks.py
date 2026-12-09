"""abacus 에 기록된 상품별 실제 클릭수를 전수 조회한다.

- mini-apps/shoping-analytics/app.py 와 같은 budget.json(26회/11.5초)을 공유해
  429를 피하고, 429를 맞으면 창이 지난 뒤 재시도한다.
- 결과는 data/click_scan_latest.json 에 쌓이며, 다시 실행하면 이어서 조회한다.
"""
import json
import os
import time
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
PRODUCTS = os.path.join(BASE_DIR, "products.json")
OUT = os.path.join(BASE_DIR, "click_scan_latest.json")
BUDGET = "/workspace/.mini-apps/e3b509df-f99b-4d96-aae1-bc72f7fe823e/budget.json"
NS = "sweet-cucumber-shoping-v1"
URL = f"https://abacus.jasoncameron.dev/get/{NS}/"
RATE_LIMIT = 26
WINDOW = 11.5
_MEM = []  # budget.json 을 못 쓰는 환경(CI)용 메모리 예약 목록

# 배포 검증 때 발생한 테스트 클릭(analytics app.py TEST_OFFSETS 와 동일하게 차감)
TEST_OFFSETS = {"1086": 2, "34": 1, "1061": 1, "9": 1}


def take(n):
    """예약 가능한 만큼만 반환하고 budget.json 을 갱신한다.

    GitHub Actions 처럼 budget.json 이 없는 곳에서도 같은 창 제한을 지키도록
    파일이 없으면 프로세스 안 메모리로 같은 11.5초 창을 센다.
    """
    global _MEM
    now = time.time()
    try:
        with open(BUDGET, encoding="utf-8") as f:
            st = json.load(f)
        use_file = True
    except Exception:
        st = {}
        use_file = False
    hits = [t for t in st.get("hits", []) if now - t < WINDOW]
    if not use_file:
        hits = [t for t in _MEM if now - t < WINDOW]
    free = max(0, RATE_LIMIT - len(hits))
    got = min(n, free)
    if got > 0:
        hits.extend([now] * got)
        if not use_file:
            _MEM = hits
            return got
        tmp = BUDGET + ".tmp"
        try:
            os.makedirs(os.path.dirname(BUDGET), exist_ok=True)
            with open(tmp, "w", encoding="utf-8") as f:
                json.dump({"hits": hits}, f)
            os.replace(tmp, BUDGET)
        except Exception:
            _MEM = hits
    return got


def fetch(key, tries=3):
    for t in range(tries):
        req = urllib.request.Request(URL + key, headers={"User-Agent": "PickleScan/1.0"})
        try:
            with urllib.request.urlopen(req, timeout=6) as resp:
                d = json.loads(resp.read().decode("utf-8"))
                if "error" in d:
                    return 0
                return int(d.get("value", 0))
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return 0
            if e.code == 429:
                time.sleep(12 + t * 3)
                continue
            time.sleep(2)
        except Exception:
            time.sleep(2)
    return None


def load_partial():
    try:
        with open(OUT, encoding="utf-8") as f:
            d = json.load(f)
        return {k: v["raw"] for k, v in (d.get("counts") or {}).items()}
    except Exception:
        return {}


def save_partial(out, total, pass_started=None, full=False):
    counts = {k: {"raw": v, "clicks": max(0, v - TEST_OFFSETS.get(k, 0))} for k, v in out.items()}
    res = {
        "scanned_at": time.strftime("%Y-%m-%d %H:%M:%S"),
        "total": total,
        "done": len(out),
        "full": bool(full),
        "pass_started": pass_started or time.time(),
        "nonzero": {k: v for k, v in counts.items() if v["clicks"] > 0},
        "counts": counts,
    }
    tmp = OUT + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, indent=1)
    os.replace(tmp, OUT)


def load_meta():
    try:
        with open(OUT, encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return {}


def main():
    total = len(json.load(open(PRODUCTS, encoding="utf-8")))
    # FULL_RESCAN=1: 하루 한 번 '전수 조회'를 새로 시작한다.
    #  - 지난 전수 조회가 아직 덜 끝났으면(예: 셸 300초 제한으로 나눠 돌 때) 이어서 조회한다.
    #  - 완료됐거나 6시간이 지났으면 0번부터 새로 읽는다.
    partial = load_partial()
    meta = load_meta()
    full = os.environ.get("FULL_RESCAN") == "1"
    out = partial
    pass_started = float(meta.get("pass_started") or 0)
    if full:
        complete = len(partial) >= total
        stale = (time.time() - pass_started) > 6 * 3600
        if not partial or complete or stale:
            out = {}
            pass_started = time.time()
    pending = [str(i) for i in range(total) if str(i) not in out]
    deadline = time.time() + float(os.environ.get("SCAN_SECONDS", "240"))
    pool = ThreadPoolExecutor(max_workers=8)
    retries = []
    t0 = time.time()

    while pending or retries:
        if time.time() > deadline:
            break
        got = take(26)
        if got <= 0:
            time.sleep(0.8)
            continue
        batch = retries[:got]
        retries = retries[len(batch):]
        need = got - len(batch)
        if need > 0:
            batch += pending[:need]
            pending = pending[need:]
        futs = {pool.submit(fetch, f"prod_{i}"): i for i in batch}
        for f, i in futs.items():
            try:
                v = f.result(timeout=30)
            except Exception:
                v = None
            if v is not None:
                out[i] = v
            else:
                retries.append(i)
        save_partial(out, total, pass_started, full)
        with open(OUT + ".progress", "w", encoding="utf-8") as f:
            json.dump({"done": len(out), "total": total, "left": len(pending) + len(retries),
                       "elapsed": round(time.time() - t0, 1)}, f)
    pool.shutdown(wait=False)
    save_partial(out, total, pass_started, full)
    print("scanned", len(out), "/", total, "left", len(pending) + len(retries))


if __name__ == "__main__":
    main()
