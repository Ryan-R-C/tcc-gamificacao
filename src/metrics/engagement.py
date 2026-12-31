"""Engagement metrics: session depth, completion rates, feature adoption.

Future work, outside the tool (owner decision of 2026-12-31): these metrics need
usage logs, which the static HTML evaluation of docs/metodologia.md does not
collect. No CLI subcommand, analyzer, report or scorecard uses this module, and
it is not part of the thesis methodology.
"""

from typing import List, Dict, Optional
from dataclasses import dataclass
from datetime import datetime


@dataclass
class SessionEvent:
    """A single user session event."""

    user_id: str
    timestamp: datetime
    event_type: str  # 'page_view', 'click', 'module_start', 'module_complete', etc.
    page: Optional[str] = None
    duration_seconds: Optional[float] = None


@dataclass
class EngagementResult:
    """Computed engagement metrics."""

    total_users: int
    total_sessions: int
    avg_session_duration_minutes: float
    avg_pages_per_session: float
    avg_actions_per_session: float
    completion_rate: float  # modules completed / started
    return_visit_rate: float  # users with >1 session / total users
    feature_adoption_rate: float  # users using key features / total users
    time_on_task_minutes: float
    active_users_dau: int  # daily active users
    score: float  # 0-1 composite engagement score


class EngagementMetrics:
    """Calculates engagement metrics from session event data."""

    def __init__(self, events: List[SessionEvent]):
        self.events = events

    def _group_by_user(self) -> Dict[str, List[SessionEvent]]:
        """Group events by user_id."""
        groups: Dict[str, List[SessionEvent]] = {}
        for event in self.events:
            groups.setdefault(event.user_id, []).append(event)
        return groups

    def _group_by_session(self) -> Dict[str, List[SessionEvent]]:
        """Group events into daily sessions (one session per user per day)."""
        sessions: Dict[str, List[SessionEvent]] = {}
        for event in self.events:
            session_key = f"{event.user_id}:{event.timestamp.strftime('%Y%m%d')}"
            sessions.setdefault(session_key, []).append(event)
        return sessions

    def compute(self) -> EngagementResult:
        """Compute all engagement metrics."""
        users = self._group_by_user()
        sessions = self._group_by_session()

        total_users = len(users)
        total_sessions = len(sessions)

        if not total_users:
            return EngagementResult(0, 0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0, 0.0)

        # Session duration
        total_duration = 0.0
        duration_count = 0
        for session_events in sessions.values():
            session_events.sort(key=lambda e: e.timestamp)
            if len(session_events) >= 2:
                duration = (
                    session_events[-1].timestamp - session_events[0].timestamp
                ).total_seconds()
                total_duration += duration
                duration_count += 1
            elif len(session_events) == 1 and session_events[0].duration_seconds:
                total_duration += session_events[0].duration_seconds
                duration_count += 1

        avg_session_duration_minutes = (
            (total_duration / duration_count / 60.0) if duration_count > 0 else 0.0
        )

        # Pages per session
        pages_per_session_list = []
        for session_events in sessions.values():
            unique_pages = {e.page for e in session_events if e.page}
            pages_per_session_list.append(len(unique_pages))
        avg_pages_per_session = (
            sum(pages_per_session_list) / len(pages_per_session_list)
            if pages_per_session_list
            else 0.0
        )

        # Actions per session
        actions_per_session_list = [len(se) for se in sessions.values()]
        avg_actions_per_session = (
            sum(actions_per_session_list) / len(actions_per_session_list)
            if actions_per_session_list
            else 0.0
        )

        # Completion rate
        module_starts = sum(1 for e in self.events if e.event_type == "module_start")
        module_completes = sum(
            1 for e in self.events if e.event_type == "module_complete"
        )
        completion_rate = module_completes / module_starts if module_starts > 0 else 0.0

        # Return visit rate
        users_with_multiple_sessions = sum(
            1
            for u_events in users.values()
            if len(set(e.timestamp.strftime("%Y%m%d") for e in u_events)) > 1
        )
        return_visit_rate = (
            users_with_multiple_sessions / total_users if total_users > 0 else 0.0
        )

        # Feature adoption (users who performed any key action beyond page_view)
        key_actions = {
            "click",
            "module_start",
            "module_complete",
            "badge_earned",
            "level_up",
        }
        users_with_features = sum(
            1
            for u_events in users.values()
            if any(e.event_type in key_actions for e in u_events)
        )
        feature_adoption_rate = (
            users_with_features / total_users if total_users > 0 else 0.0
        )

        # Time on task
        total_task_time = sum(
            e.duration_seconds for e in self.events if e.duration_seconds
        )
        time_on_task_minutes = total_task_time / 60.0

        # DAU (distinct users with events today)
        today = datetime.now().strftime("%Y%m%d")
        dau = len(
            {e.user_id for e in self.events if e.timestamp.strftime("%Y%m%d") == today}
        )

        # Composite score (0-1)
        score = self._composite_score(
            avg_session_duration_minutes,
            avg_pages_per_session,
            avg_actions_per_session,
            completion_rate,
            return_visit_rate,
            feature_adoption_rate,
        )

        return EngagementResult(
            total_users=total_users,
            total_sessions=total_sessions,
            avg_session_duration_minutes=avg_session_duration_minutes,
            avg_pages_per_session=avg_pages_per_session,
            avg_actions_per_session=avg_actions_per_session,
            completion_rate=completion_rate,
            return_visit_rate=return_visit_rate,
            feature_adoption_rate=feature_adoption_rate,
            time_on_task_minutes=time_on_task_minutes,
            active_users_dau=dau,
            score=score,
        )

    def _composite_score(
        self,
        avg_duration: float,
        avg_pages: float,
        avg_actions: float,
        completion_rate: float,
        return_rate: float,
        feature_adoption: float,
    ) -> float:
        """Compute a weighted composite engagement score (0-1)."""
        # Normalize each component to 0-1
        duration_score = min(avg_duration / 30.0, 1.0)  # 30 min = perfect
        pages_score = min(avg_pages / 10.0, 1.0)  # 10 pages = perfect
        actions_score = min(avg_actions / 20.0, 1.0)  # 20 actions = perfect
        completion_score = completion_rate
        return_score = return_rate
        feature_score = feature_adoption

        weights = {
            "duration": 0.15,
            "pages": 0.10,
            "actions": 0.10,
            "completion": 0.25,
            "return": 0.20,
            "feature": 0.20,
        }

        score = (
            duration_score * weights["duration"]
            + pages_score * weights["pages"]
            + actions_score * weights["actions"]
            + completion_score * weights["completion"]
            + return_score * weights["return"]
            + feature_score * weights["feature"]
        )

        return round(score, 4)

    def to_dict(self) -> Dict:
        """Return metrics as a dictionary."""
        result = self.compute()
        return {
            "total_users": result.total_users,
            "total_sessions": result.total_sessions,
            "avg_session_duration_minutes": result.avg_session_duration_minutes,
            "avg_pages_per_session": round(result.avg_pages_per_session, 2),
            "avg_actions_per_session": round(result.avg_actions_per_session, 2),
            "completion_rate": round(result.completion_rate, 4),
            "return_visit_rate": round(result.return_visit_rate, 4),
            "feature_adoption_rate": round(result.feature_adoption_rate, 4),
            "time_on_task_minutes": round(result.time_on_task_minutes, 2),
            "active_users_dau": result.active_users_dau,
            "engagement_score": result.score,
        }
