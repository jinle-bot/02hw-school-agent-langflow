"""Utilities for classifying students' results for a single activity.

This module provides a data model for storing student scores associated with
one activity and deriving classification marks from those scores. Marks are
calculated from the maximum number of available points and configurable
classification boundaries.

The underlying student data is represented by a pandas DataFrame containing
the columns ``username`` and ``points``. A derived ``marks`` column is added
when classification results are requested.
"""

from collections.abc import Sequence, Callable
from typing import Any

import pandas as pd

from shared_logic.get_mark import get_mark


ComparisonOperator = Callable[
    [pd.Series, float | int],
    pd.Series,
]


CLASSIFICATION_BOUNDS = [0.85, 0.7, 0.55, 0.4]


class ClassificationByActivity:
    """Stores and classifies student results for a single activity.

    The class associates an activity with its maximum achievable number of
    points, classification boundaries, and optional student result data.
    Student scores are stored in a pandas DataFrame and classification marks
    are calculated lazily when requested.

    Updating the maximum number of points or classification boundaries
    automatically recalculates existing marks.

    Args:
        activity_id: Identifier of the activity being classified.
        max_points: Maximum number of points achievable in the activity.
        classification_bounds: Relative score boundaries used to determine
            classification marks.
        data: Optional student result data. The DataFrame must contain exactly
            the columns ``username`` and ``points``.

    Raises:
        ValueError: If the supplied DataFrame does not contain exactly the
            required columns ``username`` and ``points``.
    """

    def __init__(
        self,
        activity_id: int,
        max_points: int,
        classification_bounds: list[float],
        data: pd.DataFrame | None = None,
    ):
        self.activity_id = activity_id
        self._max_points = max_points
        self._classification_bounds = classification_bounds

        if data is None:
            self._data = None
        else:
            required_columns = {"username", "points"}
            columns = set(data.columns)

            if required_columns == columns:
                self._data = data
            else:
                raise ValueError(
                    "DataFrame must contain exactly the columns "
                    "'username' and 'points'."
                )

    def _insert_marks(self) -> None:
        """Adds classification marks to the stored student data.

        Calculates a mark for every row from its ``points`` value and stores
        the result in a new ``marks`` column. Missing point values are passed
        to the classification function as ``None``.

        The method has no effect if no student data is available or if the
        ``marks`` column already exists.
        """
        if self._data is not None and "marks" not in self._data.columns:
            self._data["marks"] = self._data["points"].apply(
                lambda points: get_mark(
                    points=None if pd.isna(points) else points,
                    max_points=self._max_points,
                    classification_bounds=self._classification_bounds,
                )
            )

    def _update_marks(self) -> None:
        """Recalculates existing classification marks.

        Recomputes the ``marks`` column using the current maximum number of
        points and classification boundaries.

        The method has no effect if no student data is available or if marks
        have not yet been calculated.
        """
        if self._data is not None and "marks" in self._data.columns:
            self._data["marks"] = self._data["points"].apply(
                lambda points: get_mark(
                    points=None if pd.isna(points) else points,
                    max_points=self._max_points,
                    classification_bounds=self._classification_bounds,
                )
            )

    def empty(self) -> bool:
        """Checks whether the classification contains student data.

        Returns:
            True if no student result data is stored, otherwise False.
        """
        return self._data is None

    def get_marks(self) -> pd.DataFrame:
        """Returns student results together with calculated marks.

        Marks are calculated lazily on the first call if the ``marks`` column
        is not already present. A copy of the internal DataFrame is returned
        so callers cannot modify the stored data directly.

        Returns:
            A copy of the student result DataFrame containing the ``username``,
            ``points``, and ``marks`` columns, or empty DataFrame
            if no student data is available.
        """
        if self._data is None:
            return pd.DataFrame(
                columns=[
                    "username",
                    "points",
                    "marks",
                ]
            )

        if "marks" not in self._data.columns:
            self._insert_marks()

        return self._data.copy()

    def get_max_points(self) -> int:
        """Returns the maximum number of points for the activity.

        Returns:
            Maximum number of points achievable in the activity.
        """
        return self._max_points

    def set_max_points(self, value: int) -> None:
        """Updates the maximum number of points used for classification.

        Existing marks are recalculated immediately if they have already been
        added to the student data.

        Args:
            value: New maximum number of points for the activity.
        """
        self._max_points = value
        self._update_marks()

    def get_classification_bounds(self) -> list[float]:
        """Returns the classification boundaries.

        Returns:
            Relative score boundaries currently used to calculate marks.
        """
        return self._classification_bounds

    def set_classification_bounds(self, bounds: list[float]) -> None:
        """Updates the boundaries used to calculate classification marks.

        Existing marks are recalculated immediately if they have already been
        added to the student data.

        Args:
            bounds: New relative score boundaries used for classification.
        """
        self._classification_bounds = bounds
        self._update_marks()

    def filter_by_column(
            self,
            column: str,
            comparison_operator: ComparisonOperator,
            bound: float | int,) -> pd.DataFrame | None:
        """Filters student results by points or classification marks.

        Applies the provided comparison operator to the selected column and
        returns rows for which the comparison with the given bound evaluates
        to True. If filtering by ``marks`` and the column has not yet been
        calculated, classification marks are inserted before filtering.

        Args:
            column: Column used for filtering. Must be either ``"points"`` or
                    ``"marks"``.
            comparison_operator: Callable comparison operator applied to the
                    selected pandas Series and the provided bound.
            bound: Numeric value against which the selected column is compared.

        Returns:
            A copy of the filtered DataFrame, or None if no student data is
            available.

        Raises:
            ValueError: If ``column`` is neither ``"points"`` nor ``"marks"``.
        """
        if column != "marks" and column != "points":
            raise ValueError(
                "Column must be either 'marks' or 'points'."
            )
        if self._data is None:
            return None
        else:
            if column == "marks" and column not in self._data.columns:
                self._insert_marks()
            mask = comparison_operator(self._data[column], bound)
            return self._data.loc[mask].copy()


    @classmethod
    def create(
        cls,
        activity_id: int,
        max_points: int,
        rows: Sequence[Any],
        classification_bounds: list[float] | None = None,
    ) -> "ClassificationByActivity":
        """Creates a classification instance from database-style result rows.

        Converts the supplied row sequence into a pandas DataFrame. An empty
        sequence is represented internally as the absence of student data.
        Default classification boundaries are used when no custom boundaries
        are supplied.

        Args:
            activity_id: Identifier of the activity being classified.
            max_points: Maximum number of points achievable in the activity.
            rows: Student result rows used to construct the DataFrame. Each row
                is expected to provide values compatible with the ``username``
                and ``points`` columns.
            classification_bounds: Optional relative score boundaries. If
                omitted, ``CLASSIFICATION_BOUNDS`` is used.

        Returns:
            A configured ClassificationByActivity instance.

        Raises:
            ValueError: If the resulting DataFrame does not contain exactly
                the columns ``username`` and ``points``.
        """
        if classification_bounds is None:
            classification_bounds = CLASSIFICATION_BOUNDS

        return cls(
            activity_id=activity_id,
            max_points=max_points,
            classification_bounds=classification_bounds,
            data=None if not rows else pd.DataFrame(rows),
        )
