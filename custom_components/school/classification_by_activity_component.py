import pandas as pd

from lfx.custom import Component
from lfx.inputs import MessageTextInput
from lfx.io import DropdownInput, Output, StrInput
from lfx.schema.dataframe import DataFrame

from shared_logic.get_classification import get_classification


class ClassificationByActivityComponent(Component):
    """Return students' classification for a selected activity."""

    display_name = "Classification By Activity"
    description = (
        "Retrieve students' points and marks for a selected activity "
        "in subject, school year, and semester."
    )
    icon = "Table"

    inputs = [
        MessageTextInput(
            name="activity_name",
            display_name="Activity Name",
            info="Name of the activity whose classification should be returned.",
            required=True,
            tool_mode=True,
        ),
        MessageTextInput(
            name="subject_name",
            display_name="Subject Name",
            info="Name of the subject containing the selected activity.",
            required=True,
            tool_mode=True,
        ),
        MessageTextInput(
            name="school_year",
            display_name="School Year",
            info=(
                "School year in the format YYYY/YYYY, where the second year "
                "immediately follows the first year. "
                "For example: '2025/2026'."
            ),
            required=True,
            tool_mode=True,
        ),
        DropdownInput(
            name="semester",
            display_name="Semester",
            info="Semester of the school year. Allowed values are 1 and 2.",
            options=["1", "2"],
            required=True,
            tool_mode=True,
        ),
    ]

    outputs = [
        Output(
            name="classification",
            display_name="Classification",
            method="get_classification",
        ),
    ]

    async def get_classification(self) -> DataFrame:
        """Return classification (marks and points) for the selected activity."""

        # Validation and getting data is implemented
        # in the following function in shared application logic.
        df: pd.DataFrame = await get_classification(
            subject_name=self.subject_name,
            school_year=self.school_year,
            semester=self.semester,
            activity_name=self.activity_name,
        )

        if df.empty:
            self.status = (
                f"No classifications found for activity "
                f"'{self.activity_name}'."
            )

        # Convert pandas DataFrame to LangFlow DataFrame.
        return DataFrame(df)
