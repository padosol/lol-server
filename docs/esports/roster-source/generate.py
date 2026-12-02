"""나무위키 소속 이력(raw_*.txt) → 2013~2026 LCK 로스터 커리어 SQL.

raw_*.txt 한 줄 = 한 사람: `person_id | 문서 제목 | 생년월일 | 라벨@시작~끝 ; ...` (나무위키 개인 문서의 "소속" 목록).
라벨이 로고로만 나와 빈 칸이던 구간은 [팀 이름] 으로 채웠다.

사용: python3 generate.py ../2026-lck-baseline-roster.sql
"""
import calendar
import glob
import os
import re
import sys
from datetime import date, timedelta

HERE = os.path.dirname(os.path.abspath(__file__))
FROM = date(2013, 1, 1)
CUTOFF = date(2026, 10, 31)       # 이 날 이후 시작한 소속(2026-27 스토브리그)은 넣지 않는다
SEASON_START = date(2026, 1, 14)  # 2026 LCK 컵 개막 — 기본 로스터 기준일

# ---------------------------------------------------------------- 리그
LEAGUES = [
    # id, name, acronym, region, sort
    ("lck_cl", "LCK Challengers League", "LCK CL", "KR", 1),
    ("lpl", "LoL Pro League", "LPL", "CN", 10),
    ("lec", "LoL EMEA Championship", "LEC", "EU", 11),
    ("lcs", "LoL Championship Series", "LCS", "NA", 12),
    ("pcs", "Pacific Championship Series", "PCS", "TW", 13),
    ("ljl", "LoL Japan League", "LJL", "JP", 14),
    ("cblol", "Campeonato Brasileiro de League of Legends", "CBLOL", "BR", 15),
    ("lla", "Liga Latinoamérica", "LLA", "LATAM", 16),
    ("tcl", "Turkish Championship League", "TCL", "TR", 17),
]

