package com.example.lolserver.esports.adapter.out.persistence.query;

import com.example.lolserver.esports.EsportsPostgresTestBase;
import com.example.lolserver.esports.application.model.readmodel.StoveContractReadModel;
import com.example.lolserver.esports.application.model.readmodel.StoveFreeAgentReadModel;
import com.example.lolserver.esports.application.model.readmodel.StoveRetirementReadModel;
import com.example.lolserver.esports.application.model.readmodel.StoveWindowReadModel;
import com.example.lolserver.esports.application.model.readmodel.TeamReadModel;
import com.example.lolserver.esports.application.port.out.EsportsQueryPort;
import com.example.lolserver.esports.domain.vo.EndReason;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;

import java.time.LocalDate;
import java.util.List;
import java.util.Set;

import static org.assertj.core.api.Assertions.assertThat;

/** 스토브리그 조회. 시즌은 60일 전에 끝났다 — 기간은 59일 전부터. 날짜는 모두 오늘(CURRENT_DATE) 기준이다. */
class EsportsStoveLeagueQueryTest extends EsportsPostgresTestBase {

    @Autowired
    private EsportsQueryPort queryPort;

    private LocalDate today;

    @BeforeEach
    void setUp() {
        today = jdbcTemplate.queryForObject("SELECT CURRENT_DATE", LocalDate.class);
        sql("""
                INSERT INTO esports_league (league_id, name, sort_order) VALUES ('lck', 'LCK', 10), ('lck_cl', 'LCK CL', 20);
                INSERT INTO esports_season (season_id, league_id, name, year, start_date, end_date)
                VALUES ('lck_old', 'lck', 'old', 2025, CURRENT_DATE - 700, CURRENT_DATE - 450),
                       ('lck_s', 'lck', 'season', 2026, CURRENT_DATE - 300, CURRENT_DATE - 60);
                INSERT INTO esports_team (team_id, team_code, name, home_league_id) VALUES
                    ('t1', 'T1', 'T1', 'lck'), ('gen', 'GEN', 'Gen.G', 'lck'), ('kt', 'KT', 'kt', 'lck');
                INSERT INTO esports_team (team_id, team_code, name, home_league_id, parent_team_id) VALUES
                    ('t1a', 'T1A', 'T1 Academy', 'lck_cl', 't1');
                INSERT INTO esports_team (team_id, team_code, name) VALUES ('ext', 'EXT', 'Abroad');
                INSERT INTO person (person_id, nick_name) VALUES
                    ('p_renew', 'Renew'), ('p_transfer', 'Transfer'), ('p_up', 'Up'), ('p_join', 'Join'),
                    ('p_out', 'Out'), ('p_cl', 'ClOnly'), ('p_fa', 'Fa'), ('p_old_fa', 'OldFa'), ('p_ret', 'Ret'),
                    ('p_mid', 'Mid'), ('p_loan', 'Loan');
                INSERT INTO esports_contract (person_id, team_id, role, position, contract_type, start_date, end_date) VALUES
                    ('p_renew', 't1', 'PLAYER', 'MID', 'SIGN', CURRENT_DATE - 500, CURRENT_DATE - 40),
                    ('p_renew', 't1', 'PLAYER', 'MID', 'SIGN', CURRENT_DATE - 30, CURRENT_DATE + 300),
                    ('p_transfer', 'gen', 'PLAYER', 'TOP', 'SIGN', CURRENT_DATE - 500, CURRENT_DATE - 40),
                    ('p_transfer', 'kt', 'PLAYER', 'TOP', 'SIGN', CURRENT_DATE - 20, CURRENT_DATE + 300),
                    ('p_up', 't1a', 'PLAYER', 'JGL', 'SIGN', CURRENT_DATE - 400, CURRENT_DATE - 25),
                    ('p_up', 't1', 'PLAYER', 'JGL', 'RENEWAL', CURRENT_DATE - 24, CURRENT_DATE + 300),
                    ('p_join', 'kt', 'PLAYER', 'AD', 'SIGN', CURRENT_DATE - 900, CURRENT_DATE - 700),
                    ('p_join', 't1', 'COACH', NULL, 'SIGN', CURRENT_DATE - 10, NULL),
                    ('p_out', 'gen', 'PLAYER', 'SPT', 'SIGN', CURRENT_DATE - 500, CURRENT_DATE - 50),
                    ('p_out', 'ext', 'PLAYER', 'SPT', 'SIGN', CURRENT_DATE - 5, CURRENT_DATE + 300),
                    ('p_cl', 't1a', 'PLAYER', 'SPT', 'SIGN', CURRENT_DATE - 500, CURRENT_DATE - 50),
                    ('p_cl', 'ext', 'PLAYER', 'SPT', 'SIGN', CURRENT_DATE - 5, CURRENT_DATE + 300),
                    ('p_fa', 'kt', 'PLAYER', 'MID', 'SIGN', CURRENT_DATE - 500, CURRENT_DATE - 45),
                    ('p_old_fa', 'kt', 'PLAYER', 'MID', 'SIGN', CURRENT_DATE - 900, CURRENT_DATE - 100),
                    ('p_ret', 'gen', 'PLAYER', 'AD', 'SIGN', CURRENT_DATE - 500, CURRENT_DATE - 35),
                    ('p_mid', 't1', 'PLAYER', 'TOP', 'SIGN', CURRENT_DATE - 100, CURRENT_DATE + 100),
                    ('p_loan', 'gen', 'PLAYER', 'JGL', 'SIGN', CURRENT_DATE - 300, CURRENT_DATE + 300),
                    ('p_loan', 'kt', 'PLAYER', 'JGL', 'LOAN', CURRENT_DATE - 15, CURRENT_DATE + 100);
                INSERT INTO esports_career_event (person_id, event_type, event_date, team_id)
                VALUES ('p_ret', 'RETIRE', CURRENT_DATE - 30, 'gen');
                """);
    }

