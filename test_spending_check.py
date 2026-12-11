#!/usr/bin/env python3
"""spending-check.html 로직 검증 (quickjs + 최소 DOM 스텁).

브라우저 없이 페이지 스크립트를 실제로 실행해 기본값/탭 전환/슬라이더/본전 배지 계산을 확인한다.
"""
import re
import sys
import json
from quickjs import Context

HTML = "spending-check.html"
html = open(HTML, encoding="utf-8").read()

scripts = re.findall(r"<script>(.*?)</script>", html, re.S)
main = [s for s in scripts if "var PRODUCTS" in s][0]

STUB = r"""
var captured = {};
function El(){
  this._html=''; this.textContent=''; this.value='0'; this.className=''; this.style={cssText:''};
  this.offsetWidth=1; this.style.display='';
  this.classList={add:function(){},remove:function(){},contains:function(){return false;}};
}
El.prototype.addEventListener=function(t,f){ this._ev=this._ev||{}; this._ev[t]=f; };
El.prototype.appendChild=function(c){ return c; };
El.prototype.remove=function(){};
El.prototype.select=function(){};
El.prototype.closest=function(){ return null; };
Object.defineProperty(El.prototype,'innerHTML',{get:function(){return this._html;},set:function(v){this._html=String(v);}});
var document = {
  _els:{},
  getElementById:function(id){ if(!this._els[id]) this._els[id]=new El(); return this._els[id]; },
  createElement:function(){ return new El(); },
  body:{appendChild:function(){}},
  addEventListener:function(){},
  execCommand:function(){return true;}
};
var location={search:'@@SEARCH@@',origin:'https://sweet-cucumber.github.io',pathname:'/shoping-connect/spending-check.html'};
var navigator={};
var localStorage={_v:{},getItem:function(k){return this._v[k]||null;},setItem:function(k,v){this._v[k]=v;},removeItem:function(k){delete this._v[k];}};
var sessionStorage={_v:{},getItem:function(k){return this._v[k]||null;},setItem:function(k,v){this._v[k]=v;}};
function fetch(){ return {catch:function(){}}; }
function URLSearchParams(s){
  var m={};
  String(s||'').replace(/^\?/,'').split('&').forEach(function(kv){
    if(!kv) return; var i=kv.indexOf('='); if(i<0){m[kv]='';} else {m[kv.slice(0,i)]=decodeURIComponent(kv.slice(i+1));}
  });
  this.get=function(k){ return Object.prototype.hasOwnProperty.call(m,k)?m[k]:null; };
}
function setTimeout(f,t){ return 0; }
"""

def run(search=""):
    ctx = Context()
    ctx.eval(STUB.replace("@@SEARCH@@", search))
    ctx.eval(main)
    return ctx

def num(s):
    return int(re.sub(r"[^0-9]", "", s or "0"))

fails = []
def check(name, cond, detail=""):
    if cond:
        print(f"  ok   {name}")
    else:
        print(f"  FAIL {name} {detail}")
        fails.append(name)

print("[1] 기본값(배달 주 3회 1.8만)")
ctx = run()
def el(ctx, i): return ctx.eval(f"document._els.{i}")
year = num(ctx.eval("document._els.yearCost.textContent"))
check("1년 = 2,808,000", year == 2808000, year)
month_line = ctx.eval("document._els.monthLine.textContent")
check("월/하루/횟수 표기", "234,000" in month_line.replace(",", "") or num(month_line) > 0, month_line)
items = ctx.eval("document._els.items.innerHTML")
check("배달 대체템 4개", items.count("data-idx=") == 4, items.count("data-idx="))
check("쿠팡 빨간 버튼 존재", "E52528" in items, "")
check("본전 배지(에어프라이어 4번)", "배달 4번 참으면 본전" in items, "")
check("아이폰 신형 전용 대형 박스 없음", "iphoneBig" not in html and "iphoneBig" not in main, "")
eq = ctx.eval("document._els.equiv.innerHTML")
check("아이폰 타일 1.8대 (작은 타일)", ("📱 아이폰 신형" in eq) and (">1.8<span" in eq), eq[:400])
check("그 돈이면 타일 4개", eq.count('class="rounded-xl') == 4, eq.count('class="rounded-xl'))
check("월세·알바 타일", ("자취방 월세" in eq) and ("알바" in eq), "")
check("치킨·야식·제주도 비유 없음", all(w not in html for w in ("치킨", "야식", "제주도", "영화 관람")))
print("   punch:", re.sub(r"<[^>]+>", "", ctx.eval("document._els.punch.innerHTML")))

