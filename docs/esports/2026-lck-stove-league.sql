-- =====================================================================================
-- 2026-27 LCK 스토브리그 — FA 시장 개장(2026-11-17) 후 LCK 1군 관련 계약 47건, 새 인물 15명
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

-- 1. 팀 (새로 나온 팀만 더한다. 이미 있으면 그대로 둔다)
INSERT INTO app.esports_team (team_id, team_code, home_league_id, parent_team_id, name, name_eng)
VALUES
    ('bfx', 'BFX', 'lck', NULL, 'BNK 피어엑스', 'BNK FEARX'),
    ('bro', 'BRO', 'lck', NULL, '한진 브리온', 'HANJIN BRION'),
    ('c9', 'C9', 'lcs', NULL, 'Cloud9', 'Cloud9'),
    ('dk', 'DK', 'lck', NULL, '디플러스 기아', 'Dplus Kia'),
    ('dn', 'DNS', 'lck', NULL, 'DN 수퍼스', 'DN SOOPers'),
    ('drx', 'KRX', 'lck', NULL, '키움 DRX', 'KIWOOM DRX'),
    ('gen', 'GEN', 'lck', NULL, '젠지', 'Gen.G'),
    ('gx', 'GX', 'lec', NULL, 'GIANTX', 'GIANTX'),
    ('hle', 'HLE', 'lck', NULL, '한화생명e스포츠', 'Hanwha Life Esports'),
    ('jag', 'JAG', NULL, NULL, '진에어 그린윙스', 'Jin Air Greenwings'),
    ('kt', 'KT', 'lck', NULL, 'kt 롤스터', 'kt Rolster'),
    ('ns', 'NS', 'lck', NULL, '농심 레드포스', 'Nongshim RedForce'),
    ('t1', 'T1', 'lck', NULL, 'T1', 'T1'),
    ('tl', 'TL', 'lcs', NULL, 'Team Liquid', 'Team Liquid'),
    ('tt', 'TT', 'lpl', NULL, 'ThunderTalk Gaming', 'ThunderTalk Gaming'),
    ('bro-c', 'BROC', 'lck_cl', 'bro', '한진 브리온 챌린저스', 'BRO Challengers'),
    ('dk-c', 'DKC', 'lck_cl', 'dk', '디플러스 기아 챌린저스', 'DK Challengers'),
    ('drx-c', 'KRXC', 'lck_cl', 'drx', '키움 DRX 챌린저스', 'KRX Challengers'),
    ('hle-c', 'HLEC', 'lck_cl', 'hle', '한화생명e스포츠 챌린저스', 'HLE Challengers'),
    ('kt-c', 'KTC', 'lck_cl', 'kt', 'kt 롤스터 챌린저스', 'KT Challengers'),
    ('ns-c', 'NSC', 'lck_cl', 'ns', '농심 레드포스 챌린저스', 'NS Challengers'),
    ('t1-a', 'T1A', 'lck_cl', 't1', 'T1 이스포츠 아카데미', 'T1 Esports Academy')
ON CONFLICT (team_id) DO NOTHING;

-- 2. 새 인물
INSERT INTO app.person AS p (person_id, nick_name, real_name, birth_date, nationality)
VALUES
    ('easyhoon', 'Easyhoon', '이지훈', DATE '1992-11-23', 'KR'),
    ('frog', 'Frog', '이민회', DATE '2005-06-30', 'KR'),
    ('sharvel', 'Sharvel', '김단우', DATE '2007-08-26', 'KR'),
    ('setab', 'SeTab', '송경진', DATE '2004-10-13', 'KR'),
    ('bluffing', 'Bluffing', '박규용', DATE '2008-12-07', 'KR'),
    ('cloud', 'Cloud', '문현호', DATE '2007-04-25', 'KR'),
    ('noah', 'Noah', '오현택', DATE '2001-10-04', 'KR'),
    ('thanatos', 'Thanatos', '박승규', DATE '2004-05-01', 'KR'),
    ('deft', 'Deft', '김혁규', DATE '1996-10-23', 'KR'),
    ('roach', 'Roach', '김강희', DATE '1999-01-31', 'KR'),
    ('umti', 'UmTi', '엄성현', DATE '1999-06-02', 'KR'),
    ('onfleek', 'OnFleek', '김장겸', DATE '1997-12-20', 'KR'),
    ('ssumday', 'Ssumday', '김찬호', DATE '1996-07-03', 'KR'),
    ('bono', 'bonO', '김기범', DATE '1995-02-27', 'KR'),
    ('zzus', 'Zzus', '장준수', DATE '1998-08-30', 'KR')
