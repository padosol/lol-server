package com.example.lolserver.esports.adapter.out.persistence.query;

import com.example.lolserver.esports.application.model.readmodel.CareerEventReadModel;
import com.example.lolserver.esports.application.model.readmodel.ContractReadModel;
import com.example.lolserver.esports.application.model.readmodel.LeagueReadModel;
import com.example.lolserver.esports.application.model.readmodel.LoanedOutReadModel;
import com.example.lolserver.esports.application.model.readmodel.PersonStatusReadModel;
import com.example.lolserver.esports.application.model.readmodel.PersonSummaryReadModel;
import com.example.lolserver.esports.application.model.readmodel.RosterEntryReadModel;
import com.example.lolserver.esports.application.model.readmodel.RosterIssueReadModel;
import com.example.lolserver.esports.application.model.readmodel.SeasonReadModel;
import com.example.lolserver.esports.application.model.readmodel.SeasonRosterReadModel;
import com.example.lolserver.esports.application.model.readmodel.StoveContractReadModel;
import com.example.lolserver.esports.application.model.readmodel.StoveFreeAgentReadModel;
import com.example.lolserver.esports.application.model.readmodel.StoveRetirementReadModel;
import com.example.lolserver.esports.application.model.readmodel.SummonerLinkReadModel;
import com.example.lolserver.esports.application.model.readmodel.TeamNameReadModel;
import com.example.lolserver.esports.application.model.readmodel.TeamReadModel;
import com.example.lolserver.esports.application.model.readmodel.TenureReadModel;
import com.example.lolserver.esports.domain.vo.CareerEventType;
import com.example.lolserver.esports.domain.vo.ContractStatus;
import com.example.lolserver.esports.domain.vo.ContractType;
import com.example.lolserver.esports.domain.vo.EndReason;
import com.example.lolserver.esports.domain.vo.HiatusReason;
import com.example.lolserver.esports.domain.vo.PersonStatus;
import com.example.lolserver.esports.domain.vo.Position;
import com.example.lolserver.esports.domain.vo.Role;
import org.springframework.jdbc.core.RowMapper;

import java.sql.Array;
import java.sql.Date;
import java.sql.ResultSet;
import java.sql.SQLException;
import java.time.LocalDate;
import java.util.Arrays;
import java.util.List;

/** 뷰 행 → ReadModel. enum 은 이름 문자열, DATE 는 {@link LocalDate}, 배열은 {@link List}. */
final class EsportsRowMappers {

    private static final String IMAGE_URL = "image_url";
    private static final String DARK_IMAGE_URL = "dark_image_url";
    private static final String START_DATE = "start_date";
    private static final String TEAM_ID = "team_id";
    private static final String TEAM_CODE = "team_code";
    private static final String PERSON_ID = "person_id";
    private static final String NICK_NAME = "nick_name";
    private static final String POSITION = "position";
    private static final String CONTRACT_TYPE = "contract_type";
    private static final String LAST_DAY = "last_day";
    private static final String END_REASON = "end_reason";

    private EsportsRowMappers() {
    }

    static final RowMapper<LeagueReadModel> LEAGUE = (rs, n) -> new LeagueReadModel(
            rs.getString("league_id"), rs.getString("name"), rs.getString("name_acronym"), rs.getString("region"),
            rs.getBoolean("international"), rs.getString(IMAGE_URL), rs.getString(DARK_IMAGE_URL),
            rs.getInt("sort_order"), rs.getBoolean("active"));

    static final RowMapper<SeasonReadModel> SEASON = (rs, n) -> new SeasonReadModel(
            rs.getString("season_id"), rs.getString("league_id"), rs.getString("name"), rs.getString("name_acronym"),
            (Integer) rs.getObject("year"), date(rs, START_DATE), date(rs, "end_date"), rs.getInt("sort_order"));

    static final RowMapper<TeamReadModel> TEAM = (rs, n) -> new TeamReadModel(
            rs.getString(TEAM_ID), rs.getString(TEAM_CODE), rs.getString("name"), rs.getString("name_eng"),
            rs.getString(IMAGE_URL), rs.getString(DARK_IMAGE_URL), rs.getString("home_league_id"),
            rs.getString("parent_team_id"), date(rs, "founded_at"), date(rs, "disbanded_at"),
            date(rs, "name_since"));

