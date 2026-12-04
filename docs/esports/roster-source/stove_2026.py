"""2026-27 LCK 스토브리그(FA 시장 개장 2026-11-17 후) SQL.

출처: 나무위키 LCK 스토브리그/2026 — 재계약(개장 후 칸)·이적·콜업 표 중 LCK 1군 관련 행 (2026-12-02 열람).
     새 인물의 직전 소속은 개인 문서의 소속 목록.
커리어 SQL(generate.py) 을 적용한 DB 위에 실행한다. 직전 계약은 generate.py 가 만드는 계약에서 찾는다.

사용: python3 stove_2026.py ../2026-lck-stove-league.sql
"""
import os
import sys
from datetime import date, timedelta

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import generate as g  # noqa: E402

P, HC, C = g.P, g.HC, g.C
MARKET_OPEN = date(2026, 11, 17)

NEW_TEAMS = {"gx": ("GX", "GIANTX", "GIANTX", "lec", None, None)}
g.TEAMS.update(NEW_TEAMS)

# id: (활동명, 실명, 생년월일, 선수 포지션)
NEW_PEOPLE = {
    "easyhoon": ("Easyhoon", "이지훈", "1992-11-23", None),
    "frog": ("Frog", "이민회", "2005-06-30", "TOP"),
    "sharvel": ("Sharvel", "김단우", "2007-08-26", "JGL"),
    "setab": ("SeTab", "송경진", "2004-10-13", "MID"),
    "bluffing": ("Bluffing", "박규용", "2008-12-07", "SPT"),
    "cloud": ("Cloud", "문현호", "2007-04-25", "SPT"),
    "noah": ("Noah", "오현택", "2001-10-04", "AD"),
    "thanatos": ("Thanatos", "박승규", "2004-05-01", "TOP"),
    "deft": ("Deft", "김혁규", "1996-10-23", "AD"),
    "roach": ("Roach", "김강희", "1999-01-31", None),
    "umti": ("UmTi", "엄성현", "1999-06-02", "JGL"),
    "onfleek": ("OnFleek", "김장겸", "1997-12-20", None),
    "ssumday": ("Ssumday", "김찬호", "1996-07-03", None),
    "bono": ("bonO", "김기범", "1995-02-27", None),
    "zzus": ("Zzus", "장준수", "1998-08-30", None),
}

# 새 인물의 스토브리그 전 소속 (id, 팀, 역할, 시작, 끝, 메모)
NEW_HISTORY = [
    ("easyhoon", "t1", C, "2026-04-23", "2026-11-17", "만료일 미확인 — 2026 시즌 계약 공통 만료일"),
    ("frog", "drx-c", P, "2023-05-23", "2026-07-28", "소속 라벨이 로고뿐 — KRX 2군으로 봄"),
    ("frog", "drx", P, "2026-07-29", "2026-11-16", None),
    ("sharvel", "dk-c", P, "2022-06-15", "2026-06-28", "당시 DK Youth · DK Challengers"),
    ("sharvel", "dn", P, "2026-06-29", "2026-11-17", None),
    ("setab", "tt", P, "2024-12-12", "2025-11-26", None),
    ("setab", "ns-c", P, "2025-11-27", "2026-11-16", None),
    ("bluffing", "hle-c", P, "2023-10-20", "2026-11-16", "당시 HLE Academy · HLE Challengers"),
    ("cloud", "t1-a", P, "2023-09-27", "2023-11-24", "당시 T1 Esports Academy Rookies"),
    ("cloud", "t1-a", P, "2023-12-28", "2026-11-16", None),
    ("noah", "gx", P, "2025-01-16", "2026-11-14", None),
    ("thanatos", "c9", P, "2024-04-16", "2026-11-24", "당시 Cloud9 Kia"),
    ("deft", "drx", P, "2021-12-04", "2022-11-22", None),
    ("deft", "dk", P, "2022-11-23", "2023-11-21", "당시 Dplus KIA"),
    ("deft", "kt", P, "2023-11-25", "2024-11-18", None),
    ("roach", "t1-a", C, "2021-12-06", "2022-11-22", "당시 T1 Challengers"),
    ("roach", "t1", C, "2022-11-28", "2024-11-14", None),
    ("umti", "jag", P, "2019-12-05", "2020-11-17", None),
    ("umti", "bro", P, "2020-12-04", "2023-11-21", "당시 OKSavingsBank BRION"),
    ("umti", "tl", P, "2023-11-29", "2025-06-13", None),
    ("ssumday", "bro-c", C, "2026-06-23", "2026-11-16", None),
    ("bono", "ns-c", C, "2024-11-22", "2026-11-17", None),
    ("zzus", "kt-c", C, "2024-12-18", "2026-11-20", "당시 KT Academy"),
]

