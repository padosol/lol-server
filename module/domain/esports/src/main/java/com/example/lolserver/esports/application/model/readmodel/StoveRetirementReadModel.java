package com.example.lolserver.esports.application.model.readmodel;

import java.time.LocalDate;

/** 스토브리그 기간의 은퇴. lastTeamId 는 은퇴 직전 계약 팀. */
public record StoveRetirementReadModel(
        String personId,
        String nickName,
        String imageUrl,
        LocalDate date,
        String lastTeamId
) {
}