# ---------------------------------------------------------------- 팀
# id: (code, 한글 이름, 영문 이름, 홈 리그, 상위 팀, 이름 변경일)
TEAMS = {
    # 2026 LCK 1군
    "gen": ("GEN", "젠지", "Gen.G", "lck", None, None),
    "hle": ("HLE", "한화생명e스포츠", "Hanwha Life Esports", "lck", None, None),
    "t1": ("T1", "T1", "T1", "lck", None, None),
    "kt": ("KT", "kt 롤스터", "kt Rolster", "lck", None, None),
    "dk": ("DK", "디플러스 기아", "Dplus Kia", "lck", None, None),
    "bfx": ("BFX", "BNK 피어엑스", "BNK FEARX", "lck", None, None),
    "ns": ("NS", "농심 레드포스", "Nongshim RedForce", "lck", None, None),
    "drx": ("KRX", "키움 DRX", "KIWOOM DRX", "lck", None, "2026-03-19"),
    "dn": ("DNS", "DN 수퍼스", "DN SOOPers", "lck", None, "2025-12-22"),
    "bro": ("BRO", "한진 브리온", "HANJIN BRION", "lck", None, "2026-01-02"),
    # 2군·아카데미 (구단별 하나로 묶었다)
    "t1-a": ("T1A", "T1 이스포츠 아카데미", "T1 Esports Academy", "lck_cl", "t1", None),
    "gen-a": ("GGA", "젠지 글로벌 아카데미", "GEN Global Academy", "lck_cl", "gen", None),
    "hle-c": ("HLEC", "한화생명e스포츠 챌린저스", "HLE Challengers", "lck_cl", "hle", None),
    "kt-c": ("KTC", "kt 롤스터 챌린저스", "KT Challengers", "lck_cl", "kt", None),
    "dk-c": ("DKC", "디플러스 기아 챌린저스", "DK Challengers", "lck_cl", "dk", None),
    "bfx-y": ("BFXY", "BNK 피어엑스 유스", "BFX Youth", "lck_cl", "bfx", None),
    "ns-c": ("NSC", "농심 레드포스 챌린저스", "NS Challengers", "lck_cl", "ns", None),
    "drx-c": ("KRXC", "키움 DRX 챌린저스", "KRX Challengers", "lck_cl", "drx", None),
    "dn-c": ("DNSC", "DN 수퍼스 챌린저스", "DNS Challengers", "lck_cl", "dn", None),
    "bro-c": ("BROC", "한진 브리온 챌린저스", "BRO Challengers", "lck_cl", "bro", None),
    # 국내 — 해체·다른 리그 (홈 리그 없음: 공개 LCK 목록에 나오지 않게)
    "griffin": ("GRF", "그리핀", "Griffin", None, None, None),
    "jag": ("JAG", "진에어 그린윙스", "Jin Air Greenwings", None, None, None),
    "najin": ("NJE", "나진 e엠파이어", "NaJin e-mFire", None, None, None),
    "cj": ("CJ", "CJ 엔투스", "CJ Entus", None, None, None),
    "mvp": ("MVP", "MVP 오존", "MVP Ozone", None, None, None),
    "bbq": ("BBQ", "bbq 올리버스", "bbq OLIVERS", None, None, None),
    "sbenu": ("SBENU", "스베누 코리아", "SBENU KOREA", None, None, None),
    "ever8": ("EW", "에버8 위너스", "Ever8 Winners", None, None, None),
    "stardust": ("SD", "스타더스트", "StarDust", None, None, None),
    "srb": ("SRB", "서라벌 게이밍", "SEORABEOL Gaming", None, None, None),
    "hfb": ("HFB", "하이프레시 블레이드", "hyFresh BLADE", None, None, None),
    "hungry": ("HGY", "Hungry", "Hungry", None, None, None),
    "darkwolves": ("DWV", "Dark Wolves", "Dark Wolves", None, None, None),
    "igs": ("IGS", "I Gaming Star", "I Gaming Star", None, None, None),
    "banplz": ("BPZ", "BAN PLZ", "BAN PLZ", None, None, None),
    "ctu": ("CTU", "CTU", "CTU", None, None, None),
    "kongdoo": ("KDM", "콩두 몬스터", "KONGDOO MONSTER", None, None, None),
    "hou": ("HOU", "HOU Gaming", "HOU Gaming", None, None, None),
    "gcbusan": ("GCB", "GC 부산", "GC Busan", None, None, None),
    "vsg": ("VSG", "VSG", "VSG", None, None, None),
    "spear": ("SPR", "SPEAR Gaming", "SPEAR Gaming", None, None, None),
    "ztr": ("ZTR", "ZTR Gaming", "ZTR Gaming", None, None, None),
    "stx": ("STX", "STX Academy", "STX Academy", None, None, None),
    "bliss": ("BLS", "Team Bliss", "Team Bliss", None, None, None),
    # LPL
    "jdg": ("JDG", "JD Gaming", "JD Gaming", "lpl", None, None),
    "tes": ("TES", "Top Esports", "Top Esports", "lpl", None, None),
    "vg": ("VG", "Vici Gaming", "Vici Gaming", "lpl", None, None),
    "blg": ("BLG", "Bilibili Gaming", "Bilibili Gaming", "lpl", None, None),
    "we": ("WE", "Team WE", "Team WE", "lpl", None, None),
    "fpx": ("FPX", "FunPlus Phoenix", "FunPlus Phoenix", "lpl", None, None),
    "rng": ("RNG", "Royal Never Give Up", "Royal Never Give Up", "lpl", None, None),
    "ig": ("IG", "Invictus Gaming", "Invictus Gaming", "lpl", None, None),
    "lng": ("LNG", "LNG Esports", "LNG Esports", "lpl", None, None),
    "edg": ("EDG", "EDward Gaming", "EDward Gaming", "lpl", None, None),
    "edg-y": ("EDGY", "EDG Youth Team", "EDG Youth Team", None, "edg", None),
    "rw": ("RW", "Rogue Warriors", "Rogue Warriors", "lpl", None, None),
    "al": ("AL", "Anyone's Legend", "Anyone's Legend", "lpl", None, None),
    "snake": ("SS", "Snake Esports", "Snake Esports", "lpl", None, None),
    "qg": ("QG", "Qiao Gu Reapers", "Qiao Gu Reapers", "lpl", None, None),
    "tt": ("TT", "ThunderTalk Gaming", "ThunderTalk Gaming", "lpl", None, None),
    "ra": ("RA", "Rare Atom", "Rare Atom", "lpl", None, None),
    "nip": ("NIP", "Ninjas in Pyjamas", "Ninjas in Pyjamas", "lpl", None, None),
    "omg2": ("OMG2", "Oh My God 2", "Oh My God 2", None, None, None),
    "master3": ("M3", "Master3", "Master3", None, None, None),
    # LEC
    "vit": ("VIT", "Team Vitality", "Team Vitality", "lec", None, None),
    "msf": ("MSF", "Misfits Gaming", "Misfits Gaming", "lec", None, None),
    "h2k": ("H2K", "H2k-Gaming", "H2k-Gaming", "lec", None, None),
    "og": ("OG", "Origen", "Origen", "lec", None, None),
    "mil": ("MIL", "Millenium", "Millenium", "lec", None, None),
    "roc": ("ROC", "Team ROCCAT", "Team ROCCAT", "lec", None, None),
    "gia": ("GIA", "Giants Gaming", "Giants Gaming", "lec", None, None),
    "sharks": ("ESS", "ES Sharks", "ES Sharks", None, None, None),
    # LCS
    "100t": ("100", "100 Thieves", "100 Thieves", "lcs", None, None),
    "100a": ("100A", "100 Academy", "100 Academy", None, "100t", None),
    "p1": ("P1", "Phoenix1", "Phoenix1", "lcs", None, None),
    "nv": ("NV", "Team EnVyUs", "Team EnVyUs", "lcs", None, None),
    "cg": ("CG", "Clutch Gaming", "Clutch Gaming", "lcs", None, None),
    "imt": ("IMT", "Immortals", "Immortals", "lcs", None, None),
    "tsm": ("TSM", "TSM", "TSM", "lcs", None, None),
    "c9": ("C9", "Cloud9", "Cloud9", "lcs", None, None),
    "fox": ("FOX", "Echo Fox", "Echo Fox", "lcs", None, None),
    "clg": ("CLG", "Counter Logic Gaming", "Counter Logic Gaming", "lcs", None, None),
    "fly": ("FLY", "FlyQuest", "FlyQuest", "lcs", None, None),
    "dig": ("DIG", "Dignitas", "Dignitas", "lcs", None, None),
    "tl": ("TL", "Team Liquid", "Team Liquid", "lcs", None, None),
    "tl-c": ("TLC", "TL Challengers", "TL Challengers", None, "tl", None),
    "eun": ("EUN", "eUnited", "eUnited", None, None, None),
    # 그 밖
    "psg": ("PSG", "PSG Talon", "PSG Talon", "pcs", None, None),
    "fw": ("FW", "Flash Wolves", "Flash Wolves", "pcs", None, None),
    "cfo": ("CFO", "CTBC Flying Oyster", "CTBC Flying Oyster", "pcs", None, None),
    "kungfu": ("TKF", "Team KungFu", "Team KungFu", None, None, None),
    "aegis": ("AEG", "Aegis", "Aegis", None, None, None),
    "xten": ("XTEN", "XTEN Esports", "XTEN Esports", None, None, None),
    "sg": ("SG", "Sengoku Gaming", "Sengoku Gaming", "ljl", None, None),
    "cga": ("CGA", "Crest Gaming Act", "Crest Gaming Act", "ljl", None, None),
    "dfm": ("DFM", "DetonatioN FocusMe", "DetonatioN FocusMe", "ljl", None, None),
    "pain": ("PNG", "paiN Gaming", "paiN Gaming", "cblol", None, None),
    "estral": ("EST", "Estral Esports", "Estral Esports", "lla", None, None),
    "ak": ("AK", "All Knights", "All Knights", "lla", None, None),
    "gs": ("GS", "Galatasaray Esports", "Galatasaray Esports", "tcl", None, None),
    "bjk": ("BJK", "Beşiktaş Esports", "Beşiktaş Esports", "tcl", None, None),
    "aurora": ("AUR", "Team AURORA", "Team AURORA", "tcl", None, None),
    "youthcrew": ("YC", "YouthCrew Esports", "YouthCrew Esports", "tcl", None, None),
}

