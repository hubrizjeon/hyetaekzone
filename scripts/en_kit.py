# -*- coding: utf-8 -*-
"""영어판(en.html · hotdeal-en.html) — 외국인 직원용. 2026-12-15 대표 지시.

- en.html 의 혜택 카드(한국어판에서 외국인도 쓸 수 있는 것만)는 야간 갱신이 씁니다.
- 쿠팡 칸은 한국어판과 똑같이 나오도록 scripts/hotdeal.py 가 한국어판을 만든 뒤 여기서 영어로 옮깁니다.
  상품 이름은 쿠팡이 한국어로만 주므로 그대로 둡니다 (구매는 누구나 가능).
- 쿠팡 파트너스 고지 문장(한국어)은 의무 문구라 남기고 영어 설명을 덧붙입니다.
- en.html 에서 관리하는 곳: PARTNERS 마커 안, HOTDEAL-CSS·HZ-KIT-CSS 마커 안, HZ-META, HZ-TRACK, HZ-LANG.
"""
import datetime, re

import site_kit as K

EN_INDEX, EN_HOT = "en.html", "hotdeal-en.html"
MONTHS = ["January", "February", "March", "April", "May", "June", "July", "August",
          "September", "October", "November", "December"]
DAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]

TITLE = "Today’s money-saving deals"
DESC = "Daily deals you can use in Korea — health check-ups, groceries, coffee and Coupang hot deals, in big easy letters."
HOT_TITLE = "🔥 Today’s hot deals"
HOT_DESC = "Coupang Gold Box deals and popular items (Coupang Partners affiliate ads)"

GROUP_EN = {
    "life": ("🧻 Household", "Household"), "food": ("🍚 Food", "Food"), "kitchen": ("🍳 Kitchen", "Kitchen"),
    "beauty": ("💄 Beauty", "Beauty"), "fashion": ("👗 Fashion", "Fashion"), "health": ("💊 Health food", "Health food"),
    "home": ("🛏️ Home & furniture", "Home"), "travel": ("✈️ Travel", "Travel"), "digital": ("📺 Electronics", "Electronics"),
    "baby": ("👶 Baby & kids", "Baby"), "sports": ("⛳ Sports", "Sports"), "pet": ("🐾 Pets", "Pets"),
    "car": ("🚗 Car", "Car"), "book": ("📚 Books", "Books"), "office": ("✏️ Stationery", "Stationery"),
    "toy": ("🧸 Toys & hobbies", "Toys"), "etc": ("🛍️ Other", "Other"),
}

