"""지역 선택 화면에 쓰는 시도교육청 심볼과 출처.

심볼은 각 교육청 누리집의 상징 안내 페이지에서 2026-12-26에 가져왔다.
여백만 자르고 크기만 줄였으며 색과 모양은 바꾸지 않았다. 교체할 때도 같은 원칙을 지킨다.
사용 조건은 docs/reviews/region-symbols.md에 정리했다.
"""


def _symbol(filename, office, source_url):
    return {
        "image": f"calc/images/regions/{filename}.png",
        "office": office,
        "source_url": source_url,
    }


# 전라남도교육청과 광주광역시교육청은 2026-07-01에 통합되어 같은 심볼을 쓴다.
JEONNAM_GWANGJU = _symbol(
    "jeonnam-gwangju",
    "전남광주통합특별시교육청",
    "https://www.jge.go.kr/jgemain/cm/cntnts/cntntsView.do?mi=2199&cntntsId=1009",
)

REGION_SYMBOLS = {
    "seoul": _symbol("seoul", "서울특별시교육청", "https://www.sen.go.kr/www/office/symbol/symbol.jsp"),
    "busan": _symbol("busan", "부산광역시교육청", "https://www.pen.go.kr/main/cm/cntnts/cntntsView.do?mi=30727&cntntsId=363"),
    "daegu": _symbol("daegu", "대구광역시교육청", "https://www.dge.go.kr/main/cm/cntnts/cntntsView.do?mi=6726&cntntsId=3899"),
    "incheon": _symbol("incheon", "인천광역시교육청", "https://www.ice.go.kr/ice/cm/cntnts/cntntsView.do?mi=10874&cntntsId=943"),
    "gwangju": JEONNAM_GWANGJU,
    "daejeon": _symbol("daejeon", "대전광역시교육청", "https://www.dje.go.kr/sub/info.do?page=0511&m=051101&s=dje"),
    "ulsan": _symbol("ulsan", "울산광역시교육청", "https://use.go.kr/www/office/symbol.jsp"),
    "sejong": _symbol("sejong", "세종특별자치시교육청", "https://www.sje.go.kr/sje/cm/cntnts/cntntsView.do?mi=52223&cntntsId=35383"),
    "gyeonggi": _symbol("gyeonggi", "경기도교육청", "https://www.goe.go.kr/goe/cm/cntnts/cntntsView.do?mi=10284&cntntsId=1418"),
    "gangwon": _symbol("gangwon", "강원특별자치도교육청", "https://www.gwe.go.kr/main/sub.do?key=bTIzMDcyMTEyMDE3Mjk="),
    "chungbuk": _symbol("chungbuk", "충청북도교육청", "https://www.cbe.go.kr/cbe/cm/cntnts/cntntsView.do?mi=11745&cntntsId=35641"),
    "chungnam": _symbol("chungnam", "충청남도교육청", "https://www.cne.go.kr/sub/info.do?m=060701&s=cne&page=06070101"),
    "jeonbuk": _symbol("jeonbuk", "전북특별자치도교육청", "https://www.jbe.go.kr/index.jbe?menuCd=DOM_000000107005001000"),
    "jeonnam": JEONNAM_GWANGJU,
    "gyeongbuk": _symbol("gyeongbuk", "경상북도교육청", "https://www.gbe.kr/main/cm/cntnts/cntntsView.do?mi=4160&cntntsId=9364"),
    "gyeongnam": _symbol("gyeongnam", "경상남도교육청", "https://www.gne.go.kr/www/office/slogan.jsp"),
    "jeju": _symbol("jeju", "제주특별자치도교육청", "https://www.jje.go.kr/index.jje?menuCd=DOM_000000106008000000"),
}

# 출처 안내용 목록. 함께 쓰는 심볼은 한 번만 넣는다.
SYMBOL_SOURCES = list({symbol["office"]: symbol for symbol in REGION_SYMBOLS.values()}.values())
