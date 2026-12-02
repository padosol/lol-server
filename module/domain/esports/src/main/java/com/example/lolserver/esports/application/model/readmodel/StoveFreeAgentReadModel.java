package com.example.lolserver.esports.application.model.readmodel;

import com.example.lolserver.esports.domain.vo.EndReason;
import com.example.lolserver.esports.domain.vo.Position;
import com.example.lolserver.esports.domain.vo.Role;

import java.time.LocalDate;

/** 스토브리그 기간에 계약이 끝났고 아직 새 계약이 없는 사람. endReason 은 EXPIRED(만료)·RELEASED(해지) 등. */
public record StoveFreeAgentReadModel(
        String personId,
        String nickName,
        String imageUrl,
        Role role,
        Position position,
        String lastTeamId,
        LocalDate lastDay,
        EndReason endReason
) {
}
