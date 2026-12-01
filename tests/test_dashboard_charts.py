from citysense.dashboard.charts import _aqi_svg


def test_aqi_chart_has_one_bar_for_each_district() -> None:
    svg = _aqi_svg(
        [
            {"district": "north", "average_aqi": 74.5},
            {"district": "central", "average_aqi": 88.0},
        ]
    )
    assert svg.count("<rect") == 2
    assert "NORTH" in svg and "CENTRAL" in svg