# 스토브리그 계약 (id, 발표일 = 새 계약 시작일, 팀, 역할, 새 만료일, 메모)
MOVES = [
    # 재계약 (FA 시장 개장 후)
    ("vicla", "2026-11-17", "bfx", P, "2027-11-15", None),
    ("minit", "2026-11-17", "dn", C, "2027-11-15", None),
    ("ggoong", "2026-11-17", "dn", HC, "2028-11-20", "감독 대행 → 감독"),
    ("mowgli", "2026-11-17", "hle", HC, "2027-11-15", "코치 → 감독"),
    ("kingen", "2026-11-18", "ns", P, "2028-11-20", None),
    ("calix", "2026-11-18", "ns", P, "2028-11-20", None),
    ("showmaker", "2026-11-19", "dk", P, "2027-11-15", None),
    ("smash", "2026-11-19", "dk", P, "2027-11-15", None),
    ("cvmax", "2026-11-19", "dk", HC, "2027-11-15", None),
    ("easyhoon", "2026-11-24", "t1", C, "2027-11-15", None),
    ("nova", "2026-12-02", "gen", C, "2027-11-15", None),
    # 이적·영입
    ("onfleek", "2026-11-17", "bro", C, "2027-11-15", None),
    ("crazy", "2026-11-17", "dn", C, "2027-11-15", None),
    ("cuzz", "2026-11-17", "dn", P, "2027-11-15", None),
    ("setab", "2026-11-18", "bro", P, "2027-11-15", None),
    ("pollu", "2026-11-18", "ns-c", P, "2027-11-15", None),
    ("vincenzo", "2026-11-18", "bfx", P, "2028-11-20", None),
    ("ucal", "2026-11-18", "dn", P, "2027-11-15", None),
    ("bluffing", "2026-11-19", "dn", P, "2028-11-20", None),
    ("raptor", "2026-11-19", "kt", P, "2027-11-15", None),
    ("pyosik", "2026-11-19", "ns", P, None, None),
    ("deft", "2026-11-19", "ns", P, None, None),
    ("andil", "2026-11-19", "ns", P, None, None),
    ("lyn", "2026-11-20", "ns", C, None, None),
    ("noah", "2026-11-20", "bfx", P, "2027-11-15", None),
    ("kellin", "2026-11-20", "kt", P, "2028-11-20", None),
    ("doran", "2026-11-20", "dk", P, "2027-11-15", None),
    ("kanavi", "2026-11-20", "dk", P, "2027-11-15", None),
    ("sonstar", "2026-11-23", "hle", C, None, None),
    ("life", "2026-11-23", "hle", C, None, "선수 → 코치"),
    ("delight", "2026-11-23", "dk", P, "2027-11-15", None),
    ("umti", "2026-11-24", "t1", C, "2027-11-15", None),
    ("roach", "2026-11-24", "t1", HC, "2027-11-15", None),
    ("canyon", "2026-11-24", "hle", P, "2027-11-15", None),
    ("sharvel", "2026-11-24", "gen", P, "2027-11-15", None),
    ("cloud", "2026-11-24", "gen", P, "2027-11-15", None),
    ("siwoo", "2026-11-24", "gen", P, "2027-11-15", None),
    ("thanatos", "2026-11-25", "bfx", P, "2028-11-20", None),
    ("zeus", "2026-11-25", "t1", P, "2029-11-19", None),
    ("taeyoon", "2026-11-25", "kt", P, "2027-11-15", None),
    ("kiin", "2026-11-26", "hle", P, "2027-11-15", None),
    ("career", "2026-11-28", "hle", P, None, None),
    ("frog", "2026-12-02", "c9", P, "2028-11-20", None),
    ("duke", "2026-12-02", "gen", C, None, None),
    # 2군 → 1군 콜업
    ("ssumday", "2026-11-17", "bro", C, "2027-11-15", None),
    ("bono", "2026-11-18", "ns", C, "2028-11-20", None),
    ("zzus", "2026-11-21", "kt", C, None, None),
]

