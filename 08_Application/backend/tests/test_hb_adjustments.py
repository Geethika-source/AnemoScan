import pytest
from app.clinical import ScreeningInput, screen
@pytest.mark.parametrize("smoking,hb,expected,adjusted", [
("no",12,"not_anemic",12),
("yes",12,"mild",11.7),
("unknown",10.2,"moderate",10.2),
("no",8.5,"moderate",8.5),
("yes",8.2,"severe",7.9),
])
def test_adjustments(smoking,hb,expected,adjusted):
    r=screen(ScreeningInput(age_years=25,sex="female",pregnancy="no",hemoglobin=hb,mcv=85,smoking=smoking))
    assert r["severity"]==expected
    assert r["hemoglobin_adjustment"]["adjusted_g_dl"]==adjusted
    assert r["hemoglobin_adjustment"]["provisional"] is True
    assert "Elevation not accounted for" in r["limitation"]

def test_altitude_removed():
    assert "altitude_m" not in ScreeningInput.model_fields
    base=dict(age_years=25,sex="female",pregnancy="no",hemoglobin=12,mcv=85,smoking="no")
    assert screen(ScreeningInput(**base)) == screen(ScreeningInput(**base,altitude_m=4000))


def test_no_static_etiology():
    r=screen(ScreeningInput(age_years=25,sex="female",pregnancy="no",hemoglobin=10.2,mcv=85,smoking="no"))
    assert "etiology" not in r
    assert r["severity"] == "moderate"

@pytest.mark.parametrize("missing", ["hemoglobin", "mcv"])
def test_required(missing):
    data=dict(age_years=25,sex="female",hemoglobin=12,mcv=85)
    del data[missing]
    with pytest.raises(ValueError): ScreeningInput(**data)
