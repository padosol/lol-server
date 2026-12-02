package com.example.lolserver.esports.domain;

import com.example.lolserver.esports.domain.vo.Position;
import com.example.lolserver.esports.domain.vo.Role;

import java.time.LocalDate;

/**
 * 새 계약의 조건 — 역할·포지션과 기간 [startDate, endDate]. {@code endDate} 가 null 이면 만료일 미공개.
 * 규칙(선수만 포지션, 기간 순서)은 {@link Contract#open} 이 검사한다.
 */
public record ContractTerms(Role role, Position position, LocalDate startDate, LocalDate endDate) {
}
