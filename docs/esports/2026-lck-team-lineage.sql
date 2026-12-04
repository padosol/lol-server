-- =====================================================================================
-- 팀 이름 연표 — 28개 팀의 지나간 이름 68건 · 창단일 · 해체일(8개 팀)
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
-- 해체·소멸은 확인했지만 하루 단위 날짜를 찾지 못해 비워 둔 팀 (관리자 화면 POST /teams/{id}/disbandment 로 넣는다)
--   bbq        Ever → ESC Ever → bbq OLIVERS → Team ESC → ESC Shane, 2020-08 프랜차이즈 탈락 뒤 해체(2020-12 무렵)
--   darkwolves 2017 무렵 소멸
--   spear      2022 하반기 LoL 팀 해체
--   gcbusan    2021 전에 소멸
--   banplz     2017 CK 스프링 뒤 소멸
--
-- 출처 (2026-12-04 열람): ko/en Wikipedia 팀 문서, Liquipedia·Leaguepedia·나무위키(검색 인용),
--   Inven·OSEN·쿠키뉴스·아이뉴스24·아시아경제 등 개명·인수 발표 기사. 원본 표는 roster-source/team_lineage.py.
--
-- 실행: 2026-lck-baseline-roster.sql 다음에 psql 로 실행한다(앱 부팅 때 자동 실행되지 않는다). 다시 실행해도 된다.
--   ★ 이 파일이 다루는 팀의 이름 이력은 지우고 다시 넣는다 — 관리자 화면에서 넣은 개명 이력도 지워진다.
-- 실행 뒤 SELECT * FROM app.v_esports_roster_invalid; 가 0행이어야 한다.
-- =====================================================================================

BEGIN;

-- 0. 지금 구단의 옛 팀으로 밝혀진 팀을 합친다 (이 팀들로 넣은 계약·사건을 옮기고 팀을 지운다)
UPDATE app.esports_contract SET note = COALESCE(note, '당시 MVP Ozone'), team_id = 'gen', updated_at = CURRENT_TIMESTAMP WHERE team_id = 'mvp';
UPDATE app.esports_career_event SET team_id = 'gen' WHERE team_id = 'mvp';
UPDATE app.esports_team SET parent_team_id = 'gen' WHERE parent_team_id = 'mvp';
UPDATE app.esports_contract SET note = COALESCE(note, '당시 NaJin e-mFire'), team_id = 'bro', updated_at = CURRENT_TIMESTAMP WHERE team_id = 'najin';
UPDATE app.esports_career_event SET team_id = 'bro' WHERE team_id = 'najin';
UPDATE app.esports_team SET parent_team_id = 'bro' WHERE parent_team_id = 'najin';
UPDATE app.esports_contract SET note = COALESCE(note, '당시 KONGDOO MONSTER'), team_id = 'bro', updated_at = CURRENT_TIMESTAMP WHERE team_id = 'kongdoo';
UPDATE app.esports_career_event SET team_id = 'bro' WHERE team_id = 'kongdoo';
UPDATE app.esports_team SET parent_team_id = 'bro' WHERE parent_team_id = 'kongdoo';
UPDATE app.esports_contract SET note = COALESCE(note, '당시 hyFresh BLADE'), team_id = 'bro', updated_at = CURRENT_TIMESTAMP WHERE team_id = 'hfb';
UPDATE app.esports_career_event SET team_id = 'bro' WHERE team_id = 'hfb';
UPDATE app.esports_team SET parent_team_id = 'bro' WHERE parent_team_id = 'hfb';
UPDATE app.esports_contract SET note = COALESCE(note, '당시 I Gaming Star'), team_id = 'ns', updated_at = CURRENT_TIMESTAMP WHERE team_id = 'igs';
UPDATE app.esports_career_event SET team_id = 'ns' WHERE team_id = 'igs';
UPDATE app.esports_team SET parent_team_id = 'ns' WHERE parent_team_id = 'igs';
UPDATE app.esports_contract SET note = COALESCE(note, '당시 ES Sharks'), team_id = 'ns', updated_at = CURRENT_TIMESTAMP WHERE team_id = 'sharks';
UPDATE app.esports_career_event SET team_id = 'ns' WHERE team_id = 'sharks';
UPDATE app.esports_team SET parent_team_id = 'ns' WHERE parent_team_id = 'sharks';
DELETE FROM app.esports_team_name_history WHERE team_id IN ('mvp', 'najin', 'kongdoo', 'hfb', 'igs', 'sharks');
DELETE FROM app.esports_team WHERE team_id IN ('mvp', 'najin', 'kongdoo', 'hfb', 'igs', 'sharks');
UPDATE app.esports_contract SET note = '당시 StarDust', updated_at = CURRENT_TIMESTAMP WHERE team_id = 'stardust' AND note IS NULL AND start_date < DATE '2016-10-05';

