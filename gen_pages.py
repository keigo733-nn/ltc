"""產生給 Google 看的靜態頁面（各縣市機構一覽），並更新 index.html 的標題、描述與縣市連結。
每次 update.py 跑完後執行；重複執行不會重複加入。"""
import json, re, html, collections, datetime

BASE = 'https://keigo733-nn.github.io/ltc/'
H = open('index.html', encoding='utf-8').read()
i = H.index('window.__DATA=') + len('window.__DATA='); j = H.index(';</script>', i)
DATA = json.loads(H[i:j].replace('<\\/', '</'))
TODAY = datetime.date.today().isoformat()
m = re.search(r'資料 (\d{4}-\d{2})', H); DATA_DATE = m.group(1) if m else ''

CITIES = [  # (資料裡的縣市, 檔名, 常用寫法)
    ('臺北市', 'taipei', '台北市'),
    ('新北市', 'new-taipei', '新北市'),
    ('桃園市', 'taoyuan', '桃園市'),
    ('基隆市', 'keelung', '基隆市'),
]
e = lambda s: html.escape(str(s or ''), quote=True)
KIND_SHORT = {'老人福利機構': '安養院・養護中心', '護理之家': '護理之家', '住宿式長照機構': '住宿式長照',
              '日照／社區式': '日照・社區式', '榮民之家': '榮民之家'}

CSS = """*{box-sizing:border-box}body{margin:0;font-family:-apple-system,BlinkMacSystemFont,"PingFang TC","Noto Sans TC","Microsoft JhengHei",sans-serif;background:#f6f4ef;color:#22262a;line-height:1.65}
.w{max-width:960px;margin:0 auto;padding:20px 16px 60px}a{color:#2f6f5e}
header h1{font-size:1.55rem;margin:.3em 0}.lead{color:#555}.cta{display:inline-block;margin:10px 0 4px;padding:10px 18px;background:#2f6f5e;color:#fff;border-radius:10px;text-decoration:none;font-weight:600}
nav.c a{margin-right:12px}.toc{background:#fff;border:1px solid #e4e0d6;border-radius:12px;padding:12px 16px;margin:16px 0}.toc a{display:inline-block;margin:2px 10px 2px 0}
h2{font-size:1.2rem;margin:28px 0 8px;padding-top:6px;border-top:2px solid #e4e0d6}
.it{background:#fff;border:1px solid #e4e0d6;border-radius:10px;padding:10px 14px;margin:8px 0}
.it h3{font-size:1.02rem;margin:0 0 2px}.m{font-size:.88rem;color:#555}.tg{display:inline-block;font-size:.78rem;background:#efebe2;border-radius:6px;padding:0 6px;margin:2px 4px 0 0}
footer{margin-top:40px;font-size:.85rem;color:#6b7177}"""


def page(city, slug, common):
    rows = [d for d in DATA if d.get('city') == city]
    by = collections.defaultdict(list)
    for d in rows: by[d.get('dist') or '其他'].append(d)
    dists = sorted(by, key=lambda k: -len(by[k]))
    kc = collections.Counter(d['kind'] for d in rows)
    ksum = '、'.join(f'{KIND_SHORT.get(k, k)} {n} 家' for k, n in kc.most_common())
    short = common.replace('市', '')
    title = f'{short}安養院・護理之家・長照機構一覽（{len(rows)} 家）｜{common}床位、評鑑、地址電話'
    desc = (f'{common}（{city}）{len(rows)} 家安養院、養護中心、護理之家、住宿式長照機構與日照中心，'
            f'依行政區整理床位數、評鑑結果、地址與電話。另可用免費工具依距離、空床、費用篩選。')
    out = [f'''<!DOCTYPE html>
<html lang="zh-Hant"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{BASE}{slug}.html">
<meta property="og:type" content="website"><meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc)}"><meta property="og:url" content="{BASE}{slug}.html"><meta property="og:locale" content="zh_TW">
<script type="application/ld+json">{json.dumps({"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "北北基桃安養院・長照機構查詢", "item": BASE},
        {"@type": "ListItem", "position": 2, "name": f"{short}安養院・長照機構一覽", "item": f"{BASE}{slug}.html"}]}, ensure_ascii=False)}</script>
<style>{CSS}</style></head><body><div class="w">
<nav class="c"><a href="./">← 北北基桃安養院查詢首頁</a></nav>
<header><h1>{e(short)}安養院、護理之家、長照機構一覽</h1>
<p class="lead">{e(common)}（{e(city)}）目前整理了 <b>{len(rows)}</b> 家機構：{e(ksum)}。下面依行政區列出每家的類型、床位、評鑑、地址與電話{('，資料時間 ' + DATA_DATE) if DATA_DATE else ''}。</p>
<p class="lead">想依「離家距離、有沒有空床、預算、失智或插管照顧」篩選，或比較幾家的費用，請用完整查詢工具：</p>
<a class="cta" href="./">開啟查詢工具（免費）</a>
<p class="m">其他縣市：{'　'.join(f'<a href="{s}.html">{c2.replace("市", "")}安養院</a>' for _, s, c2 in CITIES if s != slug)}</p></header>
<div class="toc"><b>行政區：</b>{''.join(f'<a href="#{e(k)}">{e(k)}（{len(by[k])}）</a>' for k in dists)}</div>''']
    for k in dists:
        out.append(f'<h2 id="{e(k)}">{e(short)}{e(k)}安養院・長照機構（{len(by[k])} 家）</h2>')
        for d in sorted(by[k], key=lambda d: (list(KIND_SHORT).index(d['kind']) if d['kind'] in KIND_SHORT else 9, -(d.get('beds') or 0))):
            meta = [KIND_SHORT.get(d['kind'], d['kind']), d.get('attr')]
            if d.get('beds'): meta.append(f"核定 {d['beds']} 床")
            if d.get('eval'): meta.append(f"評鑑 {d['eval']}")
            tags = ''.join(f'<span class="tg">{e(t)}</span>' for t in d.get('tags', []))
            line2 = '　'.join(x for x in [e(d.get('addr')), ('☎ ' + e(d['tel'])) if d.get('tel') else ''] if x)
            out.append(f'<div class="it"><h3>{e(d["name"])}</h3><div class="m">{e("｜".join(x for x in meta if x))}</div>'
                       + (f'<div class="m">{line2}</div>' if line2 else '') + (f'<div>{tags}</div>' if tags else '') + '</div>')
    out.append(f'''<footer><p>資料來源：衛福部、各縣市政府公開資料整理；床位與收費常有變動，入住前請以電話向機構確認。</p>
<p><a href="./">北北基桃安養院・長照機構查詢</a>｜by <a href="https://www.youtube.com/@YellowDebug" rel="noopener">Yellow🚶思考路徑</a></p></footer>
</div></body></html>''')
    open(f'{slug}.html', 'w', encoding='utf-8').write('\n'.join(out))
    return len(rows)


