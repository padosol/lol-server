package com.example.lolserver.esports.application.model.readmodel;

import java.time.LocalDate;

/** 스토브리그 기간 — 가장 최근에 끝난 시즌의 다음 날부터 다음 시즌 시작 전날까지. 다음 시즌이 없으면 to 는 null. */
public record StoveWindowReadModel(LocalDate from, LocalDate to) {
}
