from src.transform.features import build_basic_features, build_interaction_matrix


def test_feature_building():
    u, i = build_basic_features()
    assert 'user_id' in u.columns
    assert 'item_id' in i.columns
    im = build_interaction_matrix()
    assert 'user_id' in im.columns and 'item_id' in im.columns and 'weight' in im.columns
