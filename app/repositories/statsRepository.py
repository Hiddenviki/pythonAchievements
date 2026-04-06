"""Statistics repository"""

from __future__ import annotations

from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession


class StatsRepository:

    async def max_achievements_user(self, session: AsyncSession) -> dict | None:
        stmt = text(
            """
            SELECT u.id, u.username, COUNT(ua.id)::int AS achievements_count
            FROM users u
            LEFT JOIN user_achievements ua ON ua.user_id = u.id
            GROUP BY u.id, u.username
            ORDER BY achievements_count DESC, u.id ASC
            LIMIT 1
            """
        )
        row = (await session.execute(stmt)).mappings().first()
        return dict(row) if row else None

    async def max_points_user(self, session: AsyncSession) -> dict | None:
        stmt = text(
            """
            WITH points AS (
              SELECT u.id, u.username, COALESCE(SUM(a.points), 0)::int AS points_sum
              FROM users u
              LEFT JOIN user_achievements ua ON ua.user_id = u.id
              LEFT JOIN achievements a ON a.id = ua.achievement_id
              GROUP BY u.id, u.username
            )
            SELECT * FROM points
            ORDER BY points_sum DESC, id ASC
            LIMIT 1
            """
        )
        row = (await session.execute(stmt)).mappings().first()
        return dict(row) if row else None

    """"пользователи с максимальной разностью очков достижений"""
    async def points_diff_max_pair(self, session: AsyncSession) -> dict | None:
        stmt = text(
            """
            WITH points AS (
              SELECT u.id, u.username, COALESCE(SUM(a.points), 0)::int AS points_sum
              FROM users u
              LEFT JOIN user_achievements ua ON ua.user_id = u.id
              LEFT JOIN achievements a ON a.id = ua.achievement_id
              GROUP BY u.id, u.username
            ),
            mn AS (
              SELECT * FROM points ORDER BY points_sum ASC, id ASC LIMIT 1
            ),
            mx AS (
              SELECT * FROM points ORDER BY points_sum DESC, id ASC LIMIT 1
            )
            SELECT
              mx.id AS a_id, mx.username AS a_username, mx.points_sum AS a_points_sum,
              mn.id AS b_id, mn.username AS b_username, mn.points_sum AS b_points_sum,
              (mx.points_sum - mn.points_sum)::int AS points_diff
            FROM mx CROSS JOIN mn
            WHERE (mx.points_sum - mn.points_sum) > 0
            """
        )
        row = (await session.execute(stmt)).mappings().first()
        return dict(row) if row else None

    """пользователи с минимальной разностью очков достижений"""
    async def points_diff_min_nonzero_pair(self, session: AsyncSession) -> dict | None:
        stmt = text(
            """
            WITH points AS (
              SELECT u.id, u.username, COALESCE(SUM(a.points), 0)::int AS points_sum
              FROM users u
              LEFT JOIN user_achievements ua ON ua.user_id = u.id
              LEFT JOIN achievements a ON a.id = ua.achievement_id
              GROUP BY u.id, u.username
            ),
            ordered AS (
              SELECT
                id,
                username,
                points_sum,
                LAG(id) OVER (ORDER BY points_sum ASC, id ASC) AS prev_id,
                LAG(username) OVER (ORDER BY points_sum ASC, id ASC) AS prev_username,
                LAG(points_sum) OVER (ORDER BY points_sum ASC, id ASC) AS prev_points_sum
              FROM points
            ),
            diffs AS (
              SELECT
                id AS a_id,
                username AS a_username,
                points_sum AS a_points_sum,
                prev_id AS b_id,
                prev_username AS b_username,
                prev_points_sum AS b_points_sum,
                (points_sum - prev_points_sum)::int AS points_diff
              FROM ordered
              WHERE prev_id IS NOT NULL AND points_sum <> prev_points_sum
            )
            SELECT * FROM diffs
            ORDER BY points_diff ASC, a_id ASC, b_id ASC
            LIMIT 1
            """
        )
        row = (await session.execute(stmt)).mappings().first()
        return dict(row) if row else None

    """Находит пользователей которые получали хотя бы одно достижение каждый день в течение 7 дней подряд"""
    async def users_streak_7_days(self, session: AsyncSession) -> list[dict]:
        stmt = text(
            """
            WITH dates AS (
              SELECT DISTINCT user_id, (awarded_at AT TIME ZONE 'UTC')::date AS d
              FROM user_achievements
            ),
            grouped AS (
              SELECT
                user_id,
                d,
                (d - (ROW_NUMBER() OVER (PARTITION BY user_id ORDER BY d))::int) AS grp
              FROM dates
            ),
            streaks AS (
              SELECT user_id
              FROM grouped
              GROUP BY user_id, grp
              HAVING COUNT(*) >= 7
            )
            SELECT u.id, u.username
            FROM users u
            JOIN streaks s ON s.user_id = u.id
            ORDER BY u.id ASC
            """
        )
        rows = (await session.execute(stmt)).mappings().all()
        return [dict(r) for r in rows]

