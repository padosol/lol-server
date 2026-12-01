-- =====================================================================================
-- 2026 LCK 기본 로스터 — 10개 팀 감독·코치·선수 84명과 계약
-- =====================================================================================
--
-- 기준 시점: 2026 LCK 컵 개막(2026-01-14) 등록 명단. 2025-26 스토브리그가 끝난 상태다.
--   시즌 중 변동(트레이드·콜업·감독 교체)과 2026-27 스토브리그는 넣지 않았다 — 관리자 화면의 사건 입력으로 이어서 넣는다.
--
-- 출처 (나무위키, 2026-12-01 열람)
--   명단   : {팀}/리그 오브 레전드/2026 시즌 문서의 "2026 LoL Champions Korea CUP" 박스
--   입단일 : LCK 스토브리그/2020~2025 문서의 이적·콜업·재계약 표, 개인 문서의 소속 기간
--   만료일 : (1) LCK 스토브리그/2025 재계약 표의 계약 기간(GCD)
--            (2) 개인 문서의 소속 기간이 2026년 11월에 끝났으면 그 날
--            (3) LCK 스토브리그/2026 팀별 FA 현황에 있으면 2026-11-17 (2025 재계약 1년 계약의 공통 만료일)
--            (4) 그 밖에는 개인 문서의 "~ 예정" 날짜
--            (5) 어디에도 없으면 NULL(미공개) — note 에 적었다
--
-- 단순화
--   * 한 팀에서 이어진 계약(재계약 여러 번)은 한 줄로 합쳤다: 입단일 ~ 2026 시즌 계약의 만료일.
--     계약 종류는 모두 SIGN 이다. 이 DB 의 첫 계약이라 TRANSFER 로 넣으면 검증 뷰가 "직전 계약 없음" 으로 잡는다.
--   * 같은 팀에서 역할이 바뀐 두 사람(cvMax 코치→감독, Duke 감독→코치)만 SIGN + RENEWAL 두 줄로 나눴다.
--   * 2군(CL) 팀은 넣지 않았다. 2군에서 올라온 사람은 1군 합류일부터 적었다.
--   * 분석관(DRX Saroo, DN SOOPers Millimas)은 계약 역할에 없어 뺐다.
--   * 생년월일은 개인 문서에서 확인한 사람만 넣었다(나머지 NULL).
--
-- 실행: psql 로 이 파일을 실행한다(앱 부팅 때 자동 실행되지 않는다). 다시 실행해도 같은 행을 두 번 넣지 않는다.
--   psql "$DATABASE_URL" -v ON_ERROR_STOP=1 -f docs/esports/2026-lck-baseline-roster.sql
-- 테이블은 모두 app 스키마로 적었다(앱의 Flyway·JPA 기본 스키마).
-- 실행 뒤 SELECT * FROM app.v_esports_roster_invalid; 가 0행이어야 한다.
-- =====================================================================================

BEGIN;

-- -------------------------------------------------------------------------------------
-- 0. (로컬 전용, 필요할 때만) 테스트로 넣은 인물 정리
--    로컬 DB 의 faker 테스트 계약(T1, ~2029-11-11)은 아래 실제 계약과 기간이 겹쳐 INSERT 가 거부된다.
--    jeus 는 Zeus(최우제)를 시험 삼아 넣은 인물이다. 지우려면 아래 주석을 풀고 실행한다.
-- -------------------------------------------------------------------------------------
-- DELETE FROM app.esports_contract     WHERE person_id IN ('faker', 'jeus');
-- DELETE FROM app.esports_career_event WHERE person_id IN ('faker', 'jeus');
-- DELETE FROM app.person_summoner      WHERE person_id = 'jeus';
-- DELETE FROM app.person               WHERE person_id = 'jeus';

-- -------------------------------------------------------------------------------------
-- 1. 리그 · 시즌
-- -------------------------------------------------------------------------------------
INSERT INTO app.esports_league (league_id, name, name_acronym, region, international, sort_order, active)
VALUES ('lck', 'LoL Champions Korea', 'LCK', 'KR', FALSE, 0, TRUE)
ON CONFLICT (league_id) DO NOTHING;

