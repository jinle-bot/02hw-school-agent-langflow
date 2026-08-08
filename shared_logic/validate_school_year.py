import re


def validate_school_year(school_year: str) -> str:
    if not re.fullmatch(r"\d{4}/\d{4}", school_year):
        raise ValueError(
            "School year must have format YYYY/YYYY, "
            "for example '2025/2026'."
        )

    first_year, second_year = map(int, school_year.split("/"))

    if second_year != first_year + 1:
        raise ValueError(
            "The second year must immediately follow the first year."
        )

    return school_year