counts = {slug: page(c, slug, cm) for c, slug, cm in CITIES}
print('縣市頁面', counts)

# ---------- index.html：標題、描述、canonical、縣市連結 ----------
N = len(DATA)
TITLE = f'台北安養院・新北・桃園・基隆安養院查詢｜北北基桃 {N} 家長照機構床位、費用、評鑑'
DESC = (f'台北、新北、桃園、基隆 {N} 家安養院、養護中心、護理之家、住宿式長照與日照中心免費查詢：'
        '依距離、空床、費用篩選，含評鑑、違規紀錄、長照補助與申請步驟。')
H = re.sub(r'<title>.*?</title>', f'<title>{e(TITLE)}</title>', H, count=1, flags=re.S)
H = re.sub(r'<meta name="description" content="[^"]*">', f'<meta name="description" content="{e(DESC)}">', H, count=1)
HEAD_EXTRA = (f'<!--seo-->\n<link rel="canonical" href="{BASE}">\n'
              f'<meta property="og:type" content="website"><meta property="og:title" content="{e(TITLE)}">'
              f'<meta property="og:description" content="{e(DESC)}"><meta property="og:url" content="{BASE}"><meta property="og:locale" content="zh_TW">\n'
              '<script type="application/ld+json">' + json.dumps({"@context": "https://schema.org", "@type": "WebSite",
                  "name": "北北基桃安養院・長照機構查詢", "alternateName": ["台北安養院查詢", "北北基桃長照機構查詢"], "url": BASE,
                  "inLanguage": "zh-Hant-TW"}, ensure_ascii=False) + '</script>\n<!--/seo-->')
H = re.sub(r'\n?<!--seo-->.*?<!--/seo-->', '', H, flags=re.S)
H = H.replace('</title>', '</title>\n' + HEAD_EXTRA, 1)

dist_links = []
for c, slug, cm in CITIES:
    dists = collections.Counter(d.get('dist') for d in DATA if d.get('city') == c and d.get('dist'))
    dist_links.append(f'<p style="margin:6px 0"><a href="{slug}.html"><b>{cm.replace("市", "")}安養院・長照機構（{counts[slug]} 家）</b></a>　'
                      + ' '.join(f'<a href="{slug}.html#{e(k)}" style="font-size:.85rem;color:#6b7177">{e(k)}</a>' for k, _ in dists.most_common()) + '</p>')
BLOCK = ('<!--seo-links--><section style="max-width:960px;margin:30px auto 90px;padding:0 16px;font-size:.92rem">'
         '<h2 style="font-size:1.05rem">依縣市瀏覽安養院、護理之家清單</h2>' + ''.join(dist_links) + '</section><!--/seo-links-->')
H = re.sub(r'<!--seo-links-->.*?<!--/seo-links-->', '', H, flags=re.S)
k = H.rindex('</main>'); H = H[:k + len('</main>')] + '\n' + BLOCK + H[k + len('</main>'):]
open('index.html', 'w', encoding='utf-8').write(H)
print('index.html 已更新')
