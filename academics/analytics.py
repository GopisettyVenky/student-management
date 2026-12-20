import numpy as np
import pandas as pd


def summarize_scores(points, max_points):
    scores = pd.Series(list(points), dtype="float64")

    if scores.empty:
        return None

    percentages = scores / max_points * 100

    return {
        
        "count": len(percentages),
        "average": round(float(percentages.mean()), 2),
        "median": round(float(np.median(percentages.to_numpy())), 2),
        "p90": round(float(np.percentile(percentages.to_numpy(), 90)), 2),
    }