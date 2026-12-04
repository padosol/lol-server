"""팀 이름 연표(개명·인수 이력) · 창단일 · 해체일 SQL.

같은 구단의 옛 이름은 generate.py 가 한 팀으로 묶는다(삼성 갤럭시 → 젠지, SK telecom T1 → T1 ...).
이 파일은 그 팀이 언제 어떤 이름이었는지(esports_team_name_history)와 창단·해체일을 넣는다.

* NAMES 는 시간순. 각 이름은 다음 이름 시작 전날까지 쓴 것으로 본다. 마지막 이름이 지금(또는 해체 때) 이름이고
  generate.py TEAMS 의 현재 이름과 같아야 한다.
* 2013~2014 년에 한 구단이 두 팀을 같이 돌린 시기(T1 K/S, 삼성 White/Blue, kt Arrows/Bullets, 나진 Sword/Shield 등)는
  이력이 겹칠 수 없어서 본류 한 팀만 남겼다. 자매팀 계약은 계약 note 의 "당시 이름" 으로만 남는다.
* 날짜는 발표일(KST) 기준이다. 발표와 실제 적용이 다른 경우(시즌부터 적용 등)는 메모에 적었다.
* 출처는 2026-12-04 열람: ko/en Wikipedia, Liquipedia·Leaguepedia·나무위키(검색 인용), Inven·OSEN·인사이트 등 기사.
  하루 단위 날짜를 확인하지 못한 해체일은 넣지 않는다(DISBANDED_UNKNOWN).

사용: python3 team_lineage.py ../2026-lck-team-lineage.sql
"""
import os
import sys
from datetime import date, timedelta

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import generate as g  # noqa: E402

# 지금 LCK 구단의 옛 팀으로 밝혀져 그 구단에 합친 팀 id (옛 DB 에 남아 있으면 계약·사건을 옮기고 지운다)
#   옛 id: (합칠 팀, 옛 영문 이름 — note 가 빈 계약에 "당시 이름" 으로 붙인다)
ABSORBED = {
    "mvp": ("gen", "MVP Ozone"),
    "najin": ("bro", "NaJin e-mFire"),
    "kongdoo": ("bro", "KONGDOO MONSTER"),
    "hfb": ("bro", "hyFresh BLADE"),
    "igs": ("ns", "I Gaming Star"),
    "sharks": ("ns", "ES Sharks"),
}

# 현재 이름을 이번에 바로잡은 팀 — 옛 DB 에서 note 가 빈 계약은 옛 이름 시절이므로 "당시 이름" 을 붙인다
#   team_id: (옛 영문 이름, 그 이름을 쓴 마지막 날 다음 날 — 이 날 전에 시작한 계약만)
RENAMED_IN_PLACE = {"stardust": ("StarDust", "2016-10-05")}