-- LCK 컵(01-14 ~ 03-01) · 정규 리그 · 플레이오프 · 결승(09-13)까지 한 시즌
INSERT INTO app.esports_season (season_id, league_id, name, name_acronym, year, start_date, end_date, sort_order)
VALUES ('lck_2026', 'lck', '2026 LoL Champions Korea', 'LCK 2026', 2026, DATE '2026-01-14', DATE '2026-09-13', 0)
ON CONFLICT (season_id) DO UPDATE
   SET name = EXCLUDED.name, name_acronym = EXCLUDED.name_acronym, year = EXCLUDED.year,
       start_date = EXCLUDED.start_date, end_date = EXCLUDED.end_date, updated_at = CURRENT_TIMESTAMP;

-- -------------------------------------------------------------------------------------
-- 2. 팀 (현재 이름. 지나간 이름은 시작일을 확인하지 못해 이력으로 넣지 않았다)
--    DRX → KIWOOM DRX (2026-03-19), DN FREECS → DN SOOPers (2025-12-22), OKSavingsBank BRION → HANJIN BRION (2026-01-02)
-- -------------------------------------------------------------------------------------
INSERT INTO app.esports_team AS t (team_id, team_code, home_league_id, name, name_eng, name_since)
VALUES
    ('gen', 'GEN', 'lck', '젠지',            'Gen.G',               NULL),
    ('hle', 'HLE', 'lck', '한화생명e스포츠', 'Hanwha Life Esports', NULL),
    ('t1',  'T1',  'lck', 'T1',              'T1',                  NULL),
    ('kt',  'KT',  'lck', 'kt 롤스터',       'kt Rolster',          NULL),
    ('dk',  'DK',  'lck', '디플러스 기아',   'Dplus Kia',           NULL),
    ('bfx', 'BFX', 'lck', 'BNK 피어엑스',    'BNK FEARX',           NULL),
    ('ns',  'NS',  'lck', '농심 레드포스',   'Nongshim RedForce',   NULL),
    ('drx', 'KRX', 'lck', '키움 DRX',        'KIWOOM DRX',          DATE '2026-03-19'),
    ('dn',  'DNS', 'lck', 'DN 수퍼스',       'DN SOOPers',          DATE '2025-12-22'),
    ('bro', 'BRO', 'lck', '한진 브리온',     'HANJIN BRION',        DATE '2026-01-02')
ON CONFLICT (team_id) DO UPDATE
   SET team_code = EXCLUDED.team_code, home_league_id = EXCLUDED.home_league_id,
       name = EXCLUDED.name, name_eng = EXCLUDED.name_eng,
       name_since = COALESCE(EXCLUDED.name_since, t.name_since),
       updated_at = CURRENT_TIMESTAMP;