LABEL_TEAM = {
    "T1": "t1", "SK telecom T1": "t1", "SK telecom T1 K": "t1", "[SK telecom T1]": "t1",
    "Gen.G": "gen", "Samsung Galaxy White": "gen", "Samsung Galaxy Ozone": "gen", "Samsung Galaxy Blue": "gen",
    "Hanwha Life Esports": "hle", "ROX Tigers": "hle",
    "kt Rolster": "kt", "KT Arrows": "kt", "kt Rolster Arrows": "kt", "kt Rolster Bullets": "kt",
    "Dplus Kia": "dk", "Dplus KIA": "dk", "DWG KIA": "dk", "[Dplus KIA]": "dk", "[Dplus Kia]": "dk",
    "BNK FEARX": "bfx", "BNK FearX": "bfx", "Liiv SANDBOX": "bfx", "SANDBOX Gaming": "bfx", "[BNK FEARX]": "bfx",
    "Nongshim RedForce": "ns", "NongShim RedForce": "ns", "Team Dynamics": "ns",
    "DRX": "drx", "KIWOOM DRX": "drx", "KING-ZONE DragonX": "drx", "Longzhu Gaming": "drx", "Longzhu IM": "drx",
    "[KIWOOM DRX]": "drx",
    "DN SOOPers": "dn", "DN FREECS": "dn", "KWANGDONG FREECS": "dn", "Afreeca Freecs": "dn",
    "HANJIN BRION": "bro", "OKSavingsBank BRION": "bro", "BRION": "bro", "Fredit BRION": "bro",
    "T1 Rookies": "t1-a", "T1 Esports Academy": "t1-a", "T1 Challengers": "t1-a",
    "GEN Academy": "gen-a", "GEN Challengers": "gen-a", "GEN Global Academy": "gen-a", "GEN Scholars": "gen-a",
    "HLE Challengers": "hle-c", "HLE Academy": "hle-c",
    "KT Challengers": "kt-c", "KT Academy": "kt-c",
    "DK Challengers": "dk-c", "DK Youth": "dk-c", "DK Academy": "dk-c", "DWG Academy": "dk-c",
    "BFX Youth": "bfx-y", "BNK FearX Youth": "bfx-y", "BNK FEARX Youth": "bfx-y", "LSB Youth": "bfx-y",
    "LSB Challengers": "bfx-y", "LSB Academy": "bfx-y", "SANDBOX Academy": "bfx-y", "[BFX Youth]": "bfx-y",
    "NS Challengers": "ns-c", "NS Academy": "ns-c", "NS ESPORTS ACADEMY": "ns-c", "NSR Academy": "ns-c",
    "DRX Challengers": "drx-c", "DRX Academy": "drx-c", "KRX Challengers": "drx-c",
    "DNF Challengers": "dn-c", "KDF Challengers": "dn-c", "KDF Academy": "dn-c", "AF Academy": "dn-c",
    "BRO Challengers": "bro-c", "BRO Academy": "bro-c",
    "Griffin": "griffin", "Jin Air Greenwings": "jag", "Jin Air Stealth": "jag", "Jin Air Falcons": "jag",
    "NaJin e-mFire": "najin", "NaJin Sword": "najin", "NaJin Black Sword": "najin", "CJ Frost": "cj",
    "MVP Ozone": "mvp", "bbq OLIVERS": "bbq", "SBENU KOREA": "sbenu", "Ever8 Winners": "ever8",
    "StarDust": "stardust", "Team Asia StarDust": "stardust", "SEORABEOL Gaming": "srb", "hyFresh BLADE": "hfb",
    "Hungry": "hungry", "Dark Wolves": "darkwolves", "I Gaming Star": "igs", "BAN PLZ": "banplz", "BPZ": "banplz",
    "CTU": "ctu", "KONGDOO MONSTER": "kongdoo", "HOU Gaming": "hou", "GC Busan Rising Star": "gcbusan",
    "GC Busan Ascension": "gcbusan", "VSG": "vsg", "SPEAR Gaming": "spear", "ZTR Gaming": "ztr",
    "STX Academy": "stx", "Team Bliss": "bliss",
    "JD Gaming": "jdg", "JDG Esports": "jdg", "JDG Intel Esports": "jdg", "JDG Intel Esports Club": "jdg",
    "Top Esports": "tes", "Vici Gaming": "vg", "Bilibili Gaming": "blg", "Bilibili Gaming Pingan Bank": "blg",
    "Team WE": "we", "World Elite": "we", "FunPlus Phoenix": "fpx", "Royal Never Give Up": "rng",
    "Invictus Gaming": "ig", "LNG Esports": "lng", "LNG Ninebot Esports": "lng", "Edward Gaming Hycan": "edg",
    "EDG YOUTH TEAM": "edg-y", "Rogue Warriors": "rw", "Anyone's Legend": "al", "Snake Esports": "snake",
    "Qiao Gu Reapers": "qg", "Thunder Talk Gaming": "tt", "Rare Atom": "ra", "Ninjas in Pyjamas": "nip",
    "Oh My God 2": "omg2", "Master3": "master3",
    "Team Vitality": "vit", "Misfits": "msf", "H2k Gaming": "h2k", "Origen": "og", "Millenium": "mil",
    "Team ROCCAT": "roc", "Giants Gaming": "gia", "ES Sharks": "sharks",
    "100 Thieves": "100t", "100 Academy": "100a", "Phoenix1": "p1", "Team EnVyUs": "nv", "Clutch Gaming": "cg",
    "Immortals": "imt", "Team SoloMid": "tsm", "Cloud9": "c9", "Echo Fox": "fox", "Counter Logic Gaming": "clg",
    "FlyQuest": "fly", "Dignitas": "dig", "Team Liquid Honda": "tl", "TL Challengers": "tl-c", "eUnited": "eun",
    "PSG Talon": "psg", "CTBC Flying Oyster": "cfo", "Flash Wolves": "fw", "Team KungFu": "kungfu", "Aegis": "aegis", "XTEN Esports": "xten",
    "Sengoku Gaming": "sg", "Crest Gaming Act": "cga", "DetonatioN FocusMe": "dfm", "paiN Gaming": "pain",
    "Estral Esports": "estral", "All Knights": "ak", "Galatasaray Esports": "gs", "Beşiktaş Esports": "bjk",
    "Team AURORA": "aurora", "YouthCrew Esports": "youthcrew",
}
SKIP_LABEL = re.compile(r"^(KeG |연습생|에이전시|종족저그|StarTale|\[\?\])")

# 팀 이름이 로고로만 나와 라벨이 빈 구간
BLANK_TEAM = {"ruler": "gen", "clear": "bfx"}
# 선수였는지 확인 못 한 구간(포지션 정보 없음)은 뺀다
SKIP_PERSON_LABEL = {("edo", "Liiv SANDBOX")}