# 글자 그대로 바꾸는 것 (긴 것부터). 화면 글자와 스크립트 안 글자 모두.
PAIRS = [
    # 고지
    ("이 영역은 제휴 링크입니다.", "This section contains affiliate links."),
    ("이 포스팅은 쿠팡 파트너스 활동의 일환으로, 이에 따른 일정액의 수수료를 제공받습니다.",
     "이 포스팅은 쿠팡 파트너스 활동의 일환으로, 이에 따른 일정액의 수수료를 제공받습니다.<br>"
     "(As a Coupang Partners affiliate, we receive a small commission.)"),
    ("구매하셔도 여러분이 내시는 가격은 같습니다.", "Your price stays the same."),
    ("가격·할인율은 수시로 바뀌니 쿠팡에서 최종 가격을 확인해 주세요.", "Prices change often — please check the final price on Coupang."),
    ("여기부터는 제휴 광고입니다", "Affiliate ads below"),
    # 카드
    ("가격은 수시로 바뀝니다 · 쿠팡에서 최종 확인", "Prices change often · check on Coupang"),
    ("구매하러 가기", "Buy on Coupang"),
    ("쿠팡 판매가", "Coupang price"),
    ("🎫 이용권 · 사용 조건은 쿠팡에서 확인", "🎫 Voucher · see terms on Coupang"),
    ("배송비는 쿠팡에서 확인", "shipping fee on Coupang"),
    ("🚀 로켓배송", "🚀 Rocket delivery"), ("📦 일반배송", "📦 Standard delivery"), ("무료배송", "free shipping"),
    ("쿠팡 골드박스 선정 상품", "Coupang Gold Box pick"),
    ("🔥 골드박스 특가", "🔥 Gold Box deals"), ("🔥 골드박스", "🔥 Gold Box"),
    ('<span class="adtag">광고</span>', '<span class="adtag">Ad</span>'), (" · 광고<", " · Ad<"),
    ("쿠팡에서 보기 →", "View on Coupang →"),
    # 머리·꼬리
    ("<title>오늘의 핫딜</title>", "<title>Today’s hot deals</title>"),
    ("← 혜택존으로 돌아가기", "← Back to Benefits"),
    ("오늘의 실속 혜택 · 오늘의 핫딜", "Today’s money-saving deals · Today’s hot deals"),
    ("🔥 오늘의 <b>핫딜</b>", "🔥 Today’s <b>hot deals</b>"),
    ("쿠팡 골드박스 특가와 카테고리별 인기 상품을 모았어요. <b>이 페이지의 상품은 모두 제휴 광고</b>입니다.",
     "Coupang Gold Box deals and popular items by category. <b>All products on this page are affiliate ads.</b> "
     "Product names stay in Korean, as on Coupang — anyone can buy."),
    ("이 페이지의 모든 상품 링크는 쿠팡 파트너스 제휴 링크입니다.", "All product links on this page are Coupang Partners affiliate links."),
    ("※ 가격·배송 조건은 수시로 바뀝니다. 구매 전 쿠팡에서 최종 확인해 주세요.",
     "※ Prices and delivery terms change often. Please check on Coupang before buying."),
    ("쿠팡 가격 확인: ", "Coupang prices checked: "), (" · 가격은 수시로 바뀝니다", " · prices change often"),
    (" · 모두 제휴 광고", " · all affiliate ads"),
    # 메인 핫딜 칸
    ('<div class="cat-title">오늘의 핫딜</div>', '<div class="cat-title">Today’s hot deals</div>'),
    ("쿠팡 골드박스·인기 상품 · 제휴 링크 · ", "Coupang Gold Box & popular items · affiliate links · as of "),
    ("<b>카테고리별로 보기</b>", "<b>Browse by category</b>"),
    ("<b>이번 주 주제별 모음</b>", "<b>This week’s picks by theme</b>"),
    ("🔥 핫딜 상품 전체 보기", "🔥 See all hot deals"),
    # 포인트
    ("🪙 카카오로 로그인하고 사면 포인트가 쌓여요 · <b>1만 P부터 현금</b>으로 받아요",
     "🪙 Log in with Kakao and earn points when you buy · <b>cash out from 10,000 P</b>"),
    ("카카오로 시작하기", "Start with Kakao"),
    ("'🪙 '+d.nick+' 님, 약관 동의만 하면 적립이 시작돼요'", "'🪙 '+d.nick+', agree to the terms to start earning'"),
    ("'동의하러 가기'", "'Agree to terms'"),
    ("'🪙 '+d.nick+' 님 · 쓸 수 있는 포인트 '", "'🪙 '+d.nick+' · points available '"),
    ("' · 적립 예정 '", "' · pending '"), ("'내 적립 보기'", "'My points'"),
    # 검색
    ("🔎 쿠팡 상품 검색", "🔎 Search Coupang"),
    ("예: 물티슈, 기저귀, 에어프라이어", "e.g. 물티슈 (wet wipes), 기저귀 (diapers)"),
    (">검색</button>", ">Search</button>"),
    ("쿠팡 상품을 찾아 제휴 링크로 보여드려요 (광고)", "Shows Coupang products as affiliate links (ad). Korean words work best."),
    ("p.price.toLocaleString('ko-KR')+'원'", "'₩'+p.price.toLocaleString('ko-KR')"),
    ("' (검색 시점)'", "' (at search time)'"), ("p.cat||'쿠팡'", "p.cat||'Coupang'"),
    ("el('span','adtag','광고')", "el('span','adtag','Ad')"),
    ("'Coupang price '", "'Coupang price '"),
    ("'✕ 검색 닫기'", "'✕ Close search'"),
    ("'🔎 “'+q+'” 찾는 중…'", "'🔎 Searching “'+q+'”…'"),
    ("'🔎 “'+q+'” 쿠팡 검색 결과'+(items.length?' '+items.length+'개':'')",
     "'🔎 Coupang results for “'+q+'”'+(items.length?' ('+items.length+')':'')"),
    ("'여기서 바로 보여드리지 못했어요. 아래 버튼을 누르면 쿠팡 검색 결과가 열립니다.'",
     "'We could not show results here. Tap below to open them on Coupang.'"),
    ("'쿠팡에서 “'+q+'” 더 보기 →'", "'More “'+q+'” on Coupang →'"),
    ("'검색이 잠시 안 돼요. 아래 버튼으로 쿠팡에서 바로 찾아보세요.'",
     "'Search is unavailable right now. Use the button below to search on Coupang.'"),
    ("'쿠팡에서 “'+q+'” 찾기 →'", "'Search “'+q+'” on Coupang →'"),
    # 목록·정렬
    ("🗂️ 이번 주 주제별 모음", "🗂️ This week’s picks by theme"),
    ("🔥 오늘의 핫딜 전체", "🔥 All hot deals today"),
    ('aria-label="카테고리"><b>무엇을 볼까요</b>', 'aria-label="Category"><b>What to see</b>'),
    ('aria-label="정렬"><b>순서</b>', 'aria-label="Sort"><b>Order</b>'),
    ("쿠팡 인기순", "Most popular"), ("낮은 가격순", "Lowest price"), ("높은 가격순", "Highest price"),
    (">상품 더 보기<", ">Show more<"),
    ("m.length+'개 상품'", "m.length+' items'"),
    ("'상품 더 보기 (남은 '+left+'개) ↓'", "'Show more ('+left+' left) ↓'"),
    # 링크
    ('href="hotdeal.html', 'href="hotdeal-en.html'),
    ('href="./">', 'href="en.html">'),
]