print("[2] 카테고리 전환 → 카페")
ctx.eval("""
(function(){
  var btn={getAttribute:function(){return 'cafe';}};
  document._els.catBtns._ev.click({target:{closest:function(){return btn;}}});
})();
""")
year = num(ctx.eval("document._els.yearCost.textContent"))
check("카페 1년 = 1,170,000", year == 1170000, year)
items = ctx.eval("document._els.items.innerHTML")
check("카페 대체템 4개", items.count("data-idx=") == 4, items.count("data-idx="))
check("텀블러 배지 5잔", "카페 5번 참으면 본전" in items, "")

print("[3] 카테고리 전환 → PC방 / 세차 / 배터리")
ctx.eval("document._els.catBtns._ev.click({target:{closest:function(){return {getAttribute:function(){return 'pcroom';}};}}});")
check("PC방 기본 1년 = 832,000", num(ctx.eval("document._els.yearCost.textContent")) == 832000, ctx.eval("document._els.yearCost.textContent"))
pc = ctx.eval("document._els.items.innerHTML")
check("PC방 대체템 4개", pc.count("data-idx=") == 4, pc.count("data-idx="))
check("PC방 본전 배지(5번)", "PC방 5번 참으면 본전" in pc, "")
check("PC방 상품(로지텍 G304)", "G304" in pc, "")

ctx.eval("document._els.catBtns._ev.click({target:{closest:function(){return {getAttribute:function(){return 'carcare';}};}}});")
check("세차 기본 1년 = 192,000", num(ctx.eval("document._els.yearCost.textContent")) == 192000, ctx.eval("document._els.yearCost.textContent"))
ca = ctx.eval("document._els.items.innerHTML")
check("세차 대체템 5개", ca.count("data-idx=") == 5, ca.count("data-idx="))
check("세차 개월 배지", "개월 지출이면 본전" in ca, "")
check("세차 상품(디안트·불스원)", ("디안트" in ca) and ("불스원" in ca), "")

ctx.eval("document._els.catBtns._ev.click({target:{closest:function(){return {getAttribute:function(){return 'battery';}};}}});")
check("배터리 기본 1년 = 312,000", num(ctx.eval("document._els.yearCost.textContent")) == 312000, ctx.eval("document._els.yearCost.textContent"))
ba = ctx.eval("document._els.items.innerHTML")
check("배터리 대체템 5개", ba.count("data-idx=") == 5, ba.count("data-idx="))
check("배터리 본전 배지(2번·7번)", ("배터리 대여 2번 참으면 본전" in ba) and ("배터리 대여 7번 참으면 본전" in ba), "")
check("배터리 상품(이어맥·앤커·맥세이프)", ("이어맥" in ba) and ("앤커" in ba) and ("맥세이프" in ba), "")
check("쿠팡 빨간 버튼(배터리 탭)", "E52528" in ba, "")
check("제거된 카테고리 없음", all(k not in html for k in ("laundry", "빨래방", "난방비·전기세", "세탁소")), "")
check("카테고리 탭 5개", ctx.eval("document._els.catBtns.innerHTML").count("data-cat=") == 5, ctx.eval("document._els.catBtns.innerHTML").count("data-cat="))

print("[4] 슬라이더 조작")
ctx.eval("document._els.catBtns._ev.click({target:{closest:function(){return {getAttribute:function(){return 'delivery';}};}}});")
ctx.eval("document._els.freq._ev.input.call({value:'7'});")
check("주 7회 1년 = 6,552,000", num(ctx.eval("document._els.yearCost.textContent")) == 6552000, ctx.eval("document._els.yearCost.textContent"))

print("[5] 금액 칩 조작")
ctx.eval("document._els.amtBtns._ev.click({target:{closest:function(){return {getAttribute:function(){return '25000';}};}}});")
check("2.5만 × 주7 = 9,100,000", num(ctx.eval("document._els.yearCost.textContent")) == 9100000, ctx.eval("document._els.yearCost.textContent"))

print("[6] 공유 링크 복원 (?c=cafe&u=6000&n=10)")
ctx2 = run("?c=cafe&u=6000&n=10")
check("복원 1년 = 3,120,000", num(ctx2.eval("document._els.yearCost.textContent")) == 3120000, ctx2.eval("document._els.yearCost.textContent"))
check("복원 탭 카페 표시", "카페" in ctx2.eval("document._els.catTag.textContent"), ctx2.eval("document._els.catTag.textContent"))

# HTML 쪽 id 존재 확인
ids_in_js = set(re.findall(r'byId\("([^"]+)"\)', main))
ids_in_html = set(re.findall(r'id="([^"]+)"', html))
missing = sorted(ids_in_js - ids_in_html)
check("JS가 참조하는 id 전부 존재", not missing, missing)

print()
if fails:
    print("실패:", fails)
    sys.exit(1)
print("전체 통과")
