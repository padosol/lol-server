package com.example.lolserver.esports.application.port.out;

import com.example.lolserver.common.support.PageResult;
import com.example.lolserver.esports.application.command.PersonSearchCommand;
import com.example.lolserver.esports.application.model.readmodel.ContractReadModel;
import com.example.lolserver.esports.application.model.readmodel.LeagueReadModel;
import com.example.lolserver.esports.application.model.readmodel.PersonCareerReadModel;
import com.example.lolserver.esports.application.model.readmodel.PersonProfileReadModel;
import com.example.lolserver.esports.application.model.readmodel.PersonStatusReadModel;
import com.example.lolserver.esports.application.model.readmodel.PersonSummaryReadModel;
import com.example.lolserver.esports.application.model.readmodel.RosterIssueReadModel;
import com.example.lolserver.esports.application.model.readmodel.SeasonReadModel;
import com.example.lolserver.esports.application.model.readmodel.SeasonRosterReadModel;
import com.example.lolserver.esports.application.model.readmodel.StoveContractReadModel;
import com.example.lolserver.esports.application.model.readmodel.StoveFreeAgentReadModel;
import com.example.lolserver.esports.application.model.readmodel.StoveRetirementReadModel;
import com.example.lolserver.esports.application.model.readmodel.StoveWindowReadModel;
import com.example.lolserver.esports.application.model.readmodel.TeamDetailReadModel;
import com.example.lolserver.esports.application.model.readmodel.TeamMemberReadModel;
import com.example.lolserver.esports.application.model.readmodel.TeamReadModel;
import com.example.lolserver.esports.application.model.readmodel.TeamRosterReadModel;

import java.time.LocalDate;
import java.util.Collection;
import java.util.List;
import java.util.Optional;

/** 로스터 조회. V5 유도 뷰를 그대로 읽는다 (만료·재계약 유도, 소속 기간 묶기, 임대 표시를 다시 계산하지 않는다). */
public interface EsportsQueryPort {

    List<LeagueReadModel> findLeagues();

    List<SeasonReadModel> findSeasons(String leagueId);

    List<TeamReadModel> findTeams(String leagueId, boolean includeDisbanded);

    Optional<TeamDetailReadModel> findTeamDetail(String teamId);

    TeamRosterReadModel findCurrentRoster(String teamId);

    List<TeamMemberReadModel> findTeamMembers(String teamId);

    List<SeasonRosterReadModel> findSeasonRoster(String seasonId, String teamId);

    PageResult<PersonSummaryReadModel> searchPersons(PersonSearchCommand command);

    Optional<PersonProfileReadModel> findPersonProfile(String personId);

    Optional<PersonCareerReadModel> findPersonCareer(String personId);

    /** 공개(visible) 연결만. 이력 없는 인물도 돌려주되 status 는 null. */
    Optional<PersonSummaryReadModel> findPersonByPuuid(String puuid);

    Optional<PersonStatusReadModel> findPersonStatus(String personId);

    List<ContractReadModel> findContracts(String personId);

    List<ContractReadModel> findContractsByIds(Collection<Long> contractIds);

    List<RosterIssueReadModel> findRosterIssues();

    /** 리그의 가장 최근에 끝난 시즌 다음 날 ~ 다음 시즌 시작 전날. 끝난 시즌이 없으면 empty. */
    Optional<StoveWindowReadModel> findStoveWindow(String leagueId);

    /** 기간에 시작한 계약(임대 제외) 중 새 팀이나 직전 팀이 리그 팀인 것. 시작일 내림차순. to 가 null 이면 끝이 없다. */
    List<StoveContractReadModel> findStoveContracts(String leagueId, LocalDate from, LocalDate to);

    /** 리그 팀 계약이 from 전날 이후에 끝났고 그 뒤 계약이 없는 사람. 은퇴한 사람은 뺀다. */
    List<StoveFreeAgentReadModel> findStoveFreeAgents(String leagueId, LocalDate from);

    /** 기간의 은퇴 중 직전 계약 팀이 리그 팀인 것. */
    List<StoveRetirementReadModel> findStoveRetirements(String leagueId, LocalDate from, LocalDate to);

    List<TeamReadModel> findTeamsByIds(Collection<String> teamIds);
}
