package com.example.lolserver.esports.application.port.in;

import com.example.lolserver.esports.application.model.readmodel.StoveLeagueReadModel;

public interface StoveLeagueQueryUseCase {

    /** 리그의 스토브리그 — 가장 최근에 끝난 시즌 뒤의 이동·FA·은퇴. 없는 리그면 404. */
    StoveLeagueReadModel getStoveLeague(String leagueId);
}
