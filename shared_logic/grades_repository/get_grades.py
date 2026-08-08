
from sqlalchemy import text
from typing import cast

from shared_logic.classification_by_activity import ClassificationByActivity
from shared_logic.database import get_async_engine


async def get_grades(subject_name: str,
                     semester: int,
                     school_year: str,
                     activity_name: str) -> ClassificationByActivity | None:
    engine = get_async_engine()
    statement_for_activity_id = text(
        text="""SELECT a.id_aktivita AS activity_id, COALESCE(a.maximum, 0) AS max_points
                FROM aktivita a 
                JOIN realizace_predmet rp
                    ON a.id_realizace_predmet = rp.id_realizace_predmet
                WHERE a.nazev_aktivita = :activity_name
                    AND rp.nazev_predmet = :subject_name
                    AND rp.pololeti = :semester
                    AND rp.skolni_rok = :school_year"""
    )
    statement_for_grades = text(
        text="""SELECT s.username, h.pocet_body AS points
                FROM student s 
                JOIN hodnoceni h 
                    ON s.id_student = h.id_student
                WHERE h.id_aktivita = :activity_id
                ORDER BY s.username ASC"""
    )
    async with engine.begin() as connection:
        result_1 = await connection.execute(
            statement_for_activity_id,
            parameters={
                "subject_name": subject_name,
                "semester": semester,
                "school_year": school_year,
                "activity_name": activity_name,
            },
        )
        activity = result_1.one_or_none()
        if activity is None:
            return None

        activity_id = activity.activity_id
        max_points = activity.max_points

        result_2 = await connection.execute(
            statement_for_grades,
            parameters={
                "activity_id": activity_id
            },
        )

        rows = result_2.mappings().all()

        return ClassificationByActivity.create(
            activity_id=cast(int, activity_id),
            max_points=max_points,
            rows=rows,
        )