EN_DATE_SCRIPT = ("<script>(function(){var e=document.getElementById('today');if(e)e.textContent="
                  "new Date().toLocaleDateString('en-US',{weekday:'long',year:'numeric',month:'long',day:'numeric'});})();</script>")

LANG_START, LANG_END = "<!-- HZ-LANG:START", "<!-- HZ-LANG:END -->"
LANG_CSS = """
  .hz-lang{display:flex;justify-content:center;gap:8px;margin:14px 0 4px}
  .hz-lang a{border:2px solid var(--line);border-radius:999px;padding:6px 14px;font-weight:800;font-size:16px;
    color:var(--sub);text-decoration:none;background:var(--card)}
  .hz-lang a[aria-current]{border-color:var(--brand);color:var(--brand)}"""


def lang_block(cur):
    ko = ' aria-current="page"' if cur == "ko" else ""
    en = ' aria-current="page"' if cur == "en" else ""
    return (f'{LANG_START} — scripts/en_kit.py 가 관리 (한국어 ↔ English) -->\n'
            f'  <div class="hz-lang"><a href="./"{ko} lang="ko">🇰🇷 한국어</a>'
            f'<a href="en.html"{en} lang="en">🇺🇸 English</a></div>\n  {LANG_END}\n')


def put_lang(src, cur):
    """언어 전환 버튼 — 목차(또는 그 위 포인트 카드) 바로 위."""
    src = re.sub(r"[ \t]*" + re.escape(LANG_START) + r".*?" + re.escape(LANG_END) + r"\n?", "", src, flags=re.S)
    anchor = src.find("<!-- REWARD-TOP:START")
    if anchor == -1:
        anchor = src.index('<div class="toc">')
    ls = src.rfind("\n", 0, anchor) + 1
    return src[:ls] + "  " + lang_block(cur) + src[ls:]


def stamp_en(now):
    return f"{MONTHS[now.month - 1][:3]} {now.day}, {now.hour % 12 or 12}:{now.minute:02d} {'AM' if now.hour < 12 else 'PM'}"


def today_en(now):
    return f"{DAYS[now.weekday()]}, {MONTHS[now.month - 1]} {now.day}, {now.year}"


def _protect(src):
    """상품 이름(한국어)은 번역하지 않도록 잠시 빼 둔다."""
    keep = []

    def hold(m):
        keep.append(m.group(0))
        return f"\x00{len(keep) - 1}\x00"
    src = re.sub(r'<div class="what">.*?</div>|alt="[^"]*"|<span class="tm-pn">.*?</span>', hold, src, flags=re.S)
    return src, keep


def _restore(src, keep):
    return re.sub(r"\x00(\d+)\x00", lambda m: keep[int(m.group(1))], src)