-- 1. 지나간 이름 — 이 파일이 다루는 팀의 이력은 지우고 다시 넣는다
DELETE FROM app.esports_team_name_history WHERE team_id IN ('t1', 'gen', 'hle', 'kt', 'dk', 'bfx', 'ns', 'drx', 'dn', 'bro', 't1-a', 'gen-a', 'hle-c', 'kt-c', 'dk-c', 'bfx-y', 'ns-c', 'drx-c', 'dn-c', 'bro-c', 'griffin', 'jag', 'cj', 'sbenu', 'ever8', 'stardust', 'srb', 'vsg');
INSERT INTO app.esports_team_name_history (team_id, team_code, name, name_eng, valid_from, valid_to, note)
VALUES
    ('t1', 'SKT', 'SK텔레콤 T1', 'SK telecom T1', DATE '2012-12-13', DATE '2013-02-25', '첫 팀(#1) 하나만 있던 시기'),
    ('t1', 'SKT', 'SK텔레콤 T1 #2', 'SK telecom T1 #2', DATE '2013-02-26', DATE '2013-11-11', '#1·#2 두 팀 운영 — 본류는 #2(→ K)'),
    ('t1', 'SKK', 'SK텔레콤 T1 K', 'SK telecom T1 K', DATE '2013-11-12', DATE '2014-12-01', '자매팀 S 와 함께 운영'),
    ('t1', 'SKT', 'SK텔레콤 T1', 'SK telecom T1', DATE '2014-12-02', DATE '2019-12-07', 'K·S 통합 — 2015 시즌 명단 발표일'),
    ('gen', 'MVP', 'MVP 화이트', 'MVP White', DATE '2012-05-07', DATE '2013-01-31', NULL),
    ('gen', 'MVP', 'MVP 오존', 'MVP Ozone', DATE '2013-02-01', DATE '2013-09-06', '네이밍 스폰서 계약'),
    ('gen', 'SSO', '삼성 갤럭시 오존', 'Samsung Galaxy Ozone', DATE '2013-09-07', DATE '2014-06-10', '삼성전자 인수 — 자매팀 MVP Blue 는 Samsung Galaxy Blue'),
    ('gen', 'SSW', '삼성 갤럭시 화이트', 'Samsung Galaxy White', DATE '2014-06-11', DATE '2014-11-27', NULL),
    ('gen', 'SSG', '삼성 갤럭시', 'Samsung Galaxy', DATE '2014-11-28', DATE '2017-11-29', 'White·Blue 통합 — 새 명단 발표일'),
    ('gen', 'KSV', 'KSV e스포츠', 'KSV eSports', DATE '2017-11-30', DATE '2018-05-03', '삼성이 KSV 에 매각'),
    ('hle', 'HYT', '후야 타이거즈', 'HUYA Tigers', DATE '2014-11-15', DATE '2015-01-04', NULL),
    ('hle', 'GET', 'GE 타이거즈', 'GE Tigers', DATE '2015-01-05', DATE '2015-05-17', NULL),
    ('hle', 'KOO', 'KOO 타이거즈', 'KOO Tigers', DATE '2015-05-18', DATE '2015-11-05', NULL),
    ('hle', 'TIG', '타이거즈', 'Tigers', DATE '2015-11-06', DATE '2016-01-05', '스폰서 계약 종료'),
    ('hle', 'ROX', 'ROX 타이거즈', 'ROX Tigers', DATE '2016-01-06', DATE '2018-04-15', NULL),
    ('kt', 'KTA', 'KT 롤스터 A', 'KT Rolster A', DATE '2012-10-10', DATE '2013-06-19', '자매팀 KT 롤스터 B(→ Bullets)와 함께 운영'),
    ('kt', 'KTA', 'KT 롤스터 애로우즈', 'KT Rolster Arrows', DATE '2013-06-20', DATE '2014-12-01', '자매팀 Bullets 와 함께 운영'),
    ('dk', 'DWG', '담원 게이밍', 'DAMWON Gaming', DATE '2017-05-28', DATE '2020-12-21', NULL),
    ('dk', 'DK', '담원 기아', 'DWG KIA', DATE '2020-12-22', DATE '2023-01-08', '기아 네이밍 스폰서 발표 — 2021 시즌부터'),
    ('dk', 'DK', '디플러스 기아', 'Dplus KIA', DATE '2023-01-09', DATE '2025-12-08', NULL),
    ('bfx', 'SB', '샌드박스 게이밍', 'SANDBOX Gaming', DATE '2018-12-18', DATE '2020-12-14', 'Team BattleComics 명단·LCK 자리 인수 — 그 전 계약은 Breath Meta·BattleComics 시절'),
    ('bfx', 'LSB', '리브 샌드박스', 'Liiv SANDBOX', DATE '2020-12-15', DATE '2023-12-14', NULL),
    ('bfx', 'FOX', '피어엑스', 'FearX', DATE '2023-12-15', DATE '2024-05-23', NULL),
    ('ns', 'IGS', '아이 게이밍 스타', 'I Gaming Star', DATE '2016-05-15', DATE '2018-01-11', NULL),
    ('ns', 'ESS', 'ES 샤크스', 'ES Sharks', DATE '2018-01-12', DATE '2019-05-27', NULL),
    ('ns', 'DYN', '팀 다이나믹스', 'Team Dynamics', DATE '2019-05-28', DATE '2020-12-16', '한국e스포츠아카데미 인수'),
    ('drx', 'IM', 'LG-IM', 'LG-IM', DATE '2012-05-07', DATE '2013-08-07', NULL),
    ('drx', 'IM', '인크레더블 미라클', 'Incredible Miracle', DATE '2013-08-08', DATE '2015-04-12', '2013~2014 #1·#2 두 팀 운영'),
    ('drx', 'LZ', '롱주 IM', 'LongZhu-IM', DATE '2015-04-13', DATE '2016-01-03', NULL),
    ('drx', 'LZ', '롱주 게이밍', 'Longzhu Gaming', DATE '2016-01-04', DATE '2018-01-07', NULL),
    ('drx', 'KZ', '킹존 드래곤X', 'KING-ZONE DragonX', DATE '2018-01-08', DATE '2019-10-09', '킹존 인수'),
    ('drx', 'DRX', '드래곤X', 'DragonX', DATE '2019-10-10', DATE '2020-06-06', 'DRX 법인으로 독립'),
    ('drx', 'DRX', 'DRX', 'DRX', DATE '2020-06-07', DATE '2026-03-18', NULL),
    ('dn', 'AF', '아프리카 프릭스', 'Afreeca Freecs', DATE '2016-01-07', DATE '2021-12-20', 'Rebels Anarchy 선수단으로 창단 — 그 전 계약은 Rebels Anarchy 시절'),
    ('dn', 'KDF', '광동 프릭스', 'KWANGDONG FREECS', DATE '2021-12-21', DATE '2024-12-25', '2022 시즌부터'),
    ('dn', 'DNF', 'DN 프릭스', 'DN FREECS', DATE '2024-12-26', DATE '2025-12-21', NULL),
    ('bro', 'NJS', '나진 소드', 'NaJin Sword', DATE '2012-02-14', DATE '2013-06-20', '자매팀 NaJin Shield 와 함께 운영'),
    ('bro', 'NJS', '나진 블랙 소드', 'NaJin Black Sword', DATE '2013-06-21', DATE '2014-12-01', '자매팀 NaJin White Shield 와 함께 운영'),
    ('bro', 'NJE', '나진 e엠파이어', 'NaJin e-mFire', DATE '2014-12-02', DATE '2016-01-04', 'Sword·Shield 통합 — 2015 시즌 명단 발표일'),
    ('bro', 'EMF', 'e엠파이어', 'e-mFire', DATE '2016-01-05', DATE '2016-02-18', '나진 후원 종료'),
    ('bro', 'KDM', '콩두 몬스터', 'KONGDOO MONSTER', DATE '2016-02-19', DATE '2018-11-19', '콩두컴퍼니 후원'),
    ('bro', 'BRB', '브리온 블레이드', 'BRION BLADE', DATE '2018-11-20', DATE '2020-06-18', '브리온컴퍼니 인수'),
    ('bro', 'HFB', '하이프레시 블레이드', 'hyFresh BLADE', DATE '2020-06-19', DATE '2020-12-15', NULL),
    ('bro', 'BRO', '프레딧 브리온', 'Fredit BRION', DATE '2020-12-16', DATE '2023-01-03', NULL),
    ('bro', 'BRO', '브리온', 'BRION', DATE '2023-01-04', DATE '2023-05-17', NULL),
    ('bro', 'BRO', 'OK저축은행 브리온', 'OKSavingsBank BRION', DATE '2023-05-18', DATE '2026-01-01', NULL),
    ('t1-a', 'T1C', 'T1 챌린저스', 'T1 Challengers', DATE '2020-11-13', DATE '2023-06-04', NULL),
    ('gen-a', 'GENC', '젠지 챌린저스', 'GEN Challengers', DATE '2020-12-16', DATE '2023-01-04', NULL),
    ('dk-c', 'DWGC', '담원 게이밍 챌린저스', 'DWG Challengers', DATE '2020-11-26', DATE '2021-01-06', NULL),
    ('dk-c', 'DKC', '담원 기아 챌린저스', 'DWG KIA Challengers', DATE '2021-01-07', DATE '2023-01-08', NULL),
    ('bfx-y', 'SBC', '샌드박스 게이밍 챌린저스', 'SANDBOX Gaming Challengers', DATE '2020-11-17', DATE '2020-12-14', NULL),
    ('bfx-y', 'LSBC', '리브 샌드박스 챌린저스', 'LSB Challengers', DATE '2020-12-15', DATE '2022-12-27', NULL),
    ('bfx-y', 'LSBY', '리브 샌드박스 유스', 'LSB Youth', DATE '2022-12-28', DATE '2023-12-14', NULL),
    ('bfx-y', 'FOXY', '피어엑스 유스', 'FearX Youth', DATE '2023-12-15', DATE '2024-05-23', NULL),
    ('ns-c', 'NSC', '농심 레드포스 챌린저스', 'NS Challengers', DATE '2021-01-12', DATE '2023-01-04', NULL),
    ('ns-c', 'NSEA', '농심 이스포츠 아카데미', 'NS ESPORTS ACADEMY', DATE '2023-01-05', DATE '2024-12-31', NULL),
    ('drx-c', 'DRXC', 'DRX 챌린저스', 'DRX Challengers', DATE '2021-01-07', DATE '2026-03-18', NULL),
    ('dn-c', 'AFC', '아프리카 프릭스 챌린저스', 'AF Challengers', DATE '2021-01-06', DATE '2021-12-20', NULL),
    ('dn-c', 'KDFC', '광동 프릭스 챌린저스', 'KDF Challengers', DATE '2021-12-21', DATE '2024-12-25', NULL),
    ('dn-c', 'DNFC', 'DN 프릭스 챌린저스', 'DNF Challengers', DATE '2024-12-26', DATE '2025-12-21', NULL),
    ('bro-c', 'HFBC', '하이프레시 블레이드 챌린저스', 'hyFresh BLADE Challengers', DATE '2020-11-03', DATE '2020-12-15', NULL),
    ('bro-c', 'BROC', '프레딧 브리온 챌린저스', 'Fredit BRION Challengers', DATE '2020-12-16', DATE '2023-01-03', NULL),
    ('bro-c', 'BROC', '브리온 챌린저스', 'BRION Challengers', DATE '2023-01-04', DATE '2023-05-17', NULL),
    ('bro-c', 'BROC', 'OK저축은행 브리온 챌린저스', 'OKSavingsBank BRION Challengers', DATE '2023-05-18', DATE '2026-01-01', NULL),
    ('jag', 'JAS', '진에어 그린윙스 스텔스', 'Jin Air Green Wings Stealth', DATE '2013-07-10', DATE '2014-12-01', 'Hoon Good Day 인수 — 자매팀 Falcons(ex-Eat Sleep Game)와 함께 운영'),
    ('cj', 'CJF', 'CJ 엔투스 프로스트', 'CJ Entus Frost', DATE '2013-02-01', DATE '2014-12-01', 'Azubu Frost 에서 개명 — 자매팀 CJ Entus Blaze'),
    ('stardust', 'SD', '스타더스트', 'StarDust', DATE '2015-12-05', DATE '2016-10-04', '출범일 미확인 — 첫 계약일'),
    ('stardust', 'APK', 'APK 프린스', 'APK Prince', DATE '2016-10-05', DATE '2020-06-06', NULL);

