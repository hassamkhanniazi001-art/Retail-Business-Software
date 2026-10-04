import pandas as pd

class PrimaryModule:
    ID_PADDING = 5
    def __init__(self, df: pd.DataFrame):
        self.df : pd.DataFrame = df

    @property
    def _total_ids(self):
        return self.df.index.tolist()


    def _generate_id(self, prefix) -> str:
            """Generate the next customer ID."""
            next_number = self._get_next_id_number(prefix)
            return f"{prefix}{next_number:0{self.ID_PADDING}d}"


    def _get_next_id_number(self, prefix) -> int:
            """Return the next available numeric part of a customer ID."""

            if self.df.empty:
                return 1

            ids = self.df.index.to_series()

            numbers = (
                ids.str.extract(
                    rf"^{prefix}(\d+)$",
                    expand=False
                )
                .dropna()
                .astype(int)
            )

            if numbers.empty:
                return 1

            return numbers.max() + 1


    def check_id(self, identity):
        return identity in self.total_ids

    def get_total_data(self):
        return self.df.copy()

    def take_data(self, df:pd.DataFrame):
        self.df = df