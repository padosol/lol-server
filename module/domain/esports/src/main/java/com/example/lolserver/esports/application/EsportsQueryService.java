package com.example.lolserver.esports.application;

import com.example.lolserver.common.error.CoreException;
import com.example.lolserver.common.error.ErrorType;
import com.example.lolserver.common.support.PageResult;
import com.example.lolserver.esports.application.command.PersonSearchCommand;
import com.example.lolserver.esports.application.model.readmodel.LeagueReadModel;
import com.example.lolserver.esports.application.model.readmodel.PersonCareerReadModel;
import com.example.lolserver.esports.application.model.readmodel.PersonProfileReadModel;
import com.example.lolserver.esports.application.model.readmodel.PersonSummaryReadModel;
import com.example.lolserver.esports.application.model.readmodel.SeasonReadModel;
import com.example.lolserver.esports.application.model.readmodel.SeasonRosterReadModel;
import com.example.lolserver.esports.application.model.readmodel.StoveContractReadModel;
import com.example.lolserver.esports.application.model.readmodel.StoveFreeAgentReadModel;
import com.example.lolserver.esports.application.model.readmodel.StoveLeagueReadModel;
import com.example.lolserver.esports.application.model.readmodel.StoveMoveReadModel;
import com.example.lolserver.esports.application.model.readmodel.StoveRetirementReadModel;
import com.example.lolserver.esports.application.model.readmodel.StoveWindowReadModel;
import com.example.lolserver.esports.application.model.readmodel.TeamDetailReadModel;
import com.example.lolserver.esports.application.model.readmodel.TeamMemberReadModel;
import com.example.lolserver.esports.application.model.readmodel.TeamReadModel;
import com.example.lolserver.esports.application.model.readmodel.TeamRosterReadModel;
import com.example.lolserver.esports.application.port.in.EsportsQueryUseCase;
import com.example.lolserver.esports.application.port.out.EsportsQueryPort;
import com.example.lolserver.esports.application.port.out.LeaguePersistencePort;
import com.example.lolserver.esports.application.port.out.TeamPersistencePort;
import com.example.lolserver.esports.domain.vo.StoveMoveType;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.time.LocalDate;
import java.util.LinkedHashSet;
import java.util.List;
import java.util.Optional;
import java.util.Set;

@Service
@RequiredArgsConstructor
@Transactional(readOnly = true)
public class EsportsQueryService implements EsportsQueryUseCase {

    private final EsportsQueryPort esportsQueryPort;
    private final LeaguePersistencePort leaguePersistencePort;
    private final TeamPersistencePort teamPersistencePort;

    @Override
    public List<LeagueReadModel> getLeagues() {
        return esportsQueryPort.findLeagues();
    }

    @Override
    public List<SeasonReadModel> getSeasons(String leagueId) {
        if (!leaguePersistencePort.existsLeague(leagueId)) {
            throw new CoreException(ErrorType.ESPORTS_LEAGUE_NOT_FOUND);
        }
        return esportsQueryPort.findSeasons(leagueId);
    }

    @Override
    public List<TeamReadModel> getTeams(String leagueId, boolean includeDisbanded) {
        return esportsQueryPort.findTeams(leagueId, includeDisbanded);
    }

    @Override
    public TeamDetailReadModel getTeamDetail(String teamId) {
        return esportsQueryPort.findTeamDetail(teamId)
                .orElseThrow(() -> new CoreException(ErrorType.ESPORTS_TEAM_NOT_FOUND));
    }

    @Override
    public TeamRosterReadModel getCurrentRoster(String teamId) {
        validateTeam(teamId);
        return esportsQueryPort.findCurrentRoster(teamId);
    }

    @Override
    public List<TeamMemberReadModel> getTeamMembers(String teamId) {
        validateTeam(teamId);
        return esportsQueryPort.findTeamMembers(teamId);
    }

    @Override
    public List<SeasonRosterReadModel> getSeasonRoster(String seasonId, String teamId) {
        if (!leaguePersistencePort.existsSeason(seasonId)) {
            throw new CoreException(ErrorType.ESPORTS_SEASON_NOT_FOUND);
        }
        return esportsQueryPort.findSeasonRoster(seasonId, teamId);
    }

