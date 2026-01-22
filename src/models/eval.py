import numpy as np
import pandas as pd


def rmse(y_true, y_pred):
    return float(np.sqrt(np.mean((y_true - y_pred) ** 2)))


# Simple ranking metrics demonstration
# For a production recommender you would implement Precision@K, Recall@K, and NDCG@K

def precision_at_k(recommended: list, relevant: set, k: int) -> float:
    recommended_k = recommended[:k]
    if len(recommended_k) == 0:
        return 0.0
    return len([r for r in recommended_k if r in relevant]) / len(recommended_k)


def recall_at_k(recommended: list, relevant: set, k: int) -> float:
    recommended_k = recommended[:k]
    if len(relevant) == 0:
        return 0.0
    return len([r for r in recommended_k if r in relevant]) / len(relevant)


def ndcg_at_k(recommended: list, relevant: set, k: int) -> float:
    dcg = 0.0
    for i, item in enumerate(recommended[:k]):
        if item in relevant:
            dcg += 1.0 / np.log2(i + 2)
    # ideal dcg
    idcg = 0.0
    for i in range(min(len(relevant), k)):
        idcg += 1.0 / np.log2(i + 2)
    return dcg / idcg if idcg > 0 else 0.0