# team_id: {founded, names: [(코드, 한글 이름, 영문 이름, 시작일, 메모)], disbanded}
LINEAGE = {
    # ------------------------------------------------------------------ LCK 1군
    "t1": {
        "founded": "2012-12-13",
        "names": [
            ("SKT", "SK텔레콤 T1", "SK telecom T1", "2012-12-13", "첫 팀(#1) 하나만 있던 시기"),
            ("SKT", "SK텔레콤 T1 #2", "SK telecom T1 #2", "2013-02-26", "#1·#2 두 팀 운영 — 본류는 #2(→ K)"),
            ("SKK", "SK텔레콤 T1 K", "SK telecom T1 K", "2013-11-12", "자매팀 S 와 함께 운영"),
            ("SKT", "SK텔레콤 T1", "SK telecom T1", "2014-12-02", "K·S 통합 — 2015 시즌 명단 발표일"),
            ("T1", "T1", "T1", "2019-12-08", "LoL 팀명 변경(구단명은 2019-02-25 변경)"),
        ],
    },
    "gen": {
        "founded": "2012-05-07",
        "names": [
            ("MVP", "MVP 화이트", "MVP White", "2012-05-07", None),
            ("MVP", "MVP 오존", "MVP Ozone", "2013-02-01", "네이밍 스폰서 계약"),
            ("SSO", "삼성 갤럭시 오존", "Samsung Galaxy Ozone", "2013-09-07",
             "삼성전자 인수 — 자매팀 MVP Blue 는 Samsung Galaxy Blue"),
            ("SSW", "삼성 갤럭시 화이트", "Samsung Galaxy White", "2014-06-11", None),
            ("SSG", "삼성 갤럭시", "Samsung Galaxy", "2014-11-28", "White·Blue 통합 — 새 명단 발표일"),
            ("KSV", "KSV e스포츠", "KSV eSports", "2017-11-30", "삼성이 KSV 에 매각"),
            ("GEN", "젠지", "Gen.G", "2018-05-04", None),
        ],
    },
    "hle": {
        "founded": "2014-11-15",
        "names": [
            ("HYT", "후야 타이거즈", "HUYA Tigers", "2014-11-15", None),
            ("GET", "GE 타이거즈", "GE Tigers", "2015-01-05", None),
            ("KOO", "KOO 타이거즈", "KOO Tigers", "2015-05-18", None),
            ("TIG", "타이거즈", "Tigers", "2015-11-06", "스폰서 계약 종료"),
            ("ROX", "ROX 타이거즈", "ROX Tigers", "2016-01-06", None),
            ("HLE", "한화생명e스포츠", "Hanwha Life Esports", "2018-04-16", "한화생명 인수"),
        ],
    },
    "kt": {
        "founded": "2012-10-10",
        "names": [
            ("KTA", "KT 롤스터 A", "KT Rolster A", "2012-10-10", "자매팀 KT 롤스터 B(→ Bullets)와 함께 운영"),
            ("KTA", "KT 롤스터 애로우즈", "KT Rolster Arrows", "2013-06-20", "자매팀 Bullets 와 함께 운영"),
            ("KT", "kt 롤스터", "kt Rolster", "2014-12-02", "Arrows·Bullets 통합 — 2015 시즌 명단 발표일"),
        ],
    },
    "dk": {
        "founded": "2017-05-28",
        "names": [
            ("DWG", "담원 게이밍", "DAMWON Gaming", "2017-05-28", None),
            ("DK", "담원 기아", "DWG KIA", "2020-12-22", "기아 네이밍 스폰서 발표 — 2021 시즌부터"),
            ("DK", "디플러스 기아", "Dplus KIA", "2023-01-09", None),
            ("DK", "디플러스 기아", "Dplus Kia", "2025-12-09", "영문 표기만 변경"),
        ],
    },
    "bfx": {
        "founded": "2018-12-18",
        "names": [
            ("SB", "샌드박스 게이밍", "SANDBOX Gaming", "2018-12-18",
             "Team BattleComics 명단·LCK 자리 인수 — 그 전 계약은 Breath Meta·BattleComics 시절"),
            ("LSB", "리브 샌드박스", "Liiv SANDBOX", "2020-12-15", None),
            ("FOX", "피어엑스", "FearX", "2023-12-15", None),
            ("BFX", "BNK 피어엑스", "BNK FEARX", "2024-05-24", "BNK 네이밍 발표 — 2024-06 부터"),
        ],
    },
    "ns": {
        "founded": "2016-05-15",
        "names": [
            ("IGS", "아이 게이밍 스타", "I Gaming Star", "2016-05-15", None),
            ("ESS", "ES 샤크스", "ES Sharks", "2018-01-12", None),
            ("DYN", "팀 다이나믹스", "Team Dynamics", "2019-05-28", "한국e스포츠아카데미 인수"),
            ("NS", "농심 레드포스", "Nongshim RedForce", "2020-12-17", "농심 인수(2020-10-05) 뒤 창단식"),
        ],
    },
    "drx": {
        "founded": "2012-05-07",
        "names": [
            ("IM", "LG-IM", "LG-IM", "2012-05-07", None),
            ("IM", "인크레더블 미라클", "Incredible Miracle", "2013-08-08", "2013~2014 #1·#2 두 팀 운영"),
            ("LZ", "롱주 IM", "LongZhu-IM", "2015-04-13", None),
            ("LZ", "롱주 게이밍", "Longzhu Gaming", "2016-01-04", None),
            ("KZ", "킹존 드래곤X", "KING-ZONE DragonX", "2018-01-08", "킹존 인수"),
            ("DRX", "드래곤X", "DragonX", "2019-10-10", "DRX 법인으로 독립"),
            ("DRX", "DRX", "DRX", "2020-06-07", None),
            ("KRX", "키움 DRX", "KIWOOM DRX", "2026-03-19", "키움증권 MOU"),
        ],
    },
    "dn": {
        "founded": "2016-01-07",
        "names": [
            ("AF", "아프리카 프릭스", "Afreeca Freecs", "2016-01-07",
             "Rebels Anarchy 선수단으로 창단 — 그 전 계약은 Rebels Anarchy 시절"),
            ("KDF", "광동 프릭스", "KWANGDONG FREECS", "2021-12-21", "2022 시즌부터"),
            ("DNF", "DN 프릭스", "DN FREECS", "2024-12-26", None),
            ("DNS", "DN 수퍼스", "DN SOOPers", "2025-12-22", None),
        ],
    },
    "bro": {
        "founded": "2012-02-14",
        "names": [
            ("NJS", "나진 소드", "NaJin Sword", "2012-02-14", "자매팀 NaJin Shield 와 함께 운영"),
            ("NJS", "나진 블랙 소드", "NaJin Black Sword", "2013-06-21", "자매팀 NaJin White Shield 와 함께 운영"),
            ("NJE", "나진 e엠파이어", "NaJin e-mFire", "2014-12-02", "Sword·Shield 통합 — 2015 시즌 명단 발표일"),
            ("EMF", "e엠파이어", "e-mFire", "2016-01-05", "나진 후원 종료"),
            ("KDM", "콩두 몬스터", "KONGDOO MONSTER", "2016-02-19", "콩두컴퍼니 후원"),
            ("BRB", "브리온 블레이드", "BRION BLADE", "2018-11-20", "브리온컴퍼니 인수"),
            ("HFB", "하이프레시 블레이드", "hyFresh BLADE", "2020-06-19", None),
            ("BRO", "프레딧 브리온", "Fredit BRION", "2020-12-16", None),
            ("BRO", "브리온", "BRION", "2023-01-04", None),
            ("BRO", "OK저축은행 브리온", "OKSavingsBank BRION", "2023-05-18", None),
            ("BRO", "한진 브리온", "HANJIN BRION", "2026-01-02", "한진 네이밍 발표 — 2026 LCK 컵은 BRION 으로 출전"),
        ],
    },
    # ------------------------------------------------------------------ LCK 2군 (LCK CL 팀)
    # 본류는 2020-11 ~ 2021-01 에 만든 LCK CL 팀이다. 같은 시기에 따로 돌던 아카데미 팀(T1 Rookies, GEN Academy·Scholars,
    # DK Academy·Youth, LSB Academy, NS Academy, DRX Academy, AF·KDF Academy, BRO Academy 등)은 이력에 넣지 않는다 —
    # 그 시절 계약은 note 의 "당시 이름" 으로 남고, 창단일보다 앞선 계약도 그 팀 시절이다. 2군 개명은 1군과 같은 날이다.
    "t1-a": {
        "founded": "2020-11-13",
        "names": [
            ("T1C", "T1 챌린저스", "T1 Challengers", "2020-11-13", None),
            ("T1A", "T1 이스포츠 아카데미", "T1 Esports Academy", "2023-06-05", "LCK CL 서머 개막 방송 기준"),
        ],
    },
    "gen-a": {
        "founded": "2020-12-16",
        "names": [
            ("GENC", "젠지 챌린저스", "GEN Challengers", "2020-12-16", None),
            ("GGA", "젠지 글로벌 아카데미", "GEN Global Academy", "2023-01-05", "2023 LCK CL 팀명 발표일"),
        ],
    },
    "hle-c": {"founded": "2020-11-19"},  # 개명 없음
    "kt-c": {"founded": "2021-01-12"},  # 개명 없음
    "dk-c": {
        "founded": "2020-11-26",
        "names": [
            ("DWGC", "담원 게이밍 챌린저스", "DWG Challengers", "2020-11-26", None),
            ("DKC", "담원 기아 챌린저스", "DWG KIA Challengers", "2021-01-07", None),
            ("DKC", "디플러스 기아 챌린저스", "DK Challengers", "2023-01-09", None),
        ],
    },
    "bfx-y": {
        "founded": "2020-11-17",
        "names": [
            ("SBC", "샌드박스 게이밍 챌린저스", "SANDBOX Gaming Challengers", "2020-11-17", None),
            ("LSBC", "리브 샌드박스 챌린저스", "LSB Challengers", "2020-12-15", None),
            ("LSBY", "리브 샌드박스 유스", "LSB Youth", "2022-12-28", None),
            ("FOXY", "피어엑스 유스", "FearX Youth", "2023-12-15", None),
            ("BFXY", "BNK 피어엑스 유스", "BFX Youth", "2024-05-24", None),
        ],
    },
    "ns-c": {
        "founded": "2021-01-12",
        "names": [
            ("NSC", "농심 레드포스 챌린저스", "NS Challengers", "2021-01-12", None),
            ("NSEA", "농심 이스포츠 아카데미", "NS ESPORTS ACADEMY", "2023-01-05", None),
            ("NSC", "농심 레드포스 챌린저스", "NS Challengers", "2025-01-01", "월(2025-01)만 확인 — 1일로 둠"),
        ],
    },
    "drx-c": {
        "founded": "2021-01-07",
        "names": [
            ("DRXC", "DRX 챌린저스", "DRX Challengers", "2021-01-07", None),
            ("KRXC", "키움 DRX 챌린저스", "KRX Challengers", "2026-03-19", None),
        ],
    },
    "dn-c": {
        "founded": "2021-01-06",
        "names": [
            ("AFC", "아프리카 프릭스 챌린저스", "AF Challengers", "2021-01-06", None),
            ("KDFC", "광동 프릭스 챌린저스", "KDF Challengers", "2021-12-21", None),
            ("DNFC", "DN 프릭스 챌린저스", "DNF Challengers", "2024-12-26", None),
            ("DNSC", "DN 수퍼스 챌린저스", "DNS Challengers", "2025-12-22", None),
        ],
    },
    "bro-c": {
        "founded": "2020-11-03",
        "names": [
            ("HFBC", "하이프레시 블레이드 챌린저스", "hyFresh BLADE Challengers", "2020-11-03", None),
            ("BROC", "프레딧 브리온 챌린저스", "Fredit BRION Challengers", "2020-12-16", None),
            ("BROC", "브리온 챌린저스", "BRION Challengers", "2023-01-04", None),
            ("BROC", "OK저축은행 브리온 챌린저스", "OKSavingsBank BRION Challengers", "2023-05-18", None),
            ("BROC", "한진 브리온 챌린저스", "BRO Challengers", "2026-01-02", "2026 LCK CL 킥오프는 BRION 으로 출전"),
        ],
    },
    # ------------------------------------------------------------------ 국내 해체 팀
    "griffin": {"disbanded": "2021-01-05"},  # LCK 프랜차이즈 탈락 뒤 해체 발표
    "jag": {
        "founded": "2013-07-10",
        "names": [
            ("JAS", "진에어 그린윙스 스텔스", "Jin Air Green Wings Stealth", "2013-07-10",
             "Hoon Good Day 인수 — 자매팀 Falcons(ex-Eat Sleep Game)와 함께 운영"),
            ("JAG", "진에어 그린윙스", "Jin Air Greenwings", "2014-12-02", "Stealth·Falcons 통합(2014-12) — 2015 시즌 명단 발표일"),
        ],
        "disbanded": "2020-11-17",  # 프랜차이즈 탈락 뒤 해체 발표
    },
    "cj": {
        "names": [
            ("CJF", "CJ 엔투스 프로스트", "CJ Entus Frost", "2013-02-01", "Azubu Frost 에서 개명 — 자매팀 CJ Entus Blaze"),
            ("CJ", "CJ 엔투스", "CJ Entus", "2014-12-02", "Frost·Blaze 통합"),
        ],
        "disbanded": "2017-11-13",  # LoL 팀 해체(전원 계약 종료)
    },
    "sbenu": {"founded": "2013-10-09", "disbanded": "2016-10-07"},  # Prime Optimus 로 창단
    "ever8": {"founded": "2015-01-07", "disbanded": "2019-12-23"},  # Winners 로 창단, 아마추어 전환
    "stardust": {
        "names": [
            ("SD", "스타더스트", "StarDust", "2015-12-05", "출범일 미확인 — 첫 계약일"),
            ("APK", "APK 프린스", "APK Prince", "2016-10-05", None),
            ("SP", "설해원 프린스", "SeolHaeOne Prince", "2020-06-07", None),
        ],
        "disbanded": "2020-11-17",
    },
    "srb": {"founded": "2019-12-02", "disbanded": "2020-06-15"},  # 선수단은 ESC Shane 으로
    "vsg": {"founded": "2018-11-18", "disbanded": "2020-01-14"},  # 시드는 OZ Gaming 에 매각
}

