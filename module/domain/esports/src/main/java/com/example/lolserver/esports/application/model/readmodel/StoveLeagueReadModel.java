package com.example.lolserver.esports.application.model.readmodel;

import java.time.LocalDate;
import java.util.List;

/**
 * 리그의 스토브리그 — 이동(최신순), FA, 은퇴, 그리고 목록에 나오는 팀.
 * 끝난 시즌이 없으면 from·to 는 null 이고 목록은 비어 있다.
 */
public record StoveLeagueReadModel(
        String leagueId,
        LocalDate from,
        LocalDate to,
        List<StoveMoveReadModel> moves,
        List<StoveFreeAgentReadModel> freeAgents,
        List<StoveRetirementReadModel> retirements,
        List<TeamReadModel> teams
) {
}