# ---------------------------------------------------------------- 인물
# id: (활동명, 실명, 2026 기본 로스터 팀, 역할, 포지션(선수 시절 포함), 2026 계약 만료일)
P = "PLAYER"; HC = "HEAD_COACH"; C = "COACH"
PEOPLE = {
    "ryu": ("Ryu", "유상욱", "gen", HC, "MID", "2028-11-20"),
    "lyn": ("Lyn", "김다빈", "gen", C, "JGL", "2026-11-17"),
    "nova": ("Nova", "박찬호", "gen", C, "SPT", "2026-11-17"),
    "kiin": ("Kiin", "김기인", "gen", P, "TOP", "2026-11-17"),
    "canyon": ("Canyon", "김건부", "gen", P, "JGL", "2026-11-17"),
    "chovy": ("Chovy", "정지훈", "gen", P, "MID", "2027-11-15"),
    "ruler": ("Ruler", "박재혁", "gen", P, "AD", "2027-11-15"),
    "duro": ("Duro", "주민규", "gen", P, "SPT", "2027-11-15"),
    "homme": ("Homme", "윤성영", "hle", HC, "TOP", "2026-11-17"),
    "mowgli": ("Mowgli", "이재하", "hle", C, "JGL", "2027-11-15"),
    "sin": ("Sin", "연형모", "hle", C, "JGL", "2026-11-17"),
    "zeus": ("Zeus", "최우제", "hle", P, "TOP", "2026-11-17"),
    "kanavi": ("Kanavi", "서진혁", "hle", P, "JGL", "2026-11-19"),
    "zeka": ("Zeka", "김건우", "hle", P, "MID", "2027-11-15"),
    "gumayusi": ("Gumayusi", "이민형", "hle", P, "AD", "2027-11-15"),
    "delight": ("Delight", "유환중", "hle", P, "SPT", "2027-11-15"),
    "kkoma": ("kkOma", "김정균", "t1", HC, None, "2026-11-17"),
    "tom": ("Tom", "임재현", "t1", C, "JGL", "2026-11-17"),
    "mata": ("Mata", "조세형", "t1", C, "SPT", "2026-11-17"),
    "doran": ("Doran", "최현준", "t1", P, "TOP", "2026-11-17"),
    "oner": ("Oner", "문현준", "t1", P, "JGL", "2026-11-17"),
    "faker": ("Faker", "이상혁", "t1", P, "MID", "2029-11-19"),
    "peyz": ("Peyz", "김수환", "t1", P, "AD", "2028-11-21"),
    "keria": ("Keria", "류민석", "t1", P, "SPT", "2026-11-17"),
    "score": ("Score", "고동빈", "kt", HC, "JGL", "2026-11-17"),
    "museong": ("Museong", "김무성", "kt", C, None, "2027-11-15"),
    "sonstar": ("Sonstar", "손승익", "kt", C, "AD", "2026-11-17"),
    "perfect": ("PerfecT", "이승민", "kt", P, "TOP", "2026-11-17"),
    "cuzz": ("Cuzz", "문우찬", "kt", P, "JGL", "2026-11-17"),
    "bdd": ("Bdd", "곽보성", "kt", P, "MID", "2026-11-17"),
    "aiming": ("Aiming", "김하람", "kt", P, "AD", "2026-11-17"),
    "ghost": ("Ghost", "장용준", "kt", P, "SPT", "2026-11-17"),
    "pollu": ("Pollu", "오동규", "kt", P, "SPT", "2026-11-16"),
    "effort": ("Effort", "이상호", "kt", P, "SPT", "2026-11-17"),  # 2군 출발, 2026-03-30 콜업
    "cvmax": ("cvMax", "김대호", "dk", HC, "TOP", "2026-11-17"),
    "poohmandu": ("PoohManDu", "이정현", "dk", C, "SPT", "2026-11-17"),
    "hachani": ("Hachani", "하승찬", "dk", C, "SPT", "2026-11-17"),
    "siwoo": ("Siwoo", "전시우", "dk", P, "TOP", "2026-11-20"),
    "lucid": ("Lucid", "최용혁", "dk", P, "JGL", "2026-11-17"),
    "showmaker": ("ShowMaker", "허수", "dk", P, "MID", "2026-11-17"),
    "smash": ("Smash", "신금재", "dk", P, "AD", "2026-11-17"),
    "career": ("Career", "오형석", "dk", P, "SPT", "2026-11-23"),
    "edo": ("Edo", "박준석", "bfx", HC, None, "2026-11-17"),
    "rather": ("Rather", "신형섭", "bfx", C, "MID", "2026-11-14"),
    "lira": ("LirA", "남태유", "bfx", C, "JGL", "2026-11-17"),
    "clear": ("Clear", "송현민", "bfx", P, "TOP", "2026-11-17"),
    "raptor": ("Raptor", "전어진", "bfx", P, "JGL", "2026-11-17"),
    "vicla": ("VicLa", "이대광", "bfx", P, "MID", "2026-11-17"),
    "daystar": ("Daystar", "유지명", "bfx", P, "MID", "2026-11-17"),
    "diable": ("Diable", "남대근", "bfx", P, "AD", "2026-11-17"),
    "kellin": ("Kellin", "김형규", "bfx", P, "SPT", "2026-11-17"),
    "dandy": ("DanDy", "최인규", "ns", HC, "JGL", "2027-11-15"),
    "chelly": ("Chelly", "박승진", "ns", C, "AD", "2027-11-15"),
    "crazy": ("Crazy", "김재희", "ns", C, "TOP", "2026-11-17"),
    "kingen": ("Kingen", "황성훈", "ns", P, "TOP", "2026-11-17"),
    "sponge": ("Sponge", "배영준", "ns", P, "JGL", "2026-11-17"),
    "scout": ("Scout", "이예찬", "ns", P, "MID", "2026-11-17"),
    "calix": ("Calix", "선현빈", "ns", P, "MID", "2026-11-17"),
    "taeyoon": ("Taeyoon", "김태윤", "ns", P, "AD", "2026-11-17"),
    "lehends": ("Lehends", "손시우", "ns", P, "SPT", "2026-11-17"),
    "joker": ("Joker", "조재읍", "drx", HC, "SPT", "2026-11-17"),
    "naehyun": ("NaeHyun", "유내현", "drx", C, "MID", "2026-11-17"),
    "rich": ("Rich", "이재원", "drx", P, "TOP", "2026-11-17"),
    "willer": ("Willer", "김정현", "drx", P, "JGL", "2026-11-17"),
    "vincenzo": ("Vincenzo", "하승민", "drx", P, "JGL", "2026-11-17"),
    "ucal": ("Ucal", "손우현", "drx", P, "MID", "2026-11-17"),
    "jiwoo": ("Jiwoo", "정지우", "drx", P, "AD", "2026-11-17"),
    "andil": ("Andil", "문관빈", "drx", P, "SPT", "2026-11-17"),
    "odin": ("oDin", "주영달", "dn", HC, None, "2026-11-17"),
    "ggoong": ("Ggoong", "유병준", "dn", C, "MID", "2026-11-17"),
    "minit": ("Minit", "양현민", "dn", C, "SPT", "2026-11-17"),
    "dudu": ("DuDu", "이동주", "dn", P, "TOP", "2026-11-17"),
    "pyosik": ("Pyosik", "홍창현", "dn", P, "JGL", "2026-11-17"),
    "clozer": ("Clozer", "이주현", "dn", P, "MID", "2026-11-17"),
    "deokdam": ("deokdam", "서대길", "dn", P, "AD", "2027-11-15"),
    "peter": ("Peter", "정윤수", "dn", P, "SPT", "2026-11-17"),
    "life": ("Life", "김정민", "dn", P, "SPT", "2026-11-17"),
    "ssong": ("Ssong", "김상수", "bro", HC, "MID", "2027-11-15"),
    "duke": ("Duke", "이호성", "bro", C, "TOP", "2026-11-17"),
    "casting": ("Casting", "신민제", "bro", P, "TOP", "2026-11-17"),
    "gideon": ("GIDEON", "김민성", "bro", P, "JGL", "2026-11-17"),
    "roamer": ("Roamer", "조우진", "bro", P, "MID", "2026-11-17"),
    "fisher": ("Fisher", "이정태", "bro", P, "MID", None),
    "pungyeon": ("Pungyeon", "이종혁", "bro", P, "MID", "2026-11-17"),  # 2026-06-29 합류
    "teddy": ("Teddy", "박진성", "bro", P, "AD", "2026-11-17"),
    "namgung": ("Namgung", "남궁성훈", "bro", P, "SPT", "2026-11-17"),
}