# 해체·소멸은 확인했지만 하루 단위 날짜를 찾지 못해 비워 둔 팀 (관리자 화면에서 확인 뒤 넣는다)
DISBANDED_UNKNOWN = {
    "bbq": "Ever → ESC Ever → bbq OLIVERS → Team ESC → ESC Shane, 2020-08 프랜차이즈 탈락 뒤 해체(2020-12 무렵)",
    "darkwolves": "2017 무렵 소멸",
    "spear": "2022 하반기 LoL 팀 해체",
    "gcbusan": "2021 전에 소멸",
    "banplz": "2017 CK 스프링 뒤 소멸",
}


def d(s):
    return date.fromisoformat(s) if s else None


def q(v):
    return g.q(v)


def check():
    errors = []
    for old, (target, _) in ABSORBED.items():
        if old in g.TEAMS:
            errors.append(f"{old}: generate.TEAMS 에 남아 있음 — {target} 로 합쳐야 한다")
    for tid, item in LINEAGE.items():
        if tid not in g.TEAMS:
            errors.append(f"{tid}: generate.TEAMS 에 없음")
            continue
        names = item.get("names", [])
        founded, disbanded = d(item.get("founded")), d(item.get("disbanded"))
        starts = [d(n[3]) for n in names]
        if starts != sorted(set(starts)):
            errors.append(f"{tid}: 이름 시작일이 시간순이 아니거나 겹친다")
        if names:
            code, ko, en, _, _ = names[-1]
            t_code, t_ko, t_en, _, _, t_since = g.TEAMS[tid]
            if (code, ko, en) != (t_code, t_ko, t_en):
                errors.append(f"{tid}: 마지막 이름 {(code, ko, en)} != generate.TEAMS {(t_code, t_ko, t_en)}")
            if t_since and d(t_since) != starts[-1]:
                errors.append(f"{tid}: 현재 이름 시작일 {starts[-1]} != generate.TEAMS {t_since}")
            if founded and founded > starts[0]:
                errors.append(f"{tid}: 창단일 {founded} 이 첫 이름 {starts[0]} 보다 늦다")
            if disbanded and disbanded < starts[-1]:
                errors.append(f"{tid}: 해체일 {disbanded} 이 마지막 이름 {starts[-1]} 보다 이르다")
        if founded and disbanded and disbanded < founded:
            errors.append(f"{tid}: 해체일이 창단일보다 이르다")
    if errors:
        raise SystemExit("\n".join(errors))