def translate(src, groups, themes, st_ko, st_en, now):
    src, keep = _protect(src)
    src = src.replace(st_ko, st_en)
    src = re.sub(r"<small>\((.*?) 확인\)</small>", r"<small>(checked \1)</small>", src)
    for th in themes:
        t_en = th.get("title_en") or th["title"]
        src = src.replace(f"「{th['title']}」 쿠팡에서 더 보기 →", f"More “{t_en}” on Coupang →")
        for k in ("why", "sub", "title"):
            if th.get(k) and th.get(k + "_en"):
                src = src.replace(th[k], th[k + "_en"])
    for gid, title, tag, _ in groups:
        t_en, tag_en = GROUP_EN.get(gid, (title, tag))
        src = src.replace(f"쿠팡 {tag} 인기 상품", f"Popular in {tag_en} on Coupang")
        src = src.replace(f'<span class="where">{tag}</span>', f'<span class="where">{tag_en}</span>')
        src = src.replace(title + " ", t_en + " ")
    src = re.sub(r"전체 (\d+)", r"All \1", src)
    src = re.sub(r"(\d[\d,]*)개 상품", r"\1 items", src)
    src = src.replace(st_en + " 기준", st_en)
    src = re.sub(r"\((\d[\d,]*)개\)", r"(\1)", src)
    src = re.sub(r"(\d{1,3}(?:,\d{3})+|\d+)원", r"₩\1", src)
    for ko, en in PAIRS:
        src = src.replace(ko, en)
    src = src.replace("PAGE='hotdeal'", "PAGE='hoten'")
    src = re.sub(r'(<div class="date" id="today">)[^<]*(</div>)', lambda m: m.group(1) + today_en(now) + m.group(2), src, count=1)
    src = src.replace('<html lang="ko">', '<html lang="en">', 1)
    return _restore(src, keep)


def leftovers(src):
    """번역이 안 된 한국어 (상품 이름·고지 문장·스크립트 주석 빼고) — 점검용."""
    s, _ = _protect(src)
    s = re.sub(r"<script>.*?</script>", "", s, flags=re.S)
    s = re.sub(r"<!--.*?-->", "", s, flags=re.S)
    s = re.sub(r'<div class="(ko|gl)">.*?</div>', "", s, flags=re.S)   # 일부러 적은 한국어 (한글 이름·자주 보는 한국어)
    s = s.replace("“오늘드림”", "").replace("The건강보험", "")
    s = s.replace("이 포스팅은 쿠팡 파트너스 활동의 일환으로, 이에 따른 일정액의 수수료를 제공받습니다.", "")
    s = re.sub(r"(물티슈|기저귀) \(", "", s)
    s = s[s.find("<body"):]
    return sorted({x.strip() for x in re.findall(r"[^<>\"\n]*[가-힣][^<>\"\n]*", s) if x.strip()
                   and "한국어" not in x})


def hot_page(page_ko, groups, themes, st_ko, st_en, now, date_script_ko):
    page = translate(page_ko, groups, themes, st_ko, st_en, now)
    page = page.replace(date_script_ko, EN_DATE_SCRIPT)
    head = page[:page.index("</head>")]
    head = K._replace_marked(head, "META", K.meta(HOT_TITLE, HOT_DESC, K.SITE + EN_HOT)
                             .replace('content="ko_KR"', 'content="en_US"'))
    return head + page[page.index("</head>"):]


def en_index(en_src, ko_block, groups, themes, st_ko, st_en, now, css, css_start, css_end, p_start, p_end):
    """en.html — 혜택 부분은 그대로 두고 쿠팡 칸·CSS·공유 미리보기·집계·언어 버튼만 새로."""
    block = translate(ko_block, groups, themes, st_ko, st_en, now)
    s = en_src.rfind("\n", 0, en_src.index(p_start)) + 1
    e = en_src.index(p_end, s) + len(p_end)
    if en_src[e:e + 1] == "\n":
        e += 1
    out = en_src[:s] + block + en_src[e:]
    s, e = out.index(css_start), out.index(css_end) + len(css_end)
    out = out[:s] + css + out[e:]
    if K.CSS_START in out:                  # 공통 장치 CSS(목차 고정 등)도 한국어판과 똑같이
        a, b = out.index(K.CSS_START), out.index(K.CSS_END) + len(K.CSS_END)
        out = out[:a] + K.CSS + out[b:]
    out = K._replace_marked(out, "META", K.meta(TITLE, DESC, K.SITE + EN_INDEX).replace('content="ko_KR"', 'content="en_US"'))
    out = K._replace_marked(out, "TRACK", K.track_block("en"))
    out = put_lang(out, "en")
    # 목차 「🔥 Hot deals」 칸은 항상 영어 핫딜 페이지로
    if 'href="hotdeal-en.html"' not in out[out.index('<div class="toc">'):out.index("</div>", out.index('<div class="toc">'))]:
        raise RuntimeError("en.html 목차에 Hot deals 칸이 없음")
    return out