-- -------------------------------------------------------------------------------------
-- 3. 인물 (person_id = 활동명 소문자. 이미 있으면 이름·실명만 고치고 사진·국적은 그대로 둔다)
-- -------------------------------------------------------------------------------------
INSERT INTO app.person AS p (person_id, nick_name, real_name, birth_date, nationality)
VALUES
    -- Gen.G
    ('ryu',       'Ryu',       '유상욱', DATE '1994-01-28', 'KR'),
    ('lyn',       'Lyn',       '김다빈', NULL,              'KR'),
    ('nova',      'Nova',      '박찬호', NULL,              'KR'),
    ('kiin',      'Kiin',      '김기인', DATE '1999-05-28', 'KR'),
    ('canyon',    'Canyon',    '김건부', DATE '2001-06-18', 'KR'),
    ('chovy',     'Chovy',     '정지훈', DATE '2001-03-03', 'KR'),
    ('ruler',     'Ruler',     '박재혁', DATE '1998-12-29', 'KR'),
    ('duro',      'Duro',      '주민규', DATE '2002-02-04', 'KR'),
    -- Hanwha Life Esports
    ('homme',     'Homme',     '윤성영', NULL,              'KR'),
    ('mowgli',    'Mowgli',    '이재하', DATE '1998-04-14', 'KR'),
    ('sin',       'Sin',       '연형모', NULL,              'KR'),
    ('zeus',      'Zeus',      '최우제', DATE '2004-01-31', 'KR'),
    ('kanavi',    'Kanavi',    '서진혁', DATE '2000-11-02', 'KR'),
    ('zeka',      'Zeka',      '김건우', DATE '2002-11-28', 'KR'),
    ('gumayusi',  'Gumayusi',  '이민형', DATE '2002-02-06', 'KR'),
    ('delight',   'Delight',   '유환중', DATE '2002-09-12', 'KR'),
    -- T1
    ('kkoma',     'kkOma',     '김정균', NULL,              'KR'),
    ('tom',       'Tom',       '임재현', NULL,              'KR'),
    ('mata',      'Mata',      '조세형', NULL,              'KR'),
    ('doran',     'Doran',     '최현준', DATE '2000-07-22', 'KR'),
    ('oner',      'Oner',      '문현준', DATE '2002-12-24', 'KR'),
    ('faker',     'Faker',     '이상혁', DATE '1996-05-07', 'KR'),
    ('peyz',      'Peyz',      '김수환', DATE '2005-12-05', 'KR'),
    ('keria',     'Keria',     '류민석', DATE '2002-10-14', 'KR'),
    -- kt Rolster
    ('score',     'Score',     '고동빈', NULL,              'KR'),
    ('museong',   'Museong',   '김무성', DATE '1997-10-09', 'KR'),
    ('sonstar',   'Sonstar',   '손승익', NULL,              'KR'),
    ('perfect',   'PerfecT',   '이승민', DATE '2004-05-17', 'KR'),
    ('cuzz',      'Cuzz',      '문우찬', DATE '1999-10-30', 'KR'),
    ('bdd',       'Bdd',       '곽보성', DATE '1999-03-01', 'KR'),
    ('aiming',    'Aiming',    '김하람', DATE '2000-07-20', 'KR'),
    ('ghost',     'Ghost',     '장용준', NULL,              'KR'),
    ('pollu',     'Pollu',     '오동규', DATE '2006-01-07', 'KR'),
    -- Dplus Kia
    ('cvmax',     'cvMax',     '김대호', DATE '1990-07-07', 'KR'),
    ('poohmandu', 'PoohManDu', '이정현', DATE '1991-01-29', 'KR'),
    ('hachani',   'Hachani',   '하승찬', DATE '1994-12-24', 'KR'),
    ('siwoo',     'Siwoo',     '전시우', DATE '2007-11-24', 'KR'),
    ('lucid',     'Lucid',     '최용혁', NULL,              'KR'),
    ('showmaker', 'ShowMaker', '허수',   DATE '2000-07-22', 'KR'),
    ('smash',     'Smash',     '신금재', DATE '2006-07-20', 'KR'),
    ('career',    'Career',    '오형석', DATE '2004-08-29', 'KR'),
    -- BNK FEARX
    ('edo',       'Edo',       '박준석', NULL,              'KR'),
    ('rather',    'Rather',    '신형섭', NULL,              'KR'),
    ('lira',      'LirA',      '남태유', NULL,              'KR'),
    ('clear',     'Clear',     '송현민', DATE '2002-12-19', 'KR'),
    ('raptor',    'Raptor',    '전어진', DATE '2004-11-15', 'KR'),
    ('vicla',     'VicLa',     '이대광', NULL,              'KR'),
    ('daystar',   'Daystar',   '유지명', NULL,              'KR'),
    ('diable',    'Diable',    '남대근', NULL,              'KR'),
    ('kellin',    'Kellin',    '김형규', NULL,              'KR'),
    -- Nongshim RedForce
    ('dandy',     'DanDy',     '최인규', DATE '1994-01-03', 'KR'),
    ('chelly',    'Chelly',    '박승진', NULL,              'KR'),
    ('crazy',     'Crazy',     '김재희', NULL,              'KR'),
    ('kingen',    'Kingen',    '황성훈', NULL,              'KR'),
    ('sponge',    'Sponge',    '배영준', NULL,              'KR'),
    ('scout',     'Scout',     '이예찬', NULL,              'KR'),
    ('calix',     'Calix',     '선현빈', DATE '2007-03-22', 'KR'),
    ('taeyoon',   'Taeyoon',   '김태윤', NULL,              'KR'),
    ('lehends',   'Lehends',   '손시우', NULL,              'KR'),
    -- KIWOOM DRX
    ('joker',     'Joker',     '조재읍', NULL,              'KR'),
    ('naehyun',   'NaeHyun',   '유내현', NULL,              'KR'),
    ('rich',      'Rich',      '이재원', NULL,              'KR'),
    ('willer',    'Willer',    '김정현', NULL,              'KR'),
    ('vincenzo',  'Vincenzo',  '하승민', NULL,              'KR'),
    ('ucal',      'Ucal',      '손우현', NULL,              'KR'),
    ('jiwoo',     'Jiwoo',     '정지우', NULL,              'KR'),
    ('andil',     'Andil',     '문관빈', DATE '2002-10-05', 'KR'),
    -- DN SOOPers
    ('odin',      'oDin',      '주영달', DATE '1987-07-15', 'KR'),
    ('ggoong',    'Ggoong',    '유병준', NULL,              'KR'),
    ('minit',     'Minit',     '양현민', NULL,              'KR'),
    ('dudu',      'DuDu',      '이동주', DATE '2001-03-08', 'KR'),
    ('pyosik',    'Pyosik',    '홍창현', NULL,              'KR'),
    ('clozer',    'Clozer',    '이주현', NULL,              'KR'),
    ('deokdam',   'deokdam',   '서대길', DATE '2000-02-25', 'KR'),
    ('peter',     'Peter',     '정윤수', NULL,              'KR'),
    ('life',      'Life',      '김정민', NULL,              'KR'),
    -- HANJIN BRION
    ('ssong',     'Ssong',     '김상수', DATE '1989-10-15', 'KR'),
    ('duke',      'Duke',      '이호성', DATE '1994-12-19', 'KR'),
    ('casting',   'Casting',   '신민제', NULL,              'KR'),
    ('gideon',    'GIDEON',    '김민성', NULL,              'KR'),
    ('roamer',    'Roamer',    '조우진', NULL,              'KR'),
    ('fisher',    'Fisher',    '이정태', NULL,              'KR'),
    ('teddy',     'Teddy',     '박진성', NULL,              'KR'),
    ('namgung',   'Namgung',   '남궁성훈', NULL,            'KR')
