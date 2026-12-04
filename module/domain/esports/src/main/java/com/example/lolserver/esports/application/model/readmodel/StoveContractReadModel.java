package com.example.lolserver.esports.application.model.readmodel;

import com.example.lolserver.esports.domain.vo.ContractType;
import com.example.lolserver.esports.domain.vo.Position;
import com.example.lolserver.esports.domain.vo.Role;

import java.time.LocalDate;

/**
 * 스토브리그 기간에 시작한 계약 한 건과 그 사람의 직전 계약(임대 제외). 이동 유형은 서비스가 정한다.
 * 직전 계약이 없으면 from* 은 null.
 */
public record StoveContractReadModel(
        String personId,
        String nickName,
        String imageUrl,
        Role role,
        Position position,
        ContractType contractType,
        LocalDate startDate,
        LocalDate lastDay,
        String toTeamId,
        String toOrganizationId,
        boolean toIsChild,
        String fromTeamId,
        String fromOrganizationId,
        boolean fromIsChild,
        Role fromRole,
        LocalDate fromLastDay
) {
}