ON CONFLICT (person_id) DO UPDATE
   SET nick_name = EXCLUDED.nick_name, real_name = EXCLUDED.real_name,
       birth_date = COALESCE(EXCLUDED.birth_date, p.birth_date), updated_at = CURRENT_TIMESTAMP;

-- 3. 새 인물의 스토브리그 전 소속 (스토브리그 목록의 "이전 팀" 이 된다)
INSERT INTO app.esports_contract (person_id, team_id, role, position, contract_type, start_date, end_date, note)
SELECT v.person_id, v.team_id, v.role, v.position, v.contract_type, v.start_date::DATE, v.end_date::DATE, v.note
  FROM (VALUES
    ('umti', 'jag', 'PLAYER', 'JGL', 'SIGN', '2019-12-05', '2020-11-17', NULL),
    ('umti', 'bro', 'PLAYER', 'JGL', 'SIGN', '2020-12-04', '2023-11-21', '당시 OKSavingsBank BRION'),
    ('deft', 'drx', 'PLAYER', 'AD', 'SIGN', '2021-12-04', '2022-11-22', NULL),
    ('roach', 't1-a', 'COACH', NULL, 'SIGN', '2021-12-06', '2022-11-22', '당시 T1 Challengers'),
    ('sharvel', 'dk-c', 'PLAYER', 'JGL', 'SIGN', '2022-06-15', '2026-06-28', '당시 DK Youth · DK Challengers'),
    ('deft', 'dk', 'PLAYER', 'AD', 'SIGN', '2022-11-23', '2023-11-21', '당시 Dplus KIA'),
    ('roach', 't1', 'COACH', NULL, 'SIGN', '2022-11-28', '2024-11-14', NULL),
    ('frog', 'drx-c', 'PLAYER', 'TOP', 'SIGN', '2023-05-23', '2026-07-28', '소속 라벨이 로고뿐 — KRX 2군으로 봄'),
    ('cloud', 't1-a', 'PLAYER', 'SPT', 'SIGN', '2023-09-27', '2023-11-24', '당시 T1 Esports Academy Rookies'),
    ('bluffing', 'hle-c', 'PLAYER', 'SPT', 'SIGN', '2023-10-20', '2026-11-16', '당시 HLE Academy · HLE Challengers'),
    ('deft', 'kt', 'PLAYER', 'AD', 'SIGN', '2023-11-25', '2024-11-18', NULL),
    ('umti', 'tl', 'PLAYER', 'JGL', 'SIGN', '2023-11-29', '2025-06-13', NULL),
    ('cloud', 't1-a', 'PLAYER', 'SPT', 'SIGN', '2023-12-28', '2026-11-16', NULL),
    ('thanatos', 'c9', 'PLAYER', 'TOP', 'SIGN', '2024-04-16', '2026-11-24', '당시 Cloud9 Kia'),
    ('bono', 'ns-c', 'COACH', NULL, 'SIGN', '2024-11-22', '2026-11-17', NULL),
    ('setab', 'tt', 'PLAYER', 'MID', 'SIGN', '2024-12-12', '2025-11-26', NULL),
    ('zzus', 'kt-c', 'COACH', NULL, 'SIGN', '2024-12-18', '2026-11-20', '당시 KT Academy'),
    ('noah', 'gx', 'PLAYER', 'AD', 'SIGN', '2025-01-16', '2026-11-14', NULL),
    ('setab', 'ns-c', 'PLAYER', 'MID', 'SIGN', '2025-11-27', '2026-11-16', NULL),
    ('easyhoon', 't1', 'COACH', NULL, 'SIGN', '2026-04-23', '2026-11-17', '만료일 미확인 — 2026 시즌 계약 공통 만료일'),
    ('ssumday', 'bro-c', 'COACH', NULL, 'SIGN', '2026-06-23', '2026-11-16', NULL),
    ('sharvel', 'dn', 'PLAYER', 'JGL', 'SIGN', '2026-06-29', '2026-11-17', NULL),
    ('frog', 'drx', 'PLAYER', 'TOP', 'SIGN', '2026-07-29', '2026-11-16', NULL)
  ) AS v (person_id, team_id, role, position, contract_type, start_date, end_date, note)
 WHERE NOT EXISTS (
        SELECT 1 FROM app.esports_contract c
         WHERE c.person_id = v.person_id AND c.team_id = v.team_id AND c.start_date = v.start_date::DATE);

