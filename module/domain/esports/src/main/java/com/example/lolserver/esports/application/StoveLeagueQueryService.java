package com.example.lolserver.esports.application;

import com.example.lolserver.common.error.CoreException;
import com.example.lolserver.common.error.ErrorType;
import com.example.lolserver.esports.application.model.readmodel.StoveContractReadModel;
import com.example.lolserver.esports.application.model.readmodel.StoveFreeAgentReadModel;
import com.example.lolserver.esports.application.model.readmodel.StoveLeagueReadModel;
import com.example.lolserver.esports.application.model.readmodel.StoveMoveReadModel;
import com.example.lolserver.esports.application.model.readmodel.StoveRetirementReadModel;
import com.example.lolserver.esports.application.model.readmodel.StoveWindowReadModel;
import com.example.lolserver.esports.application.port.in.StoveLeagueQueryUseCase;
import com.example.lolserver.esports.application.port.out.EsportsQueryPort;
import com.example.lolserver.esports.application.port.out.LeaguePersistencePort;
import com.example.lolserver.esports.domain.vo.StoveMoveType;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.time.LocalDate;
import java.util.LinkedHashSet;
import java.util.List;
import java.util.Optional;
import java.util.Set;

/** 스토브리그 — 가장 최근에 끝난 시즌 뒤의 이동·FA·은퇴. 이동 유형은 직전·새 소속을 비교해 정한다. */
@Service
@RequiredArgsConstructor
@Transactional(readOnly = true)
public class StoveLeagueQueryService implements StoveLeagueQueryUseCase {

    private final EsportsQueryPort esportsQueryPort;
    private final LeaguePersistencePort leaguePersistencePort;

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
}