# 계약 기간 중 해지 (id, 팀, 마지막 날, 사유)
RELEASES = [("duro", "gen", "2026-11-24", "RELEASED")]


def position(pid):
    if pid in NEW_PEOPLE:
        return NEW_PEOPLE[pid][3]
    return g.PEOPLE[pid][4]


def plan():
    base, _births, warnings = g.build()
    contracts = [dict(c) for c in base]
    for pid, team, role, s, e, note in NEW_HISTORY:
        contracts.append({"pid": pid, "team": team, "role": role, "pos": position(pid) if role == P else None,
                          "type": "SIGN", "start": date.fromisoformat(s), "end": date.fromisoformat(e), "note": note})
    new_history = contracts[len(base):]
    updates, inserts = [], []

    def last_day(c):
        return c.get("actual") or c["end"] or date.max

    for pid, team, day, reason in RELEASES:
        prev = max((c for c in contracts if c["pid"] == pid and c["team"] == team and c["type"] != "LOAN"),
                   key=lambda c: c["start"])
        prev["actual"], prev["reason"] = date.fromisoformat(day), reason
        updates.append(prev)

    for pid, s, team, role, new_end, memo in MOVES:
        start = date.fromisoformat(s)
        mine = [c for c in contracts if c["pid"] == pid and c["type"] != "LOAN" and c["start"] < start]
        new = {"pid": pid, "team": team, "role": role, "pos": position(pid) if role == P else None,
               "type": "SIGN", "start": start, "end": date.fromisoformat(new_end) if new_end else None,
               "note": memo}
        prev = max(mine, key=lambda c: c["start"]) if mine else None
        if prev is not None:
            same_org = g.org(prev["team"]) == g.org(team)
            if last_day(prev) >= start:  # 직전 계약이 아직 남았다 — 조기 종료
                if same_org and prev["role"] != role and prev["end"] == new["end"]:
                    prev["reason"], new["type"] = "MOVED", "MOVE"
                elif same_org:
                    prev["reason"], new["type"] = "RENEWED", "RENEWAL"
                else:
                    prev["reason"], new["type"] = "TRANSFERRED", "TRANSFER"
                prev["actual"] = start - timedelta(days=1)
                updates.append(prev)
            elif same_org and last_day(prev) == start - timedelta(days=1):
                new["type"] = "RENEWAL"
        else:
            warnings.append(f"{pid}: 직전 계약 없음")
        contracts.append(new)
        inserts.append(new)
    return new_history, updates, inserts, warnings


def render(new_history, updates, inserts):
    q = g.q
    out = [HEADER.format(moves=len(inserts), people=len(NEW_PEOPLE))]
    w = out.append
    teams = g.TEAMS
    used = sorted({c["team"] for c in new_history + inserts})
    w("-- 1. 팀 (새로 나온 팀만 더한다. 이미 있으면 그대로 둔다)")
    w("INSERT INTO app.esports_team (team_id, team_code, home_league_id, parent_team_id, name, name_eng)\nVALUES")
    rows = []
    for tid in sorted(used, key=lambda t: teams[t][4] is not None):
        code, ko, en, league, parent, _since = teams[tid]
        rows.append(f"    ({q(tid)}, {q(code)}, {q(league)}, {q(parent)}, {q(ko)}, {q(en)})")
    w(",\n".join(rows) + "\nON CONFLICT (team_id) DO NOTHING;\n")
    w("-- 2. 새 인물")
    w("INSERT INTO app.person AS p (person_id, nick_name, real_name, birth_date, nationality)\nVALUES")
    w(",\n".join(f"    ({q(pid)}, {q(n)}, {q(r)}, {q(date.fromisoformat(b))}, 'KR')"
                 for pid, (n, r, b, _pos) in NEW_PEOPLE.items()))
    w("ON CONFLICT (person_id) DO UPDATE\n   SET nick_name = EXCLUDED.nick_name, real_name = EXCLUDED.real_name,\n"
      "       birth_date = COALESCE(EXCLUDED.birth_date, p.birth_date), updated_at = CURRENT_TIMESTAMP;\n")
    w("-- 3. 새 인물의 스토브리그 전 소속 (스토브리그 목록의 \"이전 팀\" 이 된다)")
    w(values_insert(new_history))
    w("-- 4. 직전 계약 조기 종료 (재계약·팀 내 이동·이적·방출)")
    for c in updates:
        w(f"UPDATE app.esports_contract SET actual_end_date = {q(c['actual'])}, end_reason = {q(c['reason'])}, "
          f"updated_at = CURRENT_TIMESTAMP\n WHERE person_id = {q(c['pid'])} AND team_id = {q(c['team'])} "
          f"AND start_date = {q(c['start'])};")
    w("")
    w("-- 5. 스토브리그 계약 (시작일 = 발표일)")
    w(values_insert(inserts))
    w("COMMIT;")
    return "\n".join(out) + "\n"


