package com.example.lolserver.esports.application.model.readmodel;

import com.example.lolserver.esports.domain.vo.Position;
import com.example.lolserver.esports.domain.vo.Role;
import com.example.lolserver.esports.domain.vo.StoveMoveType;

import java.time.LocalDate;

/** 스토브리그 이동 한 건. date 는 새 계약 시작일(발표일), lastDay 는 새 계약의 마지막 날(null = 미공개). */
public record StoveMoveReadModel(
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
}