    @Test
    void findStoveWindow_가장최근에_끝난시즌_다음날부터_끝없이() {
        StoveWindowReadModel window = queryPort.findStoveWindow("lck").orElseThrow();

        assertThat(window.from()).isEqualTo(today.minusDays(59));
        assertThat(window.to()).isNull();
    }

    @Test
    void findStoveWindow_다음시즌이_있으면_그_전날까지() {
        sql("""
                INSERT INTO esports_season (season_id, league_id, name, year, start_date, end_date)
                VALUES ('lck_next', 'lck', 'next', 2027, CURRENT_DATE + 30, CURRENT_DATE + 200);
                """);

        StoveWindowReadModel window = queryPort.findStoveWindow("lck").orElseThrow();

        assertThat(window.to()).isEqualTo(today.plusDays(29));
    }

    @Test
    void findStoveWindow_끝난시즌이_없으면_empty() {
        assertThat(queryPort.findStoveWindow("lck_cl")).isEmpty();
    }

    @Test
    void findStoveContracts_기간에_시작한_리그팀_관련_계약을_직전계약과_함께_최신순으로() {
        List<StoveContractReadModel> rows = queryPort.findStoveContracts("lck", today.minusDays(59), null);

        assertThat(rows).extracting(StoveContractReadModel::personId)
                .containsExactly("p_out", "p_join", "p_transfer", "p_up", "p_renew");
        StoveContractReadModel up = rows.get(3);
        assertThat(up.fromTeamId()).isEqualTo("t1a");
        assertThat(up.fromIsChild()).isTrue();
        assertThat(up.fromOrganizationId()).isEqualTo("t1");
        assertThat(up.toTeamId()).isEqualTo("t1");
        assertThat(up.toIsChild()).isFalse();
        StoveContractReadModel join = rows.get(1);
        assertThat(join.fromTeamId()).isEqualTo("kt");
        assertThat(join.fromLastDay()).isEqualTo(today.minusDays(700));
        assertThat(join.lastDay()).isNull();
        assertThat(rows.get(0).toTeamId()).isEqualTo("ext");
    }

    @Test
    void findStoveFreeAgents_기간에_끝나고_새계약이_없는사람_은퇴는_뺀다() {
        List<StoveFreeAgentReadModel> rows = queryPort.findStoveFreeAgents("lck", today.minusDays(59));

        assertThat(rows).extracting(StoveFreeAgentReadModel::personId).containsExactly("p_fa");
        assertThat(rows.get(0).lastTeamId()).isEqualTo("kt");
        assertThat(rows.get(0).endReason()).isEqualTo(EndReason.EXPIRED);
    }

    @Test
    void findStoveRetirements_직전팀이_리그팀인_은퇴() {
        List<StoveRetirementReadModel> rows = queryPort.findStoveRetirements("lck", today.minusDays(59), null);

        assertThat(rows).extracting(StoveRetirementReadModel::personId).containsExactly("p_ret");
        assertThat(rows.get(0).lastTeamId()).isEqualTo("gen");
    }

    @Test
    void findTeamsByIds_빈목록이면_조회하지_않는다() {
        assertThat(queryPort.findTeamsByIds(Set.of())).isEmpty();
        assertThat(queryPort.findTeamsByIds(Set.of("t1", "gen"))).extracting(TeamReadModel::teamId)
                .containsExactlyInAnyOrder("t1", "gen");
    }
}