    static final RowMapper<TeamNameReadModel> TEAM_NAME = (rs, n) -> new TeamNameReadModel(
            rs.getLong("history_id"), rs.getString(TEAM_CODE), rs.getString("name"), rs.getString("name_eng"),
            rs.getString(IMAGE_URL), rs.getString(DARK_IMAGE_URL), date(rs, "valid_from"),
            date(rs, "valid_to"));

    static final RowMapper<RosterEntryReadModel> ROSTER_ENTRY = (rs, n) -> new RosterEntryReadModel(
            rs.getString(PERSON_ID), rs.getString(NICK_NAME), rs.getString(IMAGE_URL),
            rs.getString("nationality"), enumOf(Role.class, rs.getString("role")),
            enumOf(Position.class, rs.getString(POSITION)),
            enumOf(ContractType.class, rs.getString(CONTRACT_TYPE)), date(rs, START_DATE),
            date(rs, LAST_DAY), rs.getBoolean("on_loan"), rs.getString("loan_from_team_id"),
            rs.getBoolean("inactive"), enumOf(HiatusReason.class, rs.getString("inactive_reason")));

    static final RowMapper<LoanedOutReadModel> LOANED_OUT = (rs, n) -> new LoanedOutReadModel(
            rs.getString(PERSON_ID), rs.getString(NICK_NAME), enumOf(Position.class, rs.getString(POSITION)),
            rs.getString("loan_team_id"), date(rs, "loan_last_day"));

    static final RowMapper<TenureReadModel> TENURE = (rs, n) -> readTenure(rs);

    static final RowMapper<SeasonRosterReadModel> SEASON_ROSTER = (rs, n) -> new SeasonRosterReadModel(
            rs.getString("season_id"), rs.getString(TEAM_ID), rs.getString("team_code_at_season"),
            rs.getString("team_name_at_season"), rs.getString(PERSON_ID), rs.getString(NICK_NAME),
            enumOf(Role.class, rs.getString("role")), enumOf(Position.class, rs.getString(POSITION)),
            enumOf(ContractType.class, rs.getString(CONTRACT_TYPE)), date(rs, START_DATE),
            date(rs, LAST_DAY));

    static final RowMapper<PersonStatusReadModel> STATUS = (rs, n) -> readStatus(rs);

    static final RowMapper<PersonSummaryReadModel> PERSON_SUMMARY = (rs, n) -> new PersonSummaryReadModel(
            rs.getString(PERSON_ID), rs.getString(NICK_NAME), rs.getString("real_name"),
            rs.getString("nationality"), rs.getString(IMAGE_URL), rs.getString(TEAM_CODE), readStatus(rs));

    static final RowMapper<SummonerLinkReadModel> SUMMONER = (rs, n) -> new SummonerLinkReadModel(
            rs.getString("puuid"), rs.getBoolean("is_main"), rs.getBoolean("visible"), rs.getString("note"));

    static final RowMapper<ContractReadModel> CONTRACT = (rs, n) -> new ContractReadModel(
            rs.getLong("contract_id"), rs.getString(TEAM_ID), rs.getString(TEAM_CODE),
            enumOf(Role.class, rs.getString("role")), enumOf(Position.class, rs.getString(POSITION)),
            enumOf(ContractType.class, rs.getString(CONTRACT_TYPE)), date(rs, START_DATE),
            date(rs, "end_date"), date(rs, "actual_end_date"), date(rs, LAST_DAY),
            enumOf(ContractStatus.class, rs.getString("status")),
            enumOf(EndReason.class, rs.getString(END_REASON)), rs.getString("note"));

    static final RowMapper<CareerEventReadModel> CAREER_EVENT = (rs, n) -> new CareerEventReadModel(
            rs.getLong("event_id"), enumOf(CareerEventType.class, rs.getString("event_type")),
            date(rs, "event_date"), rs.getString(TEAM_ID), enumOf(HiatusReason.class, rs.getString("reason")),
            rs.getString("note"), rs.getString("source_url"));

