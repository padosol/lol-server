package com.example.lolserver.esports.application;

import com.example.lolserver.common.error.CoreException;
import com.example.lolserver.common.error.ErrorType;
import com.example.lolserver.esports.application.model.readmodel.StoveContractReadModel;
import com.example.lolserver.esports.application.model.readmodel.StoveFreeAgentReadModel;
import com.example.lolserver.esports.application.model.readmodel.StoveLeagueReadModel;
import com.example.lolserver.esports.application.model.readmodel.StoveMoveReadModel;
import com.example.lolserver.esports.application.model.readmodel.StoveWindowReadModel;
import com.example.lolserver.esports.application.port.out.EsportsQueryPort;
import com.example.lolserver.esports.domain.vo.ContractType;
import com.example.lolserver.esports.domain.vo.EndReason;
import com.example.lolserver.esports.domain.vo.Position;
import com.example.lolserver.esports.domain.vo.Role;
import com.example.lolserver.esports.domain.vo.StoveMoveType;
import com.example.lolserver.esports.application.port.out.LeaguePersistencePort;
import com.example.lolserver.esports.application.port.out.TeamPersistencePort;
import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.extension.ExtendWith;
import org.mockito.InjectMocks;
import org.mockito.Mock;
import org.mockito.junit.jupiter.MockitoExtension;

import java.time.LocalDate;
import java.util.List;
import java.util.Optional;
import java.util.Set;

import static org.assertj.core.api.Assertions.assertThat;
import static org.assertj.core.api.Assertions.assertThatThrownBy;
import static org.mockito.ArgumentMatchers.any;
import static org.mockito.BDDMockito.given;
import static org.mockito.Mockito.never;
import static org.mockito.Mockito.verify;

@ExtendWith(MockitoExtension.class)
class EsportsQueryServiceTest {

    @Mock
    private EsportsQueryPort esportsQueryPort;

    @Mock
    private LeaguePersistencePort leaguePersistencePort;

    @Mock
    private TeamPersistencePort teamPersistencePort;

    @InjectMocks
    private EsportsQueryService service;

    @DisplayName("없는 팀의 상세를 찾으면 404")
    @Test
    void getTeamDetail_없으면_ESPORTS_TEAM_NOT_FOUND() {
        given(esportsQueryPort.findTeamDetail("nope")).willReturn(Optional.empty());

        assertThatThrownBy(() -> service.getTeamDetail("nope"))
                .isInstanceOf(CoreException.class)
                .extracting("errorType").isEqualTo(ErrorType.ESPORTS_TEAM_NOT_FOUND);
    }

    @DisplayName("없는 팀의 로스터를 찾으면 조회하지 않고 404")
    @Test
    void getCurrentRoster_없는팀이면_ESPORTS_TEAM_NOT_FOUND() {
        given(teamPersistencePort.exists("nope")).willReturn(false);

        assertThatThrownBy(() -> service.getCurrentRoster("nope"))
                .isInstanceOf(CoreException.class)
                .extracting("errorType").isEqualTo(ErrorType.ESPORTS_TEAM_NOT_FOUND);
        verify(esportsQueryPort, never()).findCurrentRoster(any());
    }

    @DisplayName("연결되지 않았거나 비공개인 소환사로 찾으면 404")
    @Test
    void getPersonByPuuid_연결없으면_PERSON_NOT_FOUND() {
        given(esportsQueryPort.findPersonByPuuid("puuid-x")).willReturn(Optional.empty());

        assertThatThrownBy(() -> service.getPersonByPuuid("puuid-x"))
                .isInstanceOf(CoreException.class)
                .extracting("errorType").isEqualTo(ErrorType.PERSON_NOT_FOUND);
    }

    @DisplayName("없는 리그의 스토브리그를 찾으면 404")
    @Test
    void getStoveLeague_없는리그면_ESPORTS_LEAGUE_NOT_FOUND() {
        given(leaguePersistencePort.existsLeague("nope")).willReturn(false);

        assertThatThrownBy(() -> service.getStoveLeague("nope"))
                .isInstanceOf(CoreException.class)
                .extracting("errorType").isEqualTo(ErrorType.ESPORTS_LEAGUE_NOT_FOUND);
    }

    @DisplayName("끝난 시즌이 없으면 기간 없이 빈 스토브리그")
    @Test
    void getStoveLeague_끝난시즌이_없으면_빈목록() {
        given(leaguePersistencePort.existsLeague("lck")).willReturn(true);
        given(esportsQueryPort.findStoveWindow("lck")).willReturn(Optional.empty());

        StoveLeagueReadModel result = service.getStoveLeague("lck");

        assertThat(result.from()).isNull();
        assertThat(result.moves()).isEmpty();
        verify(esportsQueryPort, never()).findStoveContracts(any(), any(), any());
    }

    @DisplayName("이동 유형을 정하고, 기간 전에 끝난 직전 계약은 직전 소속으로 보지 않는다")
    @Test
    void getStoveLeague_이동유형과_직전소속() {
        LocalDate from = LocalDate.of(2026, 9, 14);
        given(leaguePersistencePort.existsLeague("lck")).willReturn(true);
        given(esportsQueryPort.findStoveWindow("lck")).willReturn(Optional.of(new StoveWindowReadModel(from, null)));
        given(esportsQueryPort.findStoveContracts("lck", from, null)).willReturn(List.of(
                stoveContract("zeus", "t1", "t1", false, "hle", "hle", false, LocalDate.of(2026, 11, 16)),
                stoveContract("oner", "t1", "t1", false, "t1", "t1", false, LocalDate.of(2026, 11, 17)),
                stoveContract("zzus", "kt", "kt", false, "kt-c", "kt", true, LocalDate.of(2026, 11, 20)),
                stoveContract("deft", "ns", "ns", false, "kt", "kt", false, LocalDate.of(2024, 11, 18)),
                stoveContract("onfleek", "bro", "bro", false, null, null, false, null)));
        given(esportsQueryPort.findStoveFreeAgents("lck", from)).willReturn(List.of(new StoveFreeAgentReadModel(
                "duro", "Duro", null, Role.PLAYER, Position.SPT, "gen", LocalDate.of(2026, 11, 24), EndReason.RELEASED)));
        given(esportsQueryPort.findStoveRetirements("lck", from, null)).willReturn(List.of());
        given(esportsQueryPort.findTeamsByIds(any())).willReturn(List.of());

        StoveLeagueReadModel result = service.getStoveLeague("lck");

        assertThat(result.moves()).extracting(StoveMoveReadModel::type).containsExactly(
                StoveMoveType.TRANSFER, StoveMoveType.RENEWAL, StoveMoveType.CALL_UP, StoveMoveType.JOIN,
                StoveMoveType.JOIN);
        assertThat(result.moves().get(3).fromTeamId()).isNull();
        assertThat(result.moves().get(0).fromTeamId()).isEqualTo("hle");
        verify(esportsQueryPort).findTeamsByIds(Set.of("t1", "hle", "kt-c", "kt", "ns", "bro", "gen"));
    }

    private static StoveContractReadModel stoveContract(String personId, String toTeam, String toOrg, boolean toChild,
                                                        String fromTeam, String fromOrg, boolean fromChild,
                                                        LocalDate fromLastDay) {
        return new StoveContractReadModel(personId, personId, null, Role.PLAYER, Position.TOP, ContractType.SIGN,
                LocalDate.of(2026, 11, 20), LocalDate.of(2027, 11, 15), toTeam, toOrg, toChild, fromTeam, fromOrg,
                fromChild, fromTeam == null ? null : Role.PLAYER, fromLastDay);
    }
}
