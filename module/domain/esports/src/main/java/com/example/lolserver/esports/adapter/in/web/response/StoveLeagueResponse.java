package com.example.lolserver.esports.adapter.in.web.response;

import com.example.lolserver.esports.application.model.readmodel.StoveFreeAgentReadModel;
import com.example.lolserver.esports.application.model.readmodel.StoveLeagueReadModel;
import com.example.lolserver.esports.application.model.readmodel.StoveMoveReadModel;
import com.example.lolserver.esports.application.model.readmodel.StoveRetirementReadModel;
import com.example.lolserver.esports.domain.vo.EndReason;
import com.example.lolserver.esports.domain.vo.Position;
import com.example.lolserver.esports.domain.vo.Role;
import com.example.lolserver.esports.domain.vo.StoveMoveType;

import java.time.LocalDate;
import java.util.List;

/** 스토브리그. 이동·FA·은퇴는 팀을 ID 로만 가리키고, 팀 정보는 teams 에 한 번씩 담는다. */
public record StoveLeagueResponse(
        String leagueId,
        LocalDate from,
        LocalDate to,
        List<Move> moves,
        List<FreeAgent> freeAgents,
        List<Retirement> retirements,
        List<TeamResponse> teams
) {
    public static StoveLeagueResponse from(StoveLeagueReadModel model) {
        return new StoveLeagueResponse(
                model.leagueId(),
                model.from(),
                model.to(),
                model.moves().stream().map(Move::from).toList(),
                model.freeAgents().stream().map(FreeAgent::from).toList(),
                model.retirements().stream().map(Retirement::from).toList(),
                model.teams().stream().map(TeamResponse::from).toList());
    }

    /** date = 새 계약 시작일(발표일), lastDay = 새 계약 마지막 날(null = 미공개). fromTeamId 가 null 이면 영입. */
    public record Move(
            String personId,
            String nickName,
            String imageUrl,
            Role role,
            Position position,
            StoveMoveType type,
            LocalDate date,
            String fromTeamId,
            Role fromRole,
            String toTeamId,
            LocalDate lastDay
    ) {
        static Move from(StoveMoveReadModel model) {
            return new Move(model.personId(), model.nickName(), model.imageUrl(), model.role(), model.position(),
                    model.type(), model.date(), model.fromTeamId(), model.fromRole(), model.toTeamId(),
                    model.lastDay());
        }
    }

    public record FreeAgent(
            String personId,
            String nickName,
            String imageUrl,
            Role role,
            Position position,
            String lastTeamId,
            LocalDate lastDay,
            EndReason endReason
    ) {
        static FreeAgent from(StoveFreeAgentReadModel model) {
            return new FreeAgent(model.personId(), model.nickName(), model.imageUrl(), model.role(),
                    model.position(), model.lastTeamId(), model.lastDay(), model.endReason());
        }
    }

    public record Retirement(
            String personId,
            String nickName,
            String imageUrl,
            LocalDate date,
            String lastTeamId
    ) {
        static Retirement from(StoveRetirementReadModel model) {
            return new Retirement(model.personId(), model.nickName(), model.imageUrl(), model.date(),
                    model.lastTeamId());
        }
    }
}