def render():
    out = []
    w = out.append
    teams = list(LINEAGE)
    history = [(tid, n, d(item["names"][i + 1][3]) - timedelta(days=1))
               for tid, item in LINEAGE.items()
               for i, n in enumerate(item.get("names", [])[:-1])]
    w(HEADER.format(teams=len(teams), history=len(history),
                    disbanded=sum(1 for i in LINEAGE.values() if i.get("disbanded")),
                    unknown="\n".join(f"--   {k:<10} {v}" for k, v in DISBANDED_UNKNOWN.items())))

    w("-- 0. 지금 구단의 옛 팀으로 밝혀진 팀을 합친다 (이 팀들로 넣은 계약·사건을 옮기고 팀을 지운다)")
    for old, (target, old_name) in ABSORBED.items():
        w(f"UPDATE app.esports_contract SET note = COALESCE(note, {q('당시 ' + old_name)}), team_id = {q(target)},"
          f" updated_at = CURRENT_TIMESTAMP WHERE team_id = {q(old)};")
        w(f"UPDATE app.esports_career_event SET team_id = {q(target)} WHERE team_id = {q(old)};")
        w(f"UPDATE app.esports_team SET parent_team_id = {q(target)} WHERE parent_team_id = {q(old)};")
    absorbed = ", ".join(q(t) for t in ABSORBED)
    w(f"DELETE FROM app.esports_team_name_history WHERE team_id IN ({absorbed});")
    w(f"DELETE FROM app.esports_team WHERE team_id IN ({absorbed});")
    for tid, (old_name, until) in RENAMED_IN_PLACE.items():
        w(f"UPDATE app.esports_contract SET note = {q('당시 ' + old_name)}, updated_at = CURRENT_TIMESTAMP"
          f" WHERE team_id = {q(tid)} AND note IS NULL AND start_date < {q(d(until))};")
    w("")

    w("-- 1. 지나간 이름 — 이 파일이 다루는 팀의 이력은 지우고 다시 넣는다")
    w(f"DELETE FROM app.esports_team_name_history WHERE team_id IN ({', '.join(q(t) for t in teams)});")
    w("INSERT INTO app.esports_team_name_history (team_id, team_code, name, name_eng, valid_from, valid_to, note)\nVALUES")
    w(",\n".join(f"    ({q(tid)}, {q(code)}, {q(ko)}, {q(en)}, {q(d(start))}, {q(valid_to)}, {q(note)})"
                 for tid, (code, ko, en, start, note), valid_to in history) + ";\n")

    w("-- 2. 현재(또는 해체 때) 이름 · 이름 시작일 · 창단일 · 해체일")
    rows = []
    for tid, item in LINEAGE.items():
        names = item.get("names", [])
        cur = names[-1] if names else None
        rows.append(f"    ({q(tid)}, {q(cur[0]) if cur else 'NULL'}, {q(cur[1]) if cur else 'NULL'}, "
                    f"{q(cur[2]) if cur else 'NULL'}, {q(d(cur[3])) if cur else 'NULL'}, "
                    f"{q(d(item.get('founded')))}, {q(d(item.get('disbanded')))})")
    w("UPDATE app.esports_team AS t\n"
      "   SET team_code    = COALESCE(v.team_code, t.team_code),\n"
      "       name         = COALESCE(v.name, t.name),\n"
      "       name_eng     = COALESCE(v.name_eng, t.name_eng),\n"
      "       name_since   = COALESCE(v.name_since::DATE, t.name_since),\n"
      "       founded_at   = COALESCE(v.founded_at::DATE, t.founded_at),\n"
      "       disbanded_at = v.disbanded_at::DATE,\n"
      "       updated_at   = CURRENT_TIMESTAMP\n"
      "  FROM (VALUES")
    w(",\n".join(rows))
    w("  ) AS v (team_id, team_code, name, name_eng, name_since, founded_at, disbanded_at)\n"
      " WHERE t.team_id = v.team_id;\n")

    w("-- 3. 기본 로스터 SQL 을 먼저 실행했는지 확인 (팀이 하나라도 없으면 전부 되돌린다)")
    w("DO $$\nBEGIN\n"
      f"    IF (SELECT COUNT(*) FROM app.esports_team WHERE team_id IN ({', '.join(q(t) for t in teams)})) <> {len(teams)} THEN\n"
      "        RAISE EXCEPTION '팀이 없습니다 — 2026-lck-baseline-roster.sql 을 먼저 실행하세요';\n"
      "    END IF;\nEND $$;\n")
    w("COMMIT;")
    return "\n".join(out) + "\n"


