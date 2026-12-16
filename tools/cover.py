"""sporters 인사이트 표지 (2026.12.16~).

사용법: python3 -I tools/cover.py <spec.json> <out.jpg>

spec.json 예:
{
  "accent": "#3FD08A",            # 분야 색 (아래 ACCENTS 참고)
  "category": "BUSINESS",         # 영문 분야
  "tag": "티켓 리세일",            # 한글 키워드
  "big": "30",                    # 큰 숫자 (없으면 "" → 질문형 레이아웃)
  "unit": "%",                    # 숫자 단위 (accent 색)
  "big_note": "FIFA가 한 장당\n양쪽에서 뗀 수수료",   # 숫자 옆 작은 설명
  "title": "티켓은 팔렸다.\n돈은 아직이다.",
  "subtitle": "월드컵 공식 리세일 판매자들, 몇 달째 대금 미지급",
  "date": "2026.12.17",
  "pages": "01 / 06"
}
"""
import json, sys, html
from playwright.sync_api import sync_playwright

ACCENTS = {  # 분야별 권장 색
    'BUSINESS': '#3FD08A', 'MEDIA': '#4DA3FF', 'TACTICS': '#B98CFF',
    'SCIENCE': '#FF8A4C', 'RULES': '#FFD400', 'TREND': '#FF5FA2',
}

NOISE = ("data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' width='240' height='240'>"
         "<filter id='n'><feTurbulence type='fractalNoise' baseFrequency='.9' numOctaves='2' stitchTiles='stitch'/>"
         "<feColorMatrix values='0 0 0 0 1  0 0 0 0 1  0 0 0 0 1  0 0 0 .55 0'/></filter>"
         "<rect width='100%' height='100%' filter='url(%23n)'/></svg>")


def esc(s):
    return html.escape(s).replace('\n', '<br>')


def build(sp):
    a = sp.get('accent') or ACCENTS.get(sp.get('category', '').upper(), '#3FD08A')
    big = sp.get('big', '')
    figure = ''
    if big:
        figure = f"""
<div class="fig">
  <div class="num">{esc(big)}<span class="unit">{esc(sp.get('unit',''))}</span></div>
  <div class="note">{esc(sp.get('big_note',''))}</div>
</div>"""
    title_top = 790 if big else 540
    title_size = 92 if big else 118
    return f"""<!DOCTYPE html><html><head><meta charset="utf-8"><style>
*{{margin:0;padding:0;box-sizing:border-box}}
body{{width:1080px;height:1350px;background:#0B0C0F}}
.c{{position:relative;width:1080px;height:1350px;overflow:hidden;word-break:keep-all;color:#F4F2EC;
   font-family:'Noto Sans CJK KR',sans-serif;background:#0B0C0F}}
.blob1{{position:absolute;width:980px;height:980px;right:-360px;top:-380px;border-radius:50%;
   background:radial-gradient(circle at 40% 60%,{a} 0%,{a}55 35%,{a}00 70%);filter:blur(40px);opacity:.75}}
.blob2{{position:absolute;width:760px;height:760px;left:-380px;bottom:-420px;border-radius:50%;
   background:radial-gradient(circle,{a}66 0%,{a}00 70%);filter:blur(60px);opacity:.45}}
.noise{{position:absolute;inset:0;background-image:url("{NOISE}");opacity:.09;mix-blend-mode:overlay}}
.frame{{position:absolute;inset:36px;border:1.5px solid rgba(244,242,236,.14);border-radius:28px}}
.top{{position:absolute;top:84px;left:84px;right:84px;display:flex;justify-content:space-between;align-items:center}}
.brand{{font-family:'Inter Display','Inter',sans-serif;font-size:36px;font-weight:800;letter-spacing:-.02em}}
.brand b{{color:{a}}}
.meta{{font-family:'Inter',sans-serif;font-size:21px;letter-spacing:.2em;color:rgba(244,242,236,.6);font-weight:500}}
.pill{{position:absolute;top:250px;left:84px;display:flex;align-items:center;gap:14px;padding:13px 26px;border-radius:999px;
   background:rgba(244,242,236,.07);border:1.5px solid rgba(244,242,236,.18);backdrop-filter:blur(8px);font-size:24px;font-weight:700}}
.pill i{{width:12px;height:12px;border-radius:50%;background:{a};box-shadow:0 0 16px {a}}}
.pill .en{{font-family:'Inter',sans-serif;letter-spacing:.18em;font-size:20px;color:rgba(244,242,236,.75)}}
.fig{{position:absolute;top:372px;left:72px;right:84px;display:flex;align-items:flex-end;gap:34px}}
.num{{font-family:'Inter Display','Inter',sans-serif;font-weight:800;font-size:330px;line-height:.86;letter-spacing:-.06em}}
.unit{{color:{a};font-size:180px;letter-spacing:-.03em;margin-left:6px}}
.note{{font-size:27px;line-height:1.45;color:rgba(244,242,236,.72);font-weight:500;padding-bottom:26px;border-left:3px solid {a};padding-left:20px}}
.title{{position:absolute;top:{title_top}px;left:84px;right:84px;font-size:{title_size}px;line-height:1.14;font-weight:900;letter-spacing:-.035em}}
.sub{{position:absolute;left:84px;right:84px;bottom:190px;font-size:30px;line-height:1.5;color:rgba(244,242,236,.66);font-weight:500}}
.bottom{{position:absolute;left:84px;right:84px;bottom:92px;display:flex;justify-content:space-between;align-items:center;
   padding-top:26px;border-top:1.5px solid rgba(244,242,236,.16);font-family:'Inter',sans-serif;font-size:22px;letter-spacing:.14em;color:rgba(244,242,236,.6)}}
.bottom b{{color:#F4F2EC;font-weight:600}}
</style></head><body><div class="c">
<div class="blob1"></div><div class="blob2"></div><div class="noise"></div><div class="frame"></div>
<div class="top"><div class="brand">sporters<b>•</b></div><div class="meta">INSIGHT — {esc(sp.get('date',''))}</div></div>
<div class="pill"><i></i><span class="en">{esc(sp.get('category','').upper())}</span><span>{esc(sp.get('tag',''))}</span></div>
{figure}
<div class="title">{esc(sp.get('title',''))}</div>
<div class="sub">{esc(sp.get('subtitle',''))}</div>
<div class="bottom"><div><b>{esc(sp.get('pages','01 / 06'))}</b></div><div>SWIPE →</div></div>
</div></body></html>"""


def main():
    sp = json.load(open(sys.argv[1], encoding='utf-8'))
    out = sys.argv[2]
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
        pg = b.new_page(viewport={'width': 1080, 'height': 1350})
        pg.set_content(build(sp)); pg.wait_for_timeout(400)
        pg.screenshot(path=out, type='jpeg', quality=94, clip={'x': 0, 'y': 0, 'width': 1080, 'height': 1350})
        b.close()


if __name__ == '__main__':
    main()
