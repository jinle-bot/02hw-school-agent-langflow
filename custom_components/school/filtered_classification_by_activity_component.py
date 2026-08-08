import operator

import pandas as pd
from lfx.custom import Component
from lfx.io import DropdownInput, MessageTextInput, Output
from lfx.schema import DataFrame

from shared_logic.filter_dataframe import filter_dataframe_according_one_column
from shared_logic.get_classification import get_classification


class FilteredClassificationByActivityComponent(Component):
    """Get and filter students' classification by marks or points."""

    display_name = "Filtered Classification"
    description = (
        "Get students' points and marks for a selected activity "
        "in subject, school year, and semester. and then filters it "
        "by marks or points using a selected comparison operator and numeric bound."
    )
    icon = "ListFilter"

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
        DropdownInput(
            name="column",
            display_name="Column",
            info=(
                "Classification column used for filtering. "
                "'marks' filters by the students' mark and "
                "'points' filters by the number of awarded points."
            ),
            options=["marks", "points"],
            required=True,
            tool_mode=True,
        ),
        DropdownInput(
            name="operator",
            display_name="Operator",
            info=(
                "Comparison operator used for filtering. "
                "'lt' means less than, 'le' less than or equal to, "
                "'eq' equal to, 'ge' greater than or equal to, "
                "and 'gt' greater than."
            ),
            options=["lt", "le", "eq", "ge", "gt"],
            required=True,
            tool_mode=True,
        ),
        MessageTextInput(
            name="bound",
            display_name="Bound",
            info=(
                "Numeric value used as the right-hand side of the comparison. "
                "For example, column='marks', operator='le', bound='2' "
                "returns students whose mark is less than or equal to 2."
            ),
            required=True,
            tool_mode=True,
        ),
    ]

    outputs = [
        Output(
            name="filtered_classification",
            display_name="Filtered Classification",
            method="get_filtered_classification",
        ),
    ]

    async def get_filtered_classification(self) -> DataFrame:
        """Filter the classification table according to the selected criteria."""

        comparison_operators = {
            "lt": operator.lt,
            "le": operator.le,
            "eq": operator.eq,
            "ge": operator.ge,
            "gt": operator.gt,
        }

        comparison_operator = comparison_operators[self.operator]

        try:
            bound = float(self.bound)
        except ValueError as exc:
            raise ValueError(
                f"Bound must be numeric, got {self.bound!r}."
            ) from exc

        # Validation and getting data is implemented
        # in the following function in shared application logic.
        classification: pd.DataFrame = await get_classification(
            subject_name=self.subject_name,
            school_year=self.school_year,
            semester=self.semester,
            activity_name=self.activity_name,
        )

        if self.column not in classification.columns:
            raise ValueError(
                f"Column {self.column!r} is not present "
                "in the classification table."
            )

        filtered: pd.DataFrame = filter_dataframe_according_one_column(
            classification,
            self.column,
            comparison_operator,
            bound,
        )

        if filtered.empty:
            self.status = (
                "No students match the selected classification filter."
            )
        else:
            self.status = (
                f"Found {len(filtered)} students matching the filter."
            )

        return DataFrame(filtered)