HEADER = """-- =====================================================================================
-- 팀 이름 연표 — {teams}개 팀의 지나간 이름 {history}건 · 창단일 · 해체일({disbanded}개 팀)
-- =====================================================================================
--
-- 개명·인수로 이름이 바뀐 팀(삼성 갤럭시 → KSV → 젠지, SK telecom T1 → T1 ...)의 지나간 이름을
-- esports_team_name_history 에, 현재 이름의 시작일을 name_since 에 넣는다. 해체한 팀은 disbanded_at 을 넣는다.
-- "당시 팀명" 은 v_esports_team_name_period 로, 팀 상세 API 의 pastNames 로 나온다.
--
-- 정리 규칙
--   * 같은 구단의 옛 이름은 한 팀(team_id)이다. 인수·네이밍 스폰서로 바뀐 것도 같은 팀으로 본다.
--   * 지금 LCK 구단의 옛 팀으로 밝혀진 팀은 그 구단에 합쳤다: MVP Ozone → 젠지, 나진·콩두 몬스터·hyFresh BLADE → 브리온,
--     I Gaming Star·ES Sharks → 농심. (0 번 단계가 옛 DB 의 계약·사건을 옮기고 팀을 지운다.)
--   * 2013~2014 년 자매팀(T1 K/S, 삼성 White/Blue, kt Arrows/Bullets, 나진 Sword/Shield, 진에어 Stealth/Falcons,
--     CJ Frost/Blaze)은 이력이 겹칠 수 없어서 본류 한 팀만 남겼다. 자매팀 시절 계약은 note 의 "당시 이름" 으로 남는다.
--   * 날짜는 발표일(KST). 실제 적용이 늦은 경우(시즌부터 적용)는 이력 note 에 적었다.
--   * 창단일보다 앞선 계약은 날짜를 확인하지 못한 전신 팀 시절이다(DN 의 Rebels Anarchy, BFX 의 Breath Meta 등).
--
-- 해체·소멸은 확인했지만 하루 단위 날짜를 찾지 못해 비워 둔 팀 (관리자 화면 POST /teams/{{id}}/disbandment 로 넣는다)
{unknown}
--
-- 출처 (2026-12-04 열람): ko/en Wikipedia 팀 문서, Liquipedia·Leaguepedia·나무위키(검색 인용),
--   Inven·OSEN·쿠키뉴스·아이뉴스24·아시아경제 등 개명·인수 발표 기사. 원본 표는 roster-source/team_lineage.py.
--
-- 실행: 2026-lck-baseline-roster.sql 다음에 psql 로 실행한다(앱 부팅 때 자동 실행되지 않는다). 다시 실행해도 된다.
--   ★ 이 파일이 다루는 팀의 이름 이력은 지우고 다시 넣는다 — 관리자 화면에서 넣은 개명 이력도 지워진다.
-- 실행 뒤 SELECT * FROM app.v_esports_roster_invalid; 가 0행이어야 한다.
-- =====================================================================================

BEGIN;
"""

if __name__ == "__main__":
    check()
    sql = render()
    open(sys.argv[1], "w", encoding="utf-8").write(sql)
    n_hist = sum(max(len(i.get("names", [])) - 1, 0) for i in LINEAGE.values())
    print(f"teams={len(LINEAGE)} history={n_hist} absorbed={len(ABSORBED)}")
