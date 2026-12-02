package com.example.lolserver.esports.application.command;

import com.example.lolserver.esports.domain.vo.PersonStatus;
import com.example.lolserver.esports.domain.vo.Role;

import java.time.LocalDate;

/**
 * 인물 검색. page 는 0부터. q 가 있으면 전체에서 활동명·실명 부분 일치.
 * q 가 없으면 계약·사건 이력이 있는 인물만 나온다 — 이력 없는 인물(유튜버 등)이 공개 목록에 FA 로 보이면 안 된다.
 * includeWithoutHistory 는 관리자 목록용으로, q 가 없어도 이력 없는 인물까지 넣는다.
 */
public record PersonSearchCommand(
        String q,
        PersonStatus status,
        Role role,
        String teamId,
        LocalDate contractEndingBy,
        boolean includeWithoutHistory,
        int page,
        int size
) {
}