    @Override
    public PageResult<PersonSummaryReadModel> searchPersons(PersonSearchCommand command) {
        return esportsQueryPort.searchPersons(command);
    }

    @Override
    public PersonProfileReadModel getPersonProfile(String personId) {
        return esportsQueryPort.findPersonProfile(personId)
                .orElseThrow(() -> new CoreException(ErrorType.PERSON_NOT_FOUND));
    }

    @Override
    public PersonCareerReadModel getPersonCareer(String personId) {
        return esportsQueryPort.findPersonCareer(personId)
                .orElseThrow(() -> new CoreException(ErrorType.PERSON_NOT_FOUND));
    }

    @Override
    public PersonSummaryReadModel getPersonByPuuid(String puuid) {
        return esportsQueryPort.findPersonByPuuid(puuid)
                .orElseThrow(() -> new CoreException(ErrorType.PERSON_NOT_FOUND));
    }

    @Override
    public StoveLeagueReadModel getStoveLeague(String leagueId) {
        if (!leaguePersistencePort.existsLeague(leagueId)) {
            throw new CoreException(ErrorType.ESPORTS_LEAGUE_NOT_FOUND);
        }
        Optional<StoveWindowReadModel> window = esportsQueryPort.findStoveWindow(leagueId);
        if (window.isEmpty()) {
            return new StoveLeagueReadModel(leagueId, null, null, List.of(), List.of(), List.of(), List.of());
        }
        LocalDate from = window.get().from();
        LocalDate to = window.get().to();
        List<StoveMoveReadModel> moves = esportsQueryPort.findStoveContracts(leagueId, from, to).stream()
                .map(contract -> toMove(contract, from))
                .toList();
        List<StoveFreeAgentReadModel> freeAgents = esportsQueryPort.findStoveFreeAgents(leagueId, from);
        List<StoveRetirementReadModel> retirements = esportsQueryPort.findStoveRetirements(leagueId, from, to);

        Set<String> teamIds = new LinkedHashSet<>();
        moves.forEach(move -> {
            teamIds.add(move.toTeamId());
            if (move.fromTeamId() != null) {
                teamIds.add(move.fromTeamId());
            }
        });
        freeAgents.forEach(agent -> teamIds.add(agent.lastTeamId()));
        retirements.forEach(retirement -> teamIds.add(retirement.lastTeamId()));
        return new StoveLeagueReadModel(leagueId, from, to, moves, freeAgents, retirements,
                esportsQueryPort.findTeamsByIds(teamIds));
    }

    /**
     * 직전 계약이 스토브리그 기간 전에 이미 끝났으면(오래 쉬다 돌아온 사람) 직전 소속으로 보지 않는다 — 영입.
     * 기간 시작 전날에 끝난 계약까지는 이번 오프시즌의 직전 소속이다.
     */
    private static StoveMoveReadModel toMove(StoveContractReadModel contract, LocalDate from) {
        boolean recent = contract.fromTeamId() != null
                && (contract.fromLastDay() == null || !contract.fromLastDay().isBefore(from.minusDays(1)));
        String fromTeamId = recent ? contract.fromTeamId() : null;
        StoveMoveType type = StoveMoveType.classify(fromTeamId, recent ? contract.fromOrganizationId() : null,
                recent && contract.fromIsChild(), contract.toTeamId(), contract.toOrganizationId(),
                contract.toIsChild());
        return new StoveMoveReadModel(contract.personId(), contract.nickName(), contract.imageUrl(), contract.role(),
                contract.position(), type, contract.startDate(), fromTeamId, recent ? contract.fromRole() : null,
                contract.toTeamId(), contract.lastDay());
    }

    private void validateTeam(String teamId) {
        if (!teamPersistencePort.exists(teamId)) {
            throw new CoreException(ErrorType.ESPORTS_TEAM_NOT_FOUND);
        }
    }
}