    static final RowMapper<RosterIssueReadModel> ROSTER_ISSUE = (rs, n) -> new RosterIssueReadModel(
            rs.getString("problem"), rs.getString(PERSON_ID), (Long) rs.getObject("contract_id"),
            rs.getString(TEAM_ID), date(rs, "at_date"));

    static TenureReadModel readTenure(ResultSet rs) throws SQLException {
        return new TenureReadModel(
                rs.getString(PERSON_ID), rs.getString(NICK_NAME), rs.getString("organization_id"),
                rs.getBoolean("as_player"), date(rs, START_DATE), date(rs, LAST_DAY),
                enumOf(EndReason.class, rs.getString(END_REASON)), rs.getInt("contract_count"),
                rs.getInt("renewal_count"), rs.getBoolean("loan"),
                strings(rs, "roles").stream().map(Role::valueOf).toList(), strings(rs, "team_ids"));
    }

    /** {@code STATUS_COLUMNS} 로 읽은 상태. 상태 뷰에 없는 인물(이력 없음)이면 null. */
    static PersonStatusReadModel readStatus(ResultSet rs) throws SQLException {
        String status = rs.getString("status");
        if (status == null) {
            return null;
        }
        return new PersonStatusReadModel(
                PersonStatus.valueOf(status), rs.getString("st_team_id"), rs.getString("contract_team_id"),
                enumOf(Role.class, rs.getString("st_role")), enumOf(Position.class, rs.getString("st_position")),
                date(rs, "contract_last_day"), rs.getBoolean("inactive"),
                enumOf(HiatusReason.class, rs.getString("inactive_reason")), rs.getBoolean("retired_as_player"),
                rs.getString("next_team_id"), date(rs, "next_start_date"), rs.getString("rights_team_id"),
                date(rs, "rights_until"));
    }

    static final RowMapper<StoveContractReadModel> STOVE_CONTRACT = (rs, n) -> new StoveContractReadModel(
            rs.getString(PERSON_ID), rs.getString(NICK_NAME), rs.getString(IMAGE_URL),
            enumOf(Role.class, rs.getString("role")), enumOf(Position.class, rs.getString(POSITION)),
            enumOf(ContractType.class, rs.getString(CONTRACT_TYPE)), date(rs, START_DATE), date(rs, LAST_DAY),
            rs.getString("to_team_id"), rs.getString("to_organization_id"), rs.getBoolean("to_is_child"),
            rs.getString("from_team_id"), rs.getString("from_organization_id"), rs.getBoolean("from_is_child"),
            enumOf(Role.class, rs.getString("from_role")), date(rs, "from_last_day"));

    static final RowMapper<StoveFreeAgentReadModel> STOVE_FREE_AGENT = (rs, n) -> new StoveFreeAgentReadModel(
            rs.getString(PERSON_ID), rs.getString(NICK_NAME), rs.getString(IMAGE_URL),
            enumOf(Role.class, rs.getString("role")), enumOf(Position.class, rs.getString(POSITION)),
            rs.getString(TEAM_ID), date(rs, LAST_DAY), enumOf(EndReason.class, rs.getString(END_REASON)));

    static final RowMapper<StoveRetirementReadModel> STOVE_RETIREMENT = (rs, n) -> new StoveRetirementReadModel(
            rs.getString(PERSON_ID), rs.getString(NICK_NAME), rs.getString(IMAGE_URL),
            date(rs, "event_date"), rs.getString("last_team_id"));

    static LocalDate date(ResultSet rs, String column) throws SQLException {
        Date value = rs.getDate(column);
        return value != null ? value.toLocalDate() : null;
    }

    static <E extends Enum<E>> E enumOf(Class<E> type, String value) {
        return value != null ? Enum.valueOf(type, value) : null;
    }

    private static List<String> strings(ResultSet rs, String column) throws SQLException {
        Array array = rs.getArray(column);
        if (array == null) {
            return List.of();
        }
        return Arrays.stream((Object[]) array.getArray()).map(String::valueOf).toList();
    }
}