# 나무위키 라벨만으로 역할을 알 수 없는 구간을 직접 적는다
MANUAL = {
    "cvmax": [  # DK 라벨이 로고로만 나온다: 2025-06 코치 합류, 2025-11-18 감독 재계약
        ("dk", C, "2025-06-18", "2025-11-17", "SIGN", "코치로 합류"),
        ("dk", HC, "2025-11-18", "2026-11-17", "RENEWAL", "감독 승격 재계약"),
    ],
}
MANUAL_DROP_FROM = {"cvmax": date(2025, 6, 1)}
# 2026 기본 계약에 남길 메모
BASE_NOTE = {
    "museong": "만료일은 개인 문서(2027-11-15 예정)·2026 FA 현황 표(명단 없음) 기준 — 2025 재계약(~2026-11-17) 뒤 연장 시점 미확인",
}  # 이 날 이후 라벨 구간은 MANUAL 로 대신한다

# FA 시장 개장(2026-11-17) 전에 맺은 연장 계약 — LCK 스토브리그/2026 "재계약 및 계약 연장" 표의 개장 전 칸.
# 연장은 서명한 날부터 효력이 난다: 기존 계약을 서명 전날 RENEWED 로 끝내고, 서명일부터 RENEWAL 로 이어 붙인다.
# 그래야 지난 스토브리그·시즌 중에 맺은 연장(Oner 2025-12-24 등)이 올해 스토브리그 목록에 끼지 않는다.
# (id, 발표일, 새 만료일, 바뀐 역할 또는 None, 메모)
EXTENSIONS = [
    ("oner", "2025-12-24", "2028-11-20", None, None),
    ("lucid", "2026-02-25", "2027-11-15", None, None),
    ("keria", "2026-04-26", "2029-11-19", None, None),
    ("score", "2026-07-11", "2029-11-19", None, None),
    ("perfect", "2026-10-08", "2028-11-20", None, None),
    ("bdd", "2026-10-08", "2028-11-20", None, None),
    ("casting", "2026-10-24", "2028-11-20", None, None),
    ("gideon", "2026-10-24", "2027-11-15", None, None),
    ("roamer", "2026-10-24", "2027-11-15", None, None),
    ("teddy", "2026-10-24", "2027-11-15", None, None),
    ("namgung", "2026-10-24", "2027-11-15", None, None),
    ("edo", "2026-11-15", "2027-11-15", None, "총감독"),
    ("lira", "2026-11-15", "2027-11-15", None, None),
    ("rather", "2026-11-15", "2028-11-20", HC, "코치 → 감독"),
    ("dudu", "2026-11-16", "2028-11-20", None, None),
]


def add_extensions(contracts, warnings):
    for pid, signed, new_end, role, memo in EXTENSIONS:
        base_team = PEOPLE[pid][2]
        mine = [c for c in contracts if c["pid"] == pid and org(c["team"]) == org(base_team) and c["type"] != "LOAN"]
        if not mine or mine[-1]["end"] is None:
            warnings.append(f"{pid}: 연장할 2026 계약이 없다")
            continue
        last = max(mine, key=lambda c: c["start"])
        note = f"{signed} 연장 계약" + (f" · {memo}" if memo else "")
        day = date.fromisoformat(signed)
        if day == last["end"] + timedelta(days=1):
            pass  # 계약이 끝난 다음 날 서명 — 그대로 이어 붙인다
        elif not (last["start"] < day <= last["end"]):
            warnings.append(f"{pid}: 서명일 {signed} 이 마지막 계약 {last['start']}~{last['end']} 안에 없다")
            day = last["end"] + timedelta(days=1)
        else:
            last["actual"], last["reason"] = day - timedelta(days=1), "RENEWED"
        contracts.append({
            "pid": pid, "team": last["team"], "role": role or last["role"],
            "pos": last["pos"] if (role or last["role"]) == P else None, "type": "RENEWAL",
            "start": day, "end": date.fromisoformat(new_end), "note": note,
        })


