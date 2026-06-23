from typing import Dict, Any, List

class InsightsGenerator:
    """
    Evaluates computed dataset statistics to generate high-level, human-readable
    data warnings and insights.
    """
    def __init__(self, analysis: Dict[str, Any]):
        self.analysis = analysis
        self.overview = analysis["overview"]
        self.columns = analysis["columns"]
        self.corr_data = analysis["correlation"]
        self.target_data = analysis["target"]

    def generate(self) -> Dict[str, List[Dict[str, Any]]]:
        """
        Generates grouped insights and returns them sorted by category.
        
        Returns:
            A dictionary where keys are categories and values are list of dicts:
            {"message": str, "level": "info"|"warning"|"success"}
        """
        insights = {
            "general": [],
            "missingness": [],
            "outliers": [],
            "distributions": [],
            "correlations": [],
            "target": []
        }

        self._add_general_insights(insights["general"])
        self._add_column_insights(insights)
        self._add_correlation_insights(insights["correlations"])
        self._add_target_insights(insights["target"])

        # Prune empty categories
        return {k: v for k, v in insights.items() if len(v) > 0}

    def _add_general_insights(self, logs: List[Dict[str, Any]]) -> None:
        # Check duplicates
        dups = self.overview.get("duplicate_rows", 0)
        if dups > 0:
            logs.append({
                "message": f"Found {dups} duplicate rows in the dataset. Consider running `clean()` to remove them.",
                "level": "warning"
            })
        else:
            logs.append({
                "message": "Perfect! No duplicate rows found in the dataset.",
                "level": "success"
            })

        # Check missing percentage
        missing_pct = self.overview.get("missing_percentage", 0.0)
        if missing_pct > 10.0:
            logs.append({
                "message": f"Highly missing data: {missing_pct:.2f}% of cells are null. Imputation or column dropping might be necessary.",
                "level": "warning"
            })
        elif missing_pct > 0.0:
            logs.append({
                "message": f"Moderate missingness: {missing_pct:.2f}% of cell values are missing.",
                "level": "info"
            })
        else:
            logs.append({
                "message": "Excellent! The dataset has zero missing values.",
                "level": "success"
            })

    def _add_column_insights(self, insights: Dict[str, List[Dict[str, Any]]]) -> None:
        for col_name, col in self.columns.items():
            # Check missing values
            m_pct = col.get("missing_percentage", 0.0)
            if m_pct > 50.0:
                insights["missingness"].append({
                    "message": f"Column '{col_name}' has extremely high missingness ({m_pct:.1f}% missing). Recommended to drop.",
                    "level": "warning"
                })
            elif m_pct > 5.0:
                insights["missingness"].append({
                    "message": f"Column '{col_name}' has {col.get('missing_count')} missing values ({m_pct:.1f}%).",
                    "level": "info"
                })

            # Numeric specific checks
            if col.get("type") == "numeric":
                # Outliers
                out_pct = col.get("outlier_percentage", 0.0)
                out_cnt = col.get("outlier_count", 0)
                if out_pct > 8.0:
                    insights["outliers"].append({
                        "message": f"Column '{col_name}' has a high ratio of outliers ({out_cnt} values, {out_pct:.1f}%). Consider clipping or removing them.",
                        "level": "warning"
                    })
                elif out_pct > 2.0:
                    insights["outliers"].append({
                        "message": f"Column '{col_name}' has moderate outliers ({out_cnt} values, {out_pct:.1f}%).",
                        "level": "info"
                    })

                # Skewness
                skewness = col.get("skewness", 0.0)
                if skewness > 1.5:
                    insights["distributions"].append({
                        "message": f"Column '{col_name}' is heavily right-skewed (skewness = {skewness:.2f}). Consider log or box-cox transformation.",
                        "level": "info"
                    })
                elif skewness < -1.5:
                    insights["distributions"].append({
                        "message": f"Column '{col_name}' is heavily left-skewed (skewness = {skewness:.2f}).",
                        "level": "info"
                    })

            # Categorical specific checks
            elif col.get("type") == "categorical":
                unique_pct = col.get("unique_percentage", 0.0)
                unique_cnt = col.get("unique_count", 0)
                
                # Cardinality
                if unique_cnt > 10 and unique_pct > 50.0:
                    insights["distributions"].append({
                        "message": f"Column '{col_name}' has high cardinality ({unique_cnt} unique values, {unique_pct:.1f}%). May not be suitable for categorical encoding without binning.",
                        "level": "warning"
                    })
                
                # Near constant (dominating category)
                top_pct = col.get("top_percentage", 0.0)
                top_val = col.get("top_value")
                if top_pct > 85.0 and unique_cnt > 1:
                    insights["distributions"].append({
                        "message": f"Column '{col_name}' is dominated by category '{top_val}' ({top_pct:.1f}% of rows). Very low variance.",
                        "level": "warning"
                    })

    def _add_correlation_insights(self, logs: List[Dict[str, Any]]) -> None:
        cols = self.corr_data.get("columns", [])
        matrix = self.corr_data.get("matrix", [])
        
        seen_pairs = set()
        for i in range(len(cols)):
            for j in range(i + 1, len(cols)):
                c1 = cols[i]
                c2 = cols[j]
                val = matrix[i][j]
                
                if abs(val) > 0.82:
                    pair = tuple(sorted([c1, c2]))
                    if pair not in seen_pairs:
                        seen_pairs.add(pair)
                        rel_type = "positive" if val > 0 else "negative"
                        logs.append({
                            "message": f"Strong {rel_type} correlation between '{c1}' and '{c2}' (r = {val:.2f}). Consider removing one to reduce multicollinearity.",
                            "level": "warning" if abs(val) > 0.9 else "info"
                        })

    def _add_target_insights(self, logs: List[Dict[str, Any]]) -> None:
        if not self.target_data:
            return

        target_name = self.target_data["name"]
        target_type = self.target_data["type"]
        
        logs.append({
            "message": f"Detected target column: '{target_name}' ({target_type} variable).",
            "level": "success"
        })

        if target_type == "numeric":
            # Strong target correlations
            for col, rel in self.target_data.get("relationships", {}).items():
                corr_val = rel.get("correlation", 0.0)
                if abs(corr_val) > 0.6:
                    logs.append({
                        "message": f"Feature '{col}' is strongly correlated with the target variable '{target_name}' (r = {corr_val:.2f}). Useful predictor.",
                        "level": "success"
                    })
                elif abs(corr_val) < 0.05:
                    logs.append({
                        "message": f"Feature '{col}' has very low correlation with target '{target_name}' (r = {corr_val:.2f}).",
                        "level": "info"
                    })
        else:
            # Categorical target - class imbalance
            dist = self.target_data.get("distribution", {})
            if dist:
                total = sum(dist.values())
                min_class_pct = min(dist.values()) / total * 100
                if min_class_pct < 15.0:
                    min_class = min(dist, key=dist.get)
                    logs.append({
                        "message": f"Target '{target_name}' shows class imbalance. The minority class '{min_class}' represents only {min_class_pct:.1f}% of data.",
                        "level": "warning"
                    })