-- 4. 직전 계약 조기 종료 (재계약·팀 내 이동·이적·방출)
UPDATE app.esports_contract SET actual_end_date = DATE '2026-11-24', end_reason = 'RELEASED', updated_at = CURRENT_TIMESTAMP
 WHERE person_id = 'duro' AND team_id = 'gen' AND start_date = DATE '2024-11-20';
UPDATE app.esports_contract SET actual_end_date = DATE '2026-11-16', end_reason = 'RENEWED', updated_at = CURRENT_TIMESTAMP
 WHERE person_id = 'vicla' AND team_id = 'bfx' AND start_date = DATE '2025-06-21';
UPDATE app.esports_contract SET actual_end_date = DATE '2026-11-16', end_reason = 'RENEWED', updated_at = CURRENT_TIMESTAMP
 WHERE person_id = 'minit' AND team_id = 'dn' AND start_date = DATE '2025-11-18';
UPDATE app.esports_contract SET actual_end_date = DATE '2026-11-16', end_reason = 'RENEWED', updated_at = CURRENT_TIMESTAMP
 WHERE person_id = 'ggoong' AND team_id = 'dn' AND start_date = DATE '2026-05-19';
UPDATE app.esports_contract SET actual_end_date = DATE '2026-11-16', end_reason = 'MOVED', updated_at = CURRENT_TIMESTAMP
 WHERE person_id = 'mowgli' AND team_id = 'hle' AND start_date = DATE '2022-11-30';
UPDATE app.esports_contract SET actual_end_date = DATE '2026-11-16', end_reason = 'TRANSFERRED', updated_at = CURRENT_TIMESTAMP
 WHERE person_id = 'crazy' AND team_id = 'ns' AND start_date = DATE '2024-11-22';
UPDATE app.esports_contract SET actual_end_date = DATE '2026-11-16', end_reason = 'TRANSFERRED', updated_at = CURRENT_TIMESTAMP
 WHERE person_id = 'cuzz' AND team_id = 'kt' AND start_date = DATE '2024-11-21';
UPDATE app.esports_contract SET actual_end_date = DATE '2026-11-22', end_reason = 'TRANSFERRED', updated_at = CURRENT_TIMESTAMP
 WHERE person_id = 'delight' AND team_id = 'hle' AND start_date = DATE '2023-11-22';