def parse_day(text, end=False):
    text = text.strip().replace("예정", "").strip().rstrip(".")
    if not text:
        return None
    m = re.match(r"^(\d{4})[.-](\d{1,2})[.-](\d{1,2})$", text)
    if m:
        return date(int(m[1]), int(m[2]), int(m[3]))
    m = re.match(r"^(\d{4})[.-](\d{1,2})$", text)
    if m:
        y, mo = int(m[1]), int(m[2])
        return date(y, mo, calendar.monthrange(y, mo)[1] if end else 1)
    m = re.match(r"^(\d{4})$", text)
    if m:
        return date(int(m[1]), 12, 31) if end else date(int(m[1]), 1, 1)
    raise ValueError(f"날짜를 읽지 못했다: {text!r}")


ROLE_SUFFIX = [
    ("플레잉 코치", C, "플레잉 코치"), ("수석코치", C, "수석코치"), ("총감독", HC, "총감독"),
    ("감독 대행", HC, "감독 대행"), ("감독대행", HC, "감독 대행"), ("코치", C, None), ("감독", HC, None),
]


def split_label(raw):
    """라벨 → (팀 라벨, 역할, 역할 메모, 임대 여부). 넣지 않을 구간이면 None."""
    label = raw.strip()
    loan = False
    if label.startswith("→"):
        loan = True
        label = re.sub(r"^→\s*", "", label)
        label = re.sub(r"\s*임대$", "", label)
    if re.search(r"(분석관|사무국장|단일팀 이전)$", label) or SKIP_LABEL.match(label):
        return None
    for suffix, role, memo in ROLE_SUFFIX:
        if label.endswith(" " + suffix):
            return label[: -len(suffix) - 1].strip(), role, memo, loan
    return label, P, None, loan


def load():
    rows = {}
    births = {}
    for path in sorted(glob.glob(f"{HERE}/raw_*.txt")):
        for line in open(path, encoding="utf-8"):
            line = line.strip()
            if not line:
                continue
            pid, _title, birth, periods = [p.strip() for p in line.split(" | ", 3)]
            births[pid] = None if birth == "-" else birth
            segs = []
            for seg in periods.split(" ; "):
                label, span = seg.rsplit("@", 1)
                start_s, end_s = span.split("~", 1)
                segs.append((label, start_s, end_s))
            rows[pid] = segs
    return rows, births


def build():
    rows, births = load()
    missing = set(PEOPLE) - set(rows)
    if missing:
        sys.exit(f"이력 없는 인물: {sorted(missing)}")
    contracts, warnings = [], []
    for pid, segs in rows.items():
        nick, real, base_team, base_role, pos, base_end = PEOPLE[pid]
        items = []
        for raw_label, start_s, end_s in segs:
            parsed = split_label(raw_label)
            if parsed is None:
                continue
            label, role, memo, loan = parsed
            if label == "":
                team = BLANK_TEAM.get(pid)
                if team is None:
                    warnings.append(f"{pid}: 빈 라벨 {start_s}")
                    continue
            else:
                if (pid, label) in SKIP_PERSON_LABEL:
                    continue
                team = LABEL_TEAM.get(label)
                if team is None:
                    warnings.append(f"{pid}: 모르는 팀 {label!r}")
                    continue
            start = parse_day(start_s)
            end = parse_day(end_s, end=True)
            open_end = end_s.strip() == "" or "예정" in end_s
            if start > CUTOFF or (end is not None and end < FROM):
                continue
            if pid in MANUAL_DROP_FROM and start >= MANUAL_DROP_FROM[pid]:
                continue
            # 2026 기본 로스터 계약: 만료일을 2026 시즌 기준으로 맞춘다(스토브리그 재계약 반영 전)
            if team == base_team and start <= SEASON_START and (open_end or end >= SEASON_START):
                if open_end or end >= date(2026, 11, 1):
                    end = date.fromisoformat(base_end) if base_end else None
                if pid in BASE_NOTE:
                    memo = " · ".join(x for x in (memo, BASE_NOTE[pid]) if x)
            elif open_end:
                end = None
            if role == P and pos is None:
                warnings.append(f"{pid}: 포지션 없는 선수 구간 {label} {start}")
                continue
            note_parts = []
            if label and TEAMS[team][2] != label and not label.startswith("["):
                note_parts.append(f"당시 {label}")
            if memo:
                note_parts.append(memo)
            items.append({
                "pid": pid, "team": team, "role": role, "pos": pos if role == P else None,
                "type": "LOAN" if loan else "SIGN", "start": start, "end": end,
                "note": " · ".join(note_parts) or None,
            })
        for team, role, s, e, ctype, note in MANUAL.get(pid, []):
            items.append({"pid": pid, "team": team, "role": role, "pos": pos if role == P else None,
                          "type": ctype, "start": date.fromisoformat(s), "end": date.fromisoformat(e), "note": note})
        contracts.extend(resolve(pid, items, warnings))
    add_extensions(contracts, warnings)
    return contracts, births, warnings


def org(team):
    return TEAMS[team][4] or team


def resolve(pid, items, warnings):
    """한 사람의 정식 계약이 겹치지 않게 정리한다.
    같은 구단 안에 통째로 들어간 구간(콜업·샌드다운)은 계약을 나눠 MOVE 로 잇는다(split_nested)."""
    loans = [i for i in items if i["type"] == "LOAN"]
    main = sorted((i for i in items if i["type"] != "LOAN"), key=lambda i: (i["start"], -(i["end"] or date.max).toordinal()))
    kept, nested = [], []
    for cur in main:
        if kept:
            prev = kept[-1]
            prev_end = prev["end"] or date.max
            cur_end = cur["end"] or date.max
            if cur["start"] <= prev_end:
                if cur_end <= prev_end:
                    if org(cur["team"]) != org(prev["team"]):
                        warnings.append(f"{pid}: 다른 구단 구간이 안에 들어감 — 뺌 {cur['team']} {cur['start']}")
                    elif cur["team"] != prev["team"]:
                        nested.append(cur)
                    continue
                prev["end"] = cur["start"] - timedelta(days=1)
                if prev["end"] < prev["start"]:
                    kept.pop()
        kept.append(cur)
    for seg in sorted(nested, key=lambda i: i["start"]):
        split_nested(pid, kept, seg, warnings)
    return kept + loans


def last_day(c):
    return c.get("actual") or c["end"] or date.max


