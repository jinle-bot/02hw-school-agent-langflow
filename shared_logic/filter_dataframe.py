from collections.abc import Callable
from typing import Any

import pandas as pd


def filter_dataframe_according_one_column(
    df: pd.DataFrame,
    column: str,
    comparison_operator: Callable[[pd.Series, Any], pd.Series],
    bound: Any,
) -> pd.DataFrame:
    mask = comparison_operator(df[column], bound)
    return df.loc[mask].copy()
