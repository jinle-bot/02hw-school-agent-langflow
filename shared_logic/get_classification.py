import pandas as pd

from shared_logic.classification_by_activity import ClassificationByActivity
from shared_logic.grades_repository.get_grades import get_grades
from shared_logic.validate_school_year import validate_school_year


async def get_classification(
        subject_name: str,
        school_year: str,
        semester: str,
        activity_name: str,
) -> pd.DataFrame:

    school_year = validate_school_year(school_year)

    semester = int(semester)

    # Domain logic returns a standard pandas DataFrame.
    classification: ClassificationByActivity | None = await get_grades(
        subject_name=subject_name,
        semester=semester,
        school_year=school_year,
        activity_name=activity_name,
    )

    if classification is None:
        raise ValueError(
            f"The given activity '{activity_name}' doesn't exist "
            f"in the frame the subject '{subject_name}' "
            f"and the school year {school_year} and the semester {semester}."
        )

    df: pd.DataFrame = classification.get_marks()
    return df
