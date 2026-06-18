from src.features import FEATURE_COLUMNS, extract_cheap_features, extract_features, extract_full_features


def test_extract_features_defaults_to_cheap_features():
    features = extract_features(
        "<html><body><article><h1>Title</h1><p>Hello world.</p><a href='/x'>Read more</a></article></body></html>",
        "https://example.com/posts/demo?ref=test",
    )

    assert set(features) == set(FEATURE_COLUMNS)
    assert features["visible_text_tokens"] > 0
    assert features["link_count"] == 1
    assert features["url_has_query"] == 1


def test_feature_sets_return_same_columns():
    html = "<html><body><article><h1>Title</h1><p>Hello world.</p><a href='/x'>Read more</a></article></body></html>"

    assert set(extract_cheap_features(html)) == set(extract_full_features(html))