def values_insert(rows):
    q = g.q
    body = ",\n".join(
        f"    ({q(c['pid'])}, {q(c['team'])}, {q(c['role'])}, {q(c['pos'])}, {q(c['type'])}, "
        f"{q(c['start'].isoformat())}, {q(c['end'].isoformat() if c['end'] else None)}, {q(c['note'])})"
        for c in sorted(rows, key=lambda c: (c["start"], c["pid"])))
    return ("INSERT INTO app.esports_contract (person_id, team_id, role, position, contract_type, start_date, end_date, note)\n"
            "SELECT v.person_id, v.team_id, v.role, v.position, v.contract_type, v.start_date::DATE, v.end_date::DATE, v.note\n"
            f"  FROM (VALUES\n{body}\n  ) AS v (person_id, team_id, role, position, contract_type, start_date, end_date, note)\n"
            " WHERE NOT EXISTS (\n        SELECT 1 FROM app.esports_contract c\n"
            "         WHERE c.person_id = v.person_id AND c.team_id = v.team_id AND c.start_date = v.start_date::DATE);\n")


HEADER = """-- =====================================================================================
-- 2026-27 LCK 스토브리그 — FA 시장 개장(2026-11-17) 후 LCK 1군 관련 계약 {moves}건, 새 인물 {people}명
-- =====================================================================================
--
-- 2026-lck-baseline-roster.sql(2013~2026 커리어) 을 적용한 DB 위에 실행한다.
--   ★ 커리어 SQL 을 다시 실행하면 84명의 계약이 지워지므로 이 파일도 다시 실행해야 한다.
--
-- 출처: 나무위키 LCK 스토브리그/2026 (2026-12-02 열람) — 재계약(개장 후)·이적·콜업 표의 LCK 1군 관련 행.
--       새 인물의 직전 소속과 새 계약 만료일은 개인 문서의 소속 목록. 만료일이 문서에 없으면 NULL(미공개).
--
-- 계약 종류는 직전 계약과 비교해 정했다.
--   직전 계약이 발표일에도 남아 있으면 발표 전날로 조기 종료하고 — 같은 구단이면 RENEWAL(역할만 바뀌고 만료일이 같으면 MOVE),
--   다른 구단이면 TRANSFER. 직전 계약 다음 날 바로 이어지면 RENEWAL, 그 밖에는 SIGN.
--   Duro 는 Gen.G 계약(~2027-11-15)이 2026-11-24 에 해지됐다(RELEASED).
-- 실행 뒤 SELECT * FROM app.v_esports_roster_invalid; 가 0행이어야 한다.
-- =====================================================================================

BEGIN;
"""

if __name__ == "__main__":
    new_history, updates, inserts, warnings = plan()
    open(sys.argv[1], "w", encoding="utf-8").write(render(new_history, updates, inserts))
    print(f"history={len(new_history)} updates={len(updates)} inserts={len(inserts)}")
    for c in inserts:
        print(f"  {c['start']} {c['pid']:10s} {c['type']:8s} -> {c['team']}")
    for msg in warnings:
        print("WARN", msg)