def split_nested(pid, kept, seg, warnings):
    """seg(같은 구단의 다른 팀 구간)가 들어 있는 계약을 [앞 | seg | 뒤] 로 나눈다.
    나눈 계약은 만료일(end)이 같고, 앞 계약은 MOVED 로 끝나며 뒤 계약은 MOVE 다.
    개인 문서의 구간 끝 날짜는 다음 구간 시작일과 같게 적혀 있어, 복귀 계약은 seg 끝 날짜부터 시작한다."""
    hosts = [c for c in kept if org(c["team"]) == org(seg["team"]) and c["start"] <= seg["start"] <= last_day(c)]
    if not hosts:
        warnings.append(f"{pid}: 콜업·샌드다운 구간의 원계약을 못 찾음 {seg['team']} {seg['start']}")
        return
    host = hosts[-1]
    if host["team"] == seg["team"]:
        return
    s, e = seg["start"], seg["end"]
    tail = e is None or e >= last_day(host) - timedelta(days=1)
    if not tail and e <= s:
        warnings.append(f"{pid}: 하루짜리 콜업·샌드다운 구간은 뺌 {seg['team']} {s}")
        return
    i = kept.index(host)
    parts = []
    if s > host["start"]:
        parts.append({**host, "actual": s - timedelta(days=1), "reason": "MOVED"})
    mid = {**seg, "type": "MOVE" if parts else host["type"], "end": host["end"],
           "actual": host.get("actual"), "reason": host.get("reason"),
           "note": seg["note"] if parts else (host["note"] or seg["note"])}
    parts.append(mid)
    if not tail:
        mid["actual"], mid["reason"] = e - timedelta(days=1), "MOVED"
        parts.append({**host, "type": "MOVE", "start": e, "note": None})
    kept[i:i + 1] = parts


def q(v):
    if v is None:
        return "NULL"
    if isinstance(v, date):
        return f"DATE '{v.isoformat()}'"
    return "'" + str(v).replace("'", "''") + "'"


def render(contracts, births, warnings):
    out = []
    w = out.append
    used_teams = {c["team"] for c in contracts} | {t for t in TEAMS if TEAMS[t][3] == "lck"}
    for t in list(used_teams):
        if TEAMS[t][4]:
            used_teams.add(TEAMS[t][4])
    used_leagues = {TEAMS[t][3] for t in used_teams if TEAMS[t][3]}
    ids = ", ".join(q(pid) for pid in PEOPLE)
    w(HEADER.format(persons=len(PEOPLE), contracts=len(contracts), teams=len(used_teams), person_ids=ids))
    w("-- 1. 리그 · 시즌 (LCK 밖 리그는 공개 화면 탭에 나오지 않게 비활성)")
    w("INSERT INTO app.esports_league (league_id, name, name_acronym, region, international, sort_order, active)\nVALUES")
    lrows = ["    ('lck', 'LoL Champions Korea', 'LCK', 'KR', FALSE, 0, TRUE)"]
    for lid, name, acr, region, sort in LEAGUES:
        if lid in used_leagues:
            lrows.append(f"    ({q(lid)}, {q(name)}, {q(acr)}, {q(region)}, FALSE, {sort}, FALSE)")
    w(",\n".join(lrows) + "\nON CONFLICT (league_id) DO NOTHING;\n")
    w(SEASON)
    w("-- 2. 팀 — 같은 구단의 옛 이름은 한 팀으로 묶었다(계약 note 에 당시 이름). 2군은 1군을 상위 팀으로 둔다.")
    w("--    LCK 밖·해체 팀은 홈 리그를 비워 공개 LCK 목록에 나오지 않는다.")
    order = sorted(used_teams, key=lambda t: (TEAMS[t][4] is not None, TEAMS[t][3] != "lck", TEAMS[t][3] or "zz", t))
    parents = [t for t in order if TEAMS[t][4] is None]
    children = [t for t in order if TEAMS[t][4] is not None]
    for group in (parents, children):
        w("INSERT INTO app.esports_team AS t (team_id, team_code, home_league_id, parent_team_id, name, name_eng, name_since)\nVALUES")
        trows = []
        for tid in group:
            code, ko, en, league, parent, since = TEAMS[tid]
            trows.append(f"    ({q(tid)}, {q(code)}, {q(league)}, {q(parent)}, {q(ko)}, {q(en)}, "
                         f"{q(date.fromisoformat(since)) if since else 'NULL'})")
        w(",\n".join(trows))
        w("ON CONFLICT (team_id) DO UPDATE\n   SET team_code = EXCLUDED.team_code, home_league_id = EXCLUDED.home_league_id,\n"
          "       parent_team_id = EXCLUDED.parent_team_id, name = EXCLUDED.name, name_eng = EXCLUDED.name_eng,\n"
          "       name_since = COALESCE(EXCLUDED.name_since, t.name_since), updated_at = CURRENT_TIMESTAMP;\n")
    w("-- 3. 인물 (person_id = 활동명 소문자. 이미 있으면 이름·실명·생년월일만 고친다)")
    w("INSERT INTO app.person AS p (person_id, nick_name, real_name, birth_date, nationality)\nVALUES")
    prow = []
    for pid, (nick, real, *_rest) in PEOPLE.items():
        b = births.get(pid)
        prow.append(f"    ({q(pid)}, {q(nick)}, {q(real)}, {q(date.fromisoformat(b)) if b else 'NULL'}, 'KR')")
    w(",\n".join(prow))
    w("ON CONFLICT (person_id) DO UPDATE\n   SET nick_name = EXCLUDED.nick_name, real_name = EXCLUDED.real_name,\n"
      "       birth_date = COALESCE(EXCLUDED.birth_date, p.birth_date),\n"
      "       nationality = COALESCE(p.nationality, EXCLUDED.nationality), updated_at = CURRENT_TIMESTAMP;\n")
    w("-- 4. 계약 — 사람별 시간순. 같은 사람·팀·시작일이 이미 있으면 넣지 않는다.")
    w("INSERT INTO app.esports_contract (person_id, team_id, role, position, contract_type, start_date, end_date,\n"
      "                                  actual_end_date, end_reason, note)\n"
      "SELECT v.person_id, v.team_id, v.role, v.position, v.contract_type, v.start_date::DATE, v.end_date::DATE,\n"
      "       v.actual_end_date::DATE, v.end_reason, v.note\n  FROM (VALUES")
    crow = []
    last = None
    for c in sorted(contracts, key=lambda c: (list(PEOPLE).index(c["pid"]), c["start"])):
        if c["pid"] != last:
            nick = PEOPLE[c["pid"]][0]
            crow.append(f"    -- {nick}")
            last = c["pid"]
        crow.append(f"    ({q(c['pid'])}, {q(c['team'])}, {q(c['role'])}, {q(c['pos'])}, {q(c['type'])}, "
                    f"{q(c['start'].isoformat())}, {q(c['end'].isoformat() if c['end'] else None)}, "
                    f"{q(c['actual'].isoformat() if c.get('actual') else None)}, {q(c.get('reason'))}, {q(c['note'])}),")
    crow[-1] = crow[-1].rstrip(",")
    # 주석 줄 바로 앞의 값 줄 끝 쉼표는 그대로 둔다(SQL 주석은 쉼표 뒤에 와도 된다)
    w("\n".join(crow))
    w("  ) AS v (person_id, team_id, role, position, contract_type, start_date, end_date, actual_end_date, end_reason, note)\n"
      " WHERE NOT EXISTS (\n        SELECT 1 FROM app.esports_contract c\n"
      "         WHERE c.person_id = v.person_id AND c.team_id = v.team_id AND c.start_date = v.start_date::DATE);\n")
    w("COMMIT;")
    return "\n".join(out) + "\n"


