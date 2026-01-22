from src.transform.features import build_interaction_matrix
from src.models.train import train_simple_ranking


def test_training_smoke():
    build_interaction_matrix()
    model_path, meta = train_simple_ranking()
    assert 'model_path' in meta or model_path is not None
