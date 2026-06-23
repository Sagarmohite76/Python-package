from abc import ABC, abstractmethod
from typing import Tuple, List
import pandas as pd

class CleaningStep(ABC):
    """
    Abstract base class for a single data cleaning step.
    Each step must implement `execute` and return a cleaned copy/view
    of the DataFrame along with a list of logs describing what was changed.
    """
    @abstractmethod
    def execute(self, df: pd.DataFrame) -> Tuple[pd.DataFrame, List[str]]:
        """
        Executes the cleaning operation.

        Args:
            df: The input pandas DataFrame.

        Returns:
            A tuple of (cleaned_df, logs_list) where logs_list contains 
            messages detailing changes.
        """
        pass
