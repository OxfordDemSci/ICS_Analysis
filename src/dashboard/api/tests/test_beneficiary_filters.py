"""Exercise the three country-filter endpoints with a small in-memory database."""

import csv
from io import StringIO

import pytest

from app import create_app, data_queries, db
from app.config import TestingConfig
from app.models import ICS, UOA, Base, Countries, Funder, Topics, TopicWeights, UKRegions


@pytest.fixture(scope="module")
def client():
    with pytest.MonkeyPatch.context() as patch:
        patch.setattr(TestingConfig, "SQLALCHEMY_DATABASE_URI", "sqlite://")
        application = create_app("testing")
        # These unrelated aggregates use PostgreSQL-specific queries.
        for name in ("get_available_topics", "get_regions_counts", "get_funders_counts",
                     "get_uoa_counts", "get_institution_counts"):
            patch.setattr(data_queries, name, lambda ics_ids: [])
        with application.app_context():
            tables = [ICS, Countries, Funder, Topics, UOA, UKRegions, TopicWeights]
            Base.metadata.create_all(db.engine, tables=[m.__table__ for m in tables])
            db.session.add(UOA(uoa_id=28, name="History", assessment_group="SHAPE", assessment_panel="D"))
            db.session.add(Topics(topic_id=1, topic_name="History"))
            for i, kind in enumerate(["specific", "union", "region", "global", "both", "other"], 1):
                db.session.add(ICS(id=i, ics_id=kind, uoa="28"))
                db.session.add(TopicWeights(ics_id=kind, topic_id=1, probability=1))
                db.session.add(UKRegions(ics_table_id=i))
                db.session.add(Funder(ics_table_id=i))
                db.session.add(Countries(
                    ics_table_id=i,
                    country="DEU" if kind == "other" else "FRA",
                    countries_specific_extracted=kind in ("specific", "both", "other"),
                    countries_union_extracted=kind in ("union", "both"),
                    countries_region_extracted=kind == "region",
                    countries_global_extracted=kind == "global",
                ))
            db.session.commit()
            yield application.test_client()


@pytest.mark.parametrize("enabled, expected", [
    (None, {"specific", "union", "region", "global", "both"}),
    ({"specific"}, {"specific", "both"}),
    ({"union"}, {"union", "both"}),
    ({"region"}, {"region"}),
    ({"global"}, {"global"}),
    ({"specific", "union"}, {"specific", "union", "both"}),
])
def test_beneficiary_filters(client, enabled, expected):
    params = {"threshold": 1}
    if enabled is not None:
        for kind in ("specific", "union", "region", "global"):
            params[f"countries_{kind}_extracted"] = str(kind in enabled).lower()

    overview = client.get("/api/get_ics_data", query_string=params).get_json()
    assert overview["table_pagination_meta"]["total_rows"] == 6
    counts = {row["country"]: row["country_count"] for row in overview["countries_counts"]}
    assert counts["FRA"] == len(expected)

    params["beneficiary"] = "FRA"
    for endpoint in ("get_ics_data", "get_ics_table_paginated"):
        response = client.get(f"/api/{endpoint}", query_string=params)
        assert response.status_code == 200
        assert {row["ics_id"] for row in response.get_json()["ics_table"]} == expected
    response = client.get("/api/download_csv", query_string=params)
    assert response.status_code == 200
    rows = csv.DictReader(StringIO(response.get_data(as_text=True)))
    assert {row["ics_id"] for row in rows} == expected


def test_pagination_with_optional_flags(client):
    response = client.get("/api/get_ics_table_paginated", query_string={
        "threshold": 1, "beneficiary": "FRA", "countries_global_extracted": "false",
        "table_page": 2, "items_per_page": 2,
    })
    data = response.get_json()
    assert data["table_pagination_meta"]["total_rows"] == 4
    assert [row["ics_id"] for row in data["ics_table"]] == ["region", "both"]


@pytest.mark.parametrize("endpoint", ["get_ics_data", "get_ics_table_paginated", "download_csv"])
def test_invalid_flag(client, endpoint):
    response = client.get(f"/api/{endpoint}?threshold=1&countries_union_extracted=maybe")
    assert response.status_code == 400