-- 2. 현재(또는 해체 때) 이름 · 이름 시작일 · 창단일 · 해체일
UPDATE app.esports_team AS t
   SET team_code    = COALESCE(v.team_code, t.team_code),
       name         = COALESCE(v.name, t.name),
       name_eng     = COALESCE(v.name_eng, t.name_eng),
       name_since   = COALESCE(v.name_since::DATE, t.name_since),
       founded_at   = COALESCE(v.founded_at::DATE, t.founded_at),
       disbanded_at = v.disbanded_at::DATE,
       updated_at   = CURRENT_TIMESTAMP
  FROM (VALUES
    ('t1', 'T1', 'T1', 'T1', DATE '2019-12-08', DATE '2012-12-13', NULL),
    ('gen', 'GEN', '젠지', 'Gen.G', DATE '2018-05-04', DATE '2012-05-07', NULL),
    ('hle', 'HLE', '한화생명e스포츠', 'Hanwha Life Esports', DATE '2018-04-16', DATE '2014-11-15', NULL),
    ('kt', 'KT', 'kt 롤스터', 'kt Rolster', DATE '2014-12-02', DATE '2012-10-10', NULL),
    ('dk', 'DK', '디플러스 기아', 'Dplus Kia', DATE '2025-12-09', DATE '2017-05-28', NULL),
    ('bfx', 'BFX', 'BNK 피어엑스', 'BNK FEARX', DATE '2024-05-24', DATE '2018-12-18', NULL),
    ('ns', 'NS', '농심 레드포스', 'Nongshim RedForce', DATE '2020-12-17', DATE '2016-05-15', NULL),
    ('drx', 'KRX', '키움 DRX', 'KIWOOM DRX', DATE '2026-03-19', DATE '2012-05-07', NULL),
    ('dn', 'DNS', 'DN 수퍼스', 'DN SOOPers', DATE '2025-12-22', DATE '2016-01-07', NULL),
    ('bro', 'BRO', '한진 브리온', 'HANJIN BRION', DATE '2026-01-02', DATE '2012-02-14', NULL),
    ('t1-a', 'T1A', 'T1 이스포츠 아카데미', 'T1 Esports Academy', DATE '2023-06-05', DATE '2020-11-13', NULL),
    ('gen-a', 'GGA', '젠지 글로벌 아카데미', 'GEN Global Academy', DATE '2023-01-05', DATE '2020-12-16', NULL),
    ('hle-c', NULL, NULL, NULL, NULL, DATE '2020-11-19', NULL),
    ('kt-c', NULL, NULL, NULL, NULL, DATE '2021-01-12', NULL),
    ('dk-c', 'DKC', '디플러스 기아 챌린저스', 'DK Challengers', DATE '2023-01-09', DATE '2020-11-26', NULL),
    ('bfx-y', 'BFXY', 'BNK 피어엑스 유스', 'BFX Youth', DATE '2024-05-24', DATE '2020-11-17', NULL),
    ('ns-c', 'NSC', '농심 레드포스 챌린저스', 'NS Challengers', DATE '2025-01-01', DATE '2021-01-12', NULL),
    ('drx-c', 'KRXC', '키움 DRX 챌린저스', 'KRX Challengers', DATE '2026-03-19', DATE '2021-01-07', NULL),
    ('dn-c', 'DNSC', 'DN 수퍼스 챌린저스', 'DNS Challengers', DATE '2025-12-22', DATE '2021-01-06', NULL),
    ('bro-c', 'BROC', '한진 브리온 챌린저스', 'BRO Challengers', DATE '2026-01-02', DATE '2020-11-03', NULL),
    ('griffin', NULL, NULL, NULL, NULL, NULL, DATE '2021-01-05'),
    ('jag', 'JAG', '진에어 그린윙스', 'Jin Air Greenwings', DATE '2014-12-02', DATE '2013-07-10', DATE '2020-11-17'),
    ('cj', 'CJ', 'CJ 엔투스', 'CJ Entus', DATE '2014-12-02', NULL, DATE '2017-11-13'),
    ('sbenu', NULL, NULL, NULL, NULL, DATE '2013-10-09', DATE '2016-10-07'),
    ('ever8', NULL, NULL, NULL, NULL, DATE '2015-01-07', DATE '2019-12-23'),
    ('stardust', 'SP', '설해원 프린스', 'SeolHaeOne Prince', DATE '2020-06-07', NULL, DATE '2020-11-17'),
    ('srb', NULL, NULL, NULL, NULL, DATE '2019-12-02', DATE '2020-06-15'),
    ('vsg', NULL, NULL, NULL, NULL, DATE '2018-11-18', DATE '2020-01-14')
  ) AS v (team_id, team_code, name, name_eng, name_since, founded_at, disbanded_at)
 WHERE t.team_id = v.team_id;

-- 3. 기본 로스터 SQL 을 먼저 실행했는지 확인 (팀이 하나라도 없으면 전부 되돌린다)
DO $$
BEGIN
    IF (SELECT COUNT(*) FROM app.esports_team WHERE team_id IN ('t1', 'gen', 'hle', 'kt', 'dk', 'bfx', 'ns', 'drx', 'dn', 'bro', 't1-a', 'gen-a', 'hle-c', 'kt-c', 'dk-c', 'bfx-y', 'ns-c', 'drx-c', 'dn-c', 'bro-c', 'griffin', 'jag', 'cj', 'sbenu', 'ever8', 'stardust', 'srb', 'vsg')) <> 28 THEN
        RAISE EXCEPTION '팀이 없습니다 — 2026-lck-baseline-roster.sql 을 먼저 실행하세요';
    END IF;
END $$;

COMMIT;