HEADER = """-- =====================================================================================
-- 2026 LCK 로스터 + 2013~2026 커리어 — 10개 팀 감독·코치·선수 {persons}명, 계약 {contracts}건, 팀 {teams}개
-- =====================================================================================
--
-- 대상: 2026 LCK 컵 개막(2026-01-14) 등록 명단 84명 + 시즌 중 1군에 합류한 선수 2명(Effort·Pungyeon, 2026 FA 현황 표의 1군 칸).
--   이 사람들이 2013년부터 2026 시즌까지 거친 모든 소속을 계약으로 넣는다.
--   기준 시점은 2026 FA 시장 개장(2026-11-17) 직전이다.
--   2026 시즌 중 이동(트레이드·샌드다운·감독 대행)과 개장 전에 맺은 연장 계약(Keria ~2029-11-19 등 15건)은 들어 있다.
--   연장은 서명일부터 RENEWAL 로 시작하고, 기존 계약은 서명 전날 RENEWED 로 끝낸다(actual_end_date).
--   FA 시장이 열린 뒤의 재계약·이적(2026-27 스토브리그)은 넣지 않았다 — 관리자 화면 사건 입력으로 이어서 넣는다.
--
-- 출처 (나무위키, 2026-12-02 열람)
--   소속 기간 : 개인 문서의 "소속" 목록 (팀·역할·날짜)
--   명단      : {{팀}}/리그 오브 레전드/2026 시즌 문서의 2026 LCK CUP 박스
--   2026 만료일: LCK 스토브리그/2025 재계약 표(GCD) · LCK 스토브리그/2026 FA 현황 (스토브리그 재계약 반영 전 값)
--   선수 시절 포지션: 개인 문서의 포지션 칸(스태프는 선수 시절 포지션)
--
-- 정리 규칙
--   * 같은 구단의 옛 이름은 한 팀으로 묶고 계약 note 에 "당시 이름" 을 남겼다 (SK telecom T1 → T1, Samsung Galaxy → Gen.G,
--     KING-ZONE·Longzhu → DRX, Afreeca·KWANGDONG FREECS → DN, Liiv SANDBOX → BNK FEARX, ROX Tigers → 한화생명).
--   * 2군·아카데미(Rookies·Academy·Youth·Challengers)는 구단마다 2군 팀 하나로 묶고 1군을 상위 팀으로 둔다.
--   * 같은 구단 안에서 통째로 겹치는 구간(1군 콜업·2군 샌드다운)은 계약을 나눴다: 앞 계약은 MOVED 로 끝내고 이어지는 계약은 MOVE,
--     만료일(end_date)은 그대로 둔다. 앞뒤로 겹치면 앞 계약을 다음 계약 전날에 끝냈다.
--   * 분석관은 넣지 않는다(LCK 등록상 '분석' — 예: KRX Saroo, DNS Millimas).
--   * 계약 종류는 SIGN(임대는 LOAN). 실제 이적·재계약 구분은 나무위키 목록에 없어 넣지 않았다.
--   * 아마추어 대회(KeG)·연습생·병역·분석관·사무국장 구간과 2013년 전에 끝난 소속은 뺐다.
--
-- 실행: psql 로 실행한다(앱 부팅 때 자동 실행되지 않는다).
--   ★ 이 파일은 86명의 계약을 지우고 처음부터 다시 만든다(2026 기본 로스터 SQL 을 대신한다).
--     관리자 화면에서 이 86명에게 계약·사건(스토브리그 등)을 넣은 뒤에는 다시 실행하지 않는다 — 그 입력도 지워진다.
-- 실행 뒤 SELECT * FROM app.v_esports_roster_invalid; 가 0행이어야 한다.
-- =====================================================================================

BEGIN;

-- 0. 86명의 기존 계약을 지운다 (기본 로스터 SQL 로 넣은 계약 포함). 커리어 사건·소환사 연결은 건드리지 않는다.
DELETE FROM app.esports_contract WHERE person_id IN ({person_ids});

-- (로컬 전용, 필요할 때만) 시험용으로 넣었던 jeus(최우제 중복) 정리
-- DELETE FROM app.esports_contract     WHERE person_id = 'jeus';
-- DELETE FROM app.esports_career_event WHERE person_id = 'jeus';
-- DELETE FROM app.person_summoner      WHERE person_id = 'jeus';
-- DELETE FROM app.person               WHERE person_id = 'jeus';
"""

SEASON = """-- LCK 컵(01-14 ~ 03-01) · 정규 리그 · 플레이오프 · 결승(09-13)까지 한 시즌
INSERT INTO app.esports_season (season_id, league_id, name, name_acronym, year, start_date, end_date, sort_order)
VALUES ('lck_2026', 'lck', '2026 LoL Champions Korea', 'LCK 2026', 2026, DATE '2026-01-14', DATE '2026-09-13', 0)
ON CONFLICT (season_id) DO UPDATE
   SET name = EXCLUDED.name, name_acronym = EXCLUDED.name_acronym, year = EXCLUDED.year,
       start_date = EXCLUDED.start_date, end_date = EXCLUDED.end_date, updated_at = CURRENT_TIMESTAMP;
"""

if __name__ == "__main__":
    contracts, births, warnings = build()
    sql = render(contracts, births, warnings)
    open(sys.argv[1], "w", encoding="utf-8").write(sql)
    print(f"persons={len(PEOPLE)} contracts={len(contracts)}")
    for msg in warnings:
        print("WARN", msg)
