package com.example.lolserver.esports.domain.vo;

/**
 * 스토브리그 이동 유형. 계약 종류(contract_type)가 아니라 직전 소속과 새 소속을 비교해 정한다 —
 * 만료 뒤 같은 팀과 다시 맺은 계약은 SIGN 으로 저장되지만 화면에는 재계약이다.
 */
public enum StoveMoveType {
    /** 같은 팀과 다시 계약 (역할이 바뀌어도) */
    RENEWAL,
    /** 다른 조직으로 */
    TRANSFER,
    /** 직전 소속 없이 (오래 쉬었거나 리그 밖에서) */
    JOIN,
    /** 같은 조직의 2군 → 1군 */
    CALL_UP,
    /** 같은 조직의 1군 → 2군 */
    SEND_DOWN;

    /**
     * @param fromTeamId 직전 계약 팀. 스토브리그 기간 전에 오래전 끝난 계약이면 null 로 넘긴다.
     * @param fromIsChild 직전 팀이 2군(상위 팀이 있는 팀)인가
     */
    public static StoveMoveType classify(String fromTeamId, String fromOrganizationId, boolean fromIsChild,
                                         String toTeamId, String toOrganizationId, boolean toIsChild) {
        if (fromTeamId == null) {
            return JOIN;
        }
        if (fromTeamId.equals(toTeamId)) {
            return RENEWAL;
        }
        if (fromOrganizationId.equals(toOrganizationId)) {
            if (fromIsChild && !toIsChild) {
                return CALL_UP;
            }
            if (!fromIsChild && toIsChild) {
                return SEND_DOWN;
            }
            return RENEWAL;
        }
        return TRANSFER;
    }
}
