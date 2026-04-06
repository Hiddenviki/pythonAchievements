"""Stats service"""

from __future__ import annotations

from sqlalchemy.ext.asyncio import AsyncSession

from app.repositories.statsRepository import StatsRepository
from app.schemas import StatsOut, UserRef, UserWithCount, UserWithPoints, UsersPairDiff


class StatsService:

    def __init__(self, repo: StatsRepository | None = None) -> None:
        self._repo = repo or StatsRepository()

    async def get_stats(self, session: AsyncSession) -> StatsOut:
        max_ach = await self._repo.max_achievements_user(session)
        max_pts = await self._repo.max_points_user(session)
        max_diff = await self._repo.points_diff_max_pair(session)
        min_diff = await self._repo.points_diff_min_nonzero_pair(session)
        streak = await self._repo.users_streak_7_days(session)

        return StatsOut(
            max_achievements_user=(
                UserWithCount(**max_ach) if max_ach is not None else None
            ),
            max_points_user=UserWithPoints(**max_pts) if max_pts is not None else None,
            max_points_diff_users=_map_pair(max_diff) if max_diff is not None else None,
            min_points_diff_users=_map_pair(min_diff) if min_diff is not None else None,
            users_streak_7_days=[UserRef(**u) for u in streak],
        )


def _map_pair(row: dict) -> UsersPairDiff:
    return UsersPairDiff(
        user_a=UserWithPoints(id=row["a_id"], username=row["a_username"], points_sum=row["a_points_sum"]),
        user_b=UserWithPoints(id=row["b_id"], username=row["b_username"], points_sum=row["b_points_sum"]),
        points_diff=row["points_diff"],
    )

