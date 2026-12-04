package com.example.lolserver.esports.domain.vo;

import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;

import static org.assertj.core.api.Assertions.assertThat;

class StoveMoveTypeTest {

    @DisplayName("직전 소속이 없으면 영입")
    @Test
    void classify_직전소속이_없으면_JOIN() {
        assertThat(StoveMoveType.classify(null, null, false, "t1", "t1", false)).isEqualTo(StoveMoveType.JOIN);
    }

    @DisplayName("같은 팀이면 재계약 (역할이 바뀌어도)")
    @Test
    void classify_같은팀이면_RENEWAL() {
        assertThat(StoveMoveType.classify("t1", "t1", false, "t1", "t1", false)).isEqualTo(StoveMoveType.RENEWAL);
    }

    @DisplayName("같은 조직의 2군에서 1군으로 오면 콜업, 반대면 샌드다운")
    @Test
    void classify_같은조직_2군과_1군_사이() {
        assertThat(StoveMoveType.classify("t1-a", "t1", true, "t1", "t1", false)).isEqualTo(StoveMoveType.CALL_UP);
        assertThat(StoveMoveType.classify("t1", "t1", false, "t1-a", "t1", true)).isEqualTo(StoveMoveType.SEND_DOWN);
    }

    @DisplayName("다른 조직으로 가면 이적 — 다른 조직의 2군으로 가도 이적")
    @Test
    void classify_다른조직이면_TRANSFER() {
        assertThat(StoveMoveType.classify("kt", "kt", false, "dk", "dk", false)).isEqualTo(StoveMoveType.TRANSFER);
        assertThat(StoveMoveType.classify("kt", "kt", false, "ns-c", "ns", true)).isEqualTo(StoveMoveType.TRANSFER);
    }
}