-- 5. 스토브리그 계약 (시작일 = 발표일)
INSERT INTO app.esports_contract (person_id, team_id, role, position, contract_type, start_date, end_date, note)
SELECT v.person_id, v.team_id, v.role, v.position, v.contract_type, v.start_date::DATE, v.end_date::DATE, v.note
  FROM (VALUES
    ('crazy', 'dn', 'COACH', NULL, 'TRANSFER', '2026-11-17', '2027-11-15', NULL),
    ('cuzz', 'dn', 'PLAYER', 'JGL', 'TRANSFER', '2026-11-17', '2027-11-15', NULL),
    ('ggoong', 'dn', 'HEAD_COACH', NULL, 'RENEWAL', '2026-11-17', '2028-11-20', '감독 대행 → 감독'),
    ('minit', 'dn', 'COACH', NULL, 'RENEWAL', '2026-11-17', '2027-11-15', NULL),
    ('mowgli', 'hle', 'HEAD_COACH', NULL, 'MOVE', '2026-11-17', '2027-11-15', '코치 → 감독'),
    ('onfleek', 'bro', 'COACH', NULL, 'SIGN', '2026-11-17', '2027-11-15', NULL),
    ('ssumday', 'bro', 'COACH', NULL, 'RENEWAL', '2026-11-17', '2027-11-15', NULL),
    ('vicla', 'bfx', 'PLAYER', 'MID', 'RENEWAL', '2026-11-17', '2027-11-15', NULL),
    ('bono', 'ns', 'COACH', NULL, 'RENEWAL', '2026-11-18', '2028-11-20', NULL),
    ('calix', 'ns', 'PLAYER', 'MID', 'RENEWAL', '2026-11-18', '2028-11-20', NULL),
    ('kingen', 'ns', 'PLAYER', 'TOP', 'RENEWAL', '2026-11-18', '2028-11-20', NULL),
    ('pollu', 'ns-c', 'PLAYER', 'SPT', 'SIGN', '2026-11-18', '2027-11-15', NULL),
    ('setab', 'bro', 'PLAYER', 'MID', 'SIGN', '2026-11-18', '2027-11-15', NULL),
    ('ucal', 'dn', 'PLAYER', 'MID', 'SIGN', '2026-11-18', '2027-11-15', NULL),
    ('vincenzo', 'bfx', 'PLAYER', 'JGL', 'SIGN', '2026-11-18', '2028-11-20', NULL),
    ('andil', 'ns', 'PLAYER', 'SPT', 'SIGN', '2026-11-19', NULL, NULL),
    ('bluffing', 'dn', 'PLAYER', 'SPT', 'SIGN', '2026-11-19', '2028-11-20', NULL),
    ('cvmax', 'dk', 'HEAD_COACH', NULL, 'SIGN', '2026-11-19', '2027-11-15', NULL),
    ('deft', 'ns', 'PLAYER', 'AD', 'SIGN', '2026-11-19', NULL, NULL),
    ('pyosik', 'ns', 'PLAYER', 'JGL', 'SIGN', '2026-11-19', NULL, NULL),
    ('raptor', 'kt', 'PLAYER', 'JGL', 'SIGN', '2026-11-19', '2027-11-15', NULL),
    ('showmaker', 'dk', 'PLAYER', 'MID', 'SIGN', '2026-11-19', '2027-11-15', NULL),
    ('smash', 'dk', 'PLAYER', 'AD', 'SIGN', '2026-11-19', '2027-11-15', NULL),
    ('doran', 'dk', 'PLAYER', 'TOP', 'SIGN', '2026-11-20', '2027-11-15', NULL),
    ('kanavi', 'dk', 'PLAYER', 'JGL', 'SIGN', '2026-11-20', '2027-11-15', NULL),
    ('kellin', 'kt', 'PLAYER', 'SPT', 'SIGN', '2026-11-20', '2028-11-20', NULL),
    ('lyn', 'ns', 'COACH', NULL, 'SIGN', '2026-11-20', NULL, NULL),
    ('noah', 'bfx', 'PLAYER', 'AD', 'SIGN', '2026-11-20', '2027-11-15', NULL),
    ('zzus', 'kt', 'COACH', NULL, 'RENEWAL', '2026-11-21', NULL, NULL),
    ('delight', 'dk', 'PLAYER', 'SPT', 'TRANSFER', '2026-11-23', '2027-11-15', NULL),
    ('life', 'hle', 'COACH', NULL, 'SIGN', '2026-11-23', NULL, '선수 → 코치'),
    ('sonstar', 'hle', 'COACH', NULL, 'SIGN', '2026-11-23', NULL, NULL),
    ('canyon', 'hle', 'PLAYER', 'JGL', 'SIGN', '2026-11-24', '2027-11-15', NULL),
    ('cloud', 'gen', 'PLAYER', 'SPT', 'SIGN', '2026-11-24', '2027-11-15', NULL),
    ('easyhoon', 't1', 'COACH', NULL, 'SIGN', '2026-11-24', '2027-11-15', NULL),
    ('roach', 't1', 'HEAD_COACH', NULL, 'SIGN', '2026-11-24', '2027-11-15', NULL),
    ('sharvel', 'gen', 'PLAYER', 'JGL', 'SIGN', '2026-11-24', '2027-11-15', NULL),
    ('siwoo', 'gen', 'PLAYER', 'TOP', 'SIGN', '2026-11-24', '2027-11-15', NULL),
    ('umti', 't1', 'COACH', NULL, 'SIGN', '2026-11-24', '2027-11-15', NULL),
    ('taeyoon', 'kt', 'PLAYER', 'AD', 'SIGN', '2026-11-25', '2027-11-15', NULL),
    ('thanatos', 'bfx', 'PLAYER', 'TOP', 'SIGN', '2026-11-25', '2028-11-20', NULL),
    ('zeus', 't1', 'PLAYER', 'TOP', 'SIGN', '2026-11-25', '2029-11-19', NULL),
    ('kiin', 'hle', 'PLAYER', 'TOP', 'SIGN', '2026-11-26', '2027-11-15', NULL),
    ('career', 'hle', 'PLAYER', 'SPT', 'SIGN', '2026-11-28', NULL, NULL),
    ('duke', 'gen', 'COACH', NULL, 'SIGN', '2026-12-02', NULL, NULL),
    ('frog', 'c9', 'PLAYER', 'TOP', 'SIGN', '2026-12-02', '2028-11-20', NULL),
    ('nova', 'gen', 'COACH', NULL, 'SIGN', '2026-12-02', '2027-11-15', NULL)
  ) AS v (person_id, team_id, role, position, contract_type, start_date, end_date, note)
 WHERE NOT EXISTS (
        SELECT 1 FROM app.esports_contract c
         WHERE c.person_id = v.person_id AND c.team_id = v.team_id AND c.start_date = v.start_date::DATE);

COMMIT;