ON CONFLICT (person_id) DO UPDATE
   SET nick_name   = EXCLUDED.nick_name,
       real_name   = EXCLUDED.real_name,
       birth_date  = COALESCE(EXCLUDED.birth_date, p.birth_date),
       nationality = COALESCE(p.nationality, EXCLUDED.nationality),
       updated_at  = CURRENT_TIMESTAMP;

-- -------------------------------------------------------------------------------------
-- 4. 계약 (같은 사람·팀·시작일이 이미 있으면 넣지 않는다)
-- -------------------------------------------------------------------------------------
INSERT INTO app.esports_contract (person_id, team_id, role, position, contract_type, start_date, end_date, note)
SELECT v.person_id, v.team_id, v.role, v.position, v.contract_type, v.start_date::DATE, v.end_date::DATE, v.note
  FROM (VALUES
    -- Gen.G — 감독 Ryu, 코치 Lyn·Nova
    ('ryu',       'gen', 'HEAD_COACH', NULL,  'SIGN',    '2025-11-18', '2028-11-20', NULL),
    ('lyn',       'gen', 'COACH',      NULL,  'SIGN',    '2025-11-28', '2026-11-17', '입단일 미확인 — 2025-11-28 재계약 발표일로 대신'),
    ('nova',      'gen', 'COACH',      NULL,  'SIGN',    '2025-12-23', '2026-11-17', NULL),
    ('kiin',      'gen', 'PLAYER',     'TOP', 'SIGN',    '2023-11-29', '2026-11-17', NULL),
    ('canyon',    'gen', 'PLAYER',     'JGL', 'SIGN',    '2023-11-29', '2026-11-17', NULL),
    ('chovy',     'gen', 'PLAYER',     'MID', 'SIGN',    '2021-11-24', '2027-11-15', NULL),
    ('ruler',     'gen', 'PLAYER',     'AD',  'SIGN',    '2024-11-20', '2027-11-15', NULL),
    ('duro',      'gen', 'PLAYER',     'SPT', 'SIGN',    '2024-11-20', '2027-11-15', NULL),
    -- Hanwha Life Esports — 감독 Homme, 코치 Mowgli·Sin
    ('homme',     'hle', 'HEAD_COACH', NULL,  'SIGN',    '2025-11-27', '2026-11-17', NULL),
    ('mowgli',    'hle', 'COACH',      NULL,  'SIGN',    '2022-11-30', '2027-11-15', NULL),
    ('sin',       'hle', 'COACH',      NULL,  'SIGN',    '2025-12-15', '2026-11-17', NULL),
    ('zeus',      'hle', 'PLAYER',     'TOP', 'SIGN',    '2024-11-19', '2026-11-17', NULL),
    ('kanavi',    'hle', 'PLAYER',     'JGL', 'SIGN',    '2025-11-23', '2026-11-19', NULL),
    ('zeka',      'hle', 'PLAYER',     'MID', 'SIGN',    '2022-11-25', '2027-11-15', NULL),
    ('gumayusi',  'hle', 'PLAYER',     'AD',  'SIGN',    '2025-11-23', '2027-11-15', NULL),
    ('delight',   'hle', 'PLAYER',     'SPT', 'SIGN',    '2023-11-22', '2027-11-15', NULL),
    -- T1 — 감독 kkOma, 코치 Tom·Mata
    ('kkoma',     't1',  'HEAD_COACH', NULL,  'SIGN',    '2023-11-21', '2026-11-17', NULL),
    ('tom',       't1',  'COACH',      NULL,  'SIGN',    '2022-11-28', '2026-11-17', NULL),
    ('mata',      't1',  'COACH',      NULL,  'SIGN',    '2024-11-22', '2026-11-17', NULL),
    ('doran',     't1',  'PLAYER',     'TOP', 'SIGN',    '2024-11-19', '2026-11-17', NULL),
    ('oner',      't1',  'PLAYER',     'JGL', 'SIGN',    '2020-12-02', '2026-11-17', NULL),
    ('faker',     't1',  'PLAYER',     'MID', 'SIGN',    '2013-02-13', '2029-11-19', NULL),
    ('peyz',      't1',  'PLAYER',     'AD',  'SIGN',    '2025-11-19', '2028-11-21', NULL),
    ('keria',     't1',  'PLAYER',     'SPT', 'SIGN',    '2020-11-18', '2026-11-17', NULL),
    -- kt Rolster — 감독 Score, 코치 Museong·Sonstar. 서포터 Ghost·Pollu 둘
    ('score',     'kt',  'HEAD_COACH', NULL,  'SIGN',    '2024-11-21', '2026-11-17', NULL),
    ('museong',   'kt',  'COACH',      NULL,  'SIGN',    '2023-12-01', '2026-11-17', NULL),
    ('sonstar',   'kt',  'COACH',      NULL,  'SIGN',    '2024-11-21', '2026-11-17', NULL),
    ('perfect',   'kt',  'PLAYER',     'TOP', 'SIGN',    '2023-12-01', '2026-11-17', NULL),
    ('cuzz',      'kt',  'PLAYER',     'JGL', 'SIGN',    '2024-11-21', '2026-11-17', NULL),
    ('bdd',       'kt',  'PLAYER',     'MID', 'SIGN',    '2022-11-23', '2026-11-17', NULL),
    ('aiming',    'kt',  'PLAYER',     'AD',  'SIGN',    '2025-11-20', '2026-11-17', NULL),
    ('ghost',     'kt',  'PLAYER',     'SPT', 'SIGN',    '2025-11-19', '2026-11-17', NULL),
    ('pollu',     'kt',  'PLAYER',     'SPT', 'SIGN',    '2025-11-19', '2026-11-16', NULL),
    -- Dplus Kia — 감독 cvMax(코치로 합류 후 승격), 코치 PoohManDu·Hachani
    ('cvmax',     'dk',  'COACH',      NULL,  'SIGN',    '2025-06-18', '2025-11-17', '코치로 합류'),
    ('cvmax',     'dk',  'HEAD_COACH', NULL,  'RENEWAL', '2025-11-18', '2026-11-17', '감독 승격 재계약'),
    ('poohmandu', 'dk',  'COACH',      NULL,  'SIGN',    '2024-11-13', '2026-11-17', NULL),
    ('hachani',   'dk',  'COACH',      NULL,  'SIGN',    '2024-11-13', '2026-11-17', NULL),
    ('siwoo',     'dk',  'PLAYER',     'TOP', 'SIGN',    '2024-11-21', '2026-11-20', NULL),
    ('lucid',     'dk',  'PLAYER',     'JGL', 'SIGN',    '2023-11-23', '2026-11-17', NULL),
    ('showmaker', 'dk',  'PLAYER',     'MID', 'SIGN',    '2017-11-19', '2026-11-17', NULL),
    ('smash',     'dk',  'PLAYER',     'AD',  'SIGN',    '2025-11-21', '2026-11-17', NULL),
    ('career',    'dk',  'PLAYER',     'SPT', 'SIGN',    '2025-11-21', '2026-11-23', NULL),
    -- BNK FEARX — 감독 Edo, 코치 Rather·LirA. 미드 VicLa·Daystar 둘
    ('edo',       'bfx', 'HEAD_COACH', NULL,  'SIGN',    '2025-11-19', '2026-11-17', NULL),
    ('rather',    'bfx', 'COACH',      NULL,  'SIGN',    '2025-11-20', '2026-11-17', NULL),
    ('lira',      'bfx', 'COACH',      NULL,  'SIGN',    '2025-11-25', '2026-11-17', NULL),
    ('clear',     'bfx', 'PLAYER',     'TOP', 'SIGN',    '2023-07-08', '2026-11-17', NULL),
    ('raptor',    'bfx', 'PLAYER',     'JGL', 'SIGN',    '2024-06-10', '2026-11-17', NULL),
    ('vicla',     'bfx', 'PLAYER',     'MID', 'SIGN',    '2024-11-22', '2026-11-17', NULL),
    ('daystar',   'bfx', 'PLAYER',     'MID', 'SIGN',    '2025-11-13', '2026-11-17', NULL),
    ('diable',    'bfx', 'PLAYER',     'AD',  'SIGN',    '2024-11-20', '2026-11-17', NULL),
    ('kellin',    'bfx', 'PLAYER',     'SPT', 'SIGN',    '2024-11-21', '2026-11-17', NULL),
    -- Nongshim RedForce — 감독 DanDy, 코치 Chelly·Crazy. 미드 Scout·Calix 둘
    ('dandy',     'ns',  'HEAD_COACH', NULL,  'SIGN',    '2025-11-19', '2027-11-15', NULL),
    ('chelly',    'ns',  'COACH',      NULL,  'SIGN',    '2026-01-14', NULL,         '입단일·만료일 미확인 — 2026 LCK 컵 개막일로 대신'),
    ('crazy',     'ns',  'COACH',      NULL,  'SIGN',    '2024-11-22', '2026-11-17', NULL),
    ('kingen',    'ns',  'PLAYER',     'TOP', 'SIGN',    '2024-11-22', '2026-11-17', NULL),
    ('sponge',    'ns',  'PLAYER',     'JGL', 'SIGN',    '2025-11-19', '2026-11-17', NULL),
    ('scout',     'ns',  'PLAYER',     'MID', 'SIGN',    '2025-11-21', '2026-11-17', NULL),
    ('calix',     'ns',  'PLAYER',     'MID', 'SIGN',    '2025-04-16', '2026-11-17', NULL),
    ('taeyoon',   'ns',  'PLAYER',     'AD',  'SIGN',    '2025-11-19', '2026-11-17', NULL),
    ('lehends',   'ns',  'PLAYER',     'SPT', 'SIGN',    '2024-11-22', '2026-11-17', NULL),
    -- KIWOOM DRX — 감독 Joker, 코치 NaeHyun. 정글 Willer·Vincenzo 둘
    ('joker',     'drx', 'HEAD_COACH', NULL,  'SIGN',    '2025-11-19', '2026-11-17', NULL),
    ('naehyun',   'drx', 'COACH',      NULL,  'SIGN',    '2025-11-19', '2026-11-17', NULL),
    ('rich',      'drx', 'PLAYER',     'TOP', 'SIGN',    '2024-11-22', '2026-11-17', NULL),
    ('willer',    'drx', 'PLAYER',     'JGL', 'SIGN',    '2025-11-19', '2026-11-17', NULL),
    ('vincenzo',  'drx', 'PLAYER',     'JGL', 'SIGN',    '2025-11-18', '2026-11-17', NULL),
    ('ucal',      'drx', 'PLAYER',     'MID', 'SIGN',    '2025-12-04', '2026-11-17', NULL),
    ('jiwoo',     'drx', 'PLAYER',     'AD',  'SIGN',    '2025-11-18', '2026-11-17', NULL),
    ('andil',     'drx', 'PLAYER',     'SPT', 'SIGN',    '2024-11-26', '2026-11-17', NULL),
    -- DN SOOPers — 총감독 oDin, 수석코치 Ggoong, 코치 Minit. 서포터 Peter·Life 둘
    ('odin',      'dn',  'HEAD_COACH', NULL,  'SIGN',    '2025-07-04', '2026-11-17', '총감독'),
    ('ggoong',    'dn',  'COACH',      NULL,  'SIGN',    '2025-11-18', '2026-11-17', '수석코치'),
    ('minit',     'dn',  'COACH',      NULL,  'SIGN',    '2025-11-18', '2026-11-17', NULL),
    ('dudu',      'dn',  'PLAYER',     'TOP', 'SIGN',    '2022-12-01', '2026-11-17', NULL),
    ('pyosik',    'dn',  'PLAYER',     'JGL', 'SIGN',    '2024-11-19', '2026-11-17', NULL),
    ('clozer',    'dn',  'PLAYER',     'MID', 'SIGN',    '2025-11-21', '2026-11-17', NULL),
    ('deokdam',   'dn',  'PLAYER',     'AD',  'SIGN',    '2025-11-20', '2027-11-15', NULL),
    ('peter',     'dn',  'PLAYER',     'SPT', 'SIGN',    '2025-11-20', '2026-11-17', NULL),
    ('life',      'dn',  'PLAYER',     'SPT', 'SIGN',    '2024-11-19', '2026-11-17', NULL),
    -- HANJIN BRION — 감독 Ssong, 코치 Duke(감독으로 합류 후 코치 전환). 미드 Roamer·Fisher 둘
    ('ssong',     'bro', 'HEAD_COACH', NULL,  'SIGN',    '2025-11-19', '2027-11-15', NULL),
    ('duke',      'bro', 'HEAD_COACH', NULL,  'SIGN',    '2025-06-19', '2025-11-16', '감독으로 합류'),
    ('duke',      'bro', 'COACH',      NULL,  'RENEWAL', '2025-11-17', '2026-11-17', '코치 전환 재계약'),
    ('casting',   'bro', 'PLAYER',     'TOP', 'SIGN',    '2025-11-21', '2026-11-17', NULL),
    ('gideon',    'bro', 'PLAYER',     'JGL', 'SIGN',    '2025-11-21', '2026-11-17', NULL),
    ('roamer',    'bro', 'PLAYER',     'MID', 'SIGN',    '2025-12-29', '2026-11-17', NULL),
    ('fisher',    'bro', 'PLAYER',     'MID', 'SIGN',    '2025-11-22', NULL,         '계약 만료일 미확인'),
    ('teddy',     'bro', 'PLAYER',     'AD',  'SIGN',    '2025-11-20', '2026-11-17', NULL),
    ('namgung',   'bro', 'PLAYER',     'SPT', 'SIGN',    '2025-11-22', '2026-11-17', NULL)
  ) AS v (person_id, team_id, role, position, contract_type, start_date, end_date, note)
 WHERE NOT EXISTS (
        SELECT 1 FROM app.esports_contract c
         WHERE c.person_id = v.person_id
           AND c.team_id = v.team_id
           AND c.start_date = v.start_date::DATE);

COMMIT;
