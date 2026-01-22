from src.data.validate import validate_all


def test_validate_sample_data():
    report = validate_all()
    assert isinstance(report, dict)
    # basic checks
    assert report.get('duplicate_event_ids', 0) >= 0
    assert 'users' in report and 'items' in report and 'interactions' in report
