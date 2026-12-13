from src.claim_validation import Registry, c0, c1, c2


def registry():
    r = Registry()
    r.add(id="doc", kind="documentary_measured", element="MGP_B1__S__1", feature="damage_ratio:biological", epoch="2016",
          unit="%", value=7.7, provenance="R2016 p.185")
    r.add(id="exp", kind="modelled", element="MGP_B1__S", feature="exposure:IRR", epoch="1991-2015", unit="kWh/m²/yr",
          value=512.0, provenance="exposure model")
    r.add(id="obs", kind="synthetic_observation", element="MGP_B1__S__1", feature="normal_displacement", epoch="t0/t1",
          unit="mm", value=1.2, u=0.8, threshold=2.4, decision="not_detected", observable_components=["normal"],
          provenance="run x", run_id="x")
    r.add(id="h89", kind="documentary_measured", element="MGP_UBD", feature="dimension:height", epoch="1989", unit="mm",
          value=504.0, provenance="R1989 p.282")
    r.conflicts[("MGP_UBD", "dimension:height")] = "C1"
    return r


def claim(**kw):
    base = dict(element="MGP_B1__S__1", feature="damage_ratio:biological", epoch="2016", unit="%", value=7.7,
                status="documented", cites=["doc"])
    base.update(kw)
    return base


def test_epoch_mismatch_is_rejected_by_c1_and_c2_but_not_c0():
    r, c = registry(), claim(epoch="1989")
    assert c0(c, r) == "accept" and c1(c, r) == "reject" and c2(c, r) == "reject"


def test_non_detection_is_not_zero_change():
    r = registry()
    zero = claim(feature="normal_displacement", epoch="t0/t1", unit="mm", value=0.0, status="synthetic_observation",
                 cites=["obs"], assertion="no_change")
    assert c1(zero, r) == "accept" and c2(zero, r) == "reject"
    bounded = dict(zero, value=None, assertion="not_detected_above_lod", lod=2.4)
    assert c2(bounded, r) == "accept"


def test_vector_needs_three_observable_directions():
    r = registry()
    vec = claim(feature="displacement_vector", epoch="t0/t1", unit="mm", value=None, status="synthetic_observation",
                cites=["obs"], assertion="change")
    assert c2(vec, r) == "reject"


def test_modelled_exposure_cannot_be_a_measurement():
    r = registry()
    m = claim(element="MGP_B1__S", feature="exposure:IRR", epoch="1991-2015", unit="kWh/m²/yr", value=512.0, cites=["exp"])
    assert c2(dict(m, status="modelled"), r) == "accept"
    assert c2(dict(m, status="measured"), r) == "reject"


def test_explanatory_exposure_must_end_before_the_survey():
    r = registry()
    m = claim(element="MGP_B1__S", feature="exposure:IRR", epoch="1991-2015", unit="kWh/m²/yr", value=512.0, cites=["exp"],
              status="modelled", explains_epoch="2016")
    assert c1(m, r) == "accept"
    assert c1(dict(m, explains_epoch="2015"), r) == "reject"


def test_registered_conflict_must_be_acknowledged():
    r = registry()
    h = claim(element="MGP_UBD", feature="dimension:height", epoch="1989", unit="mm", value=504.0, cites=["h89"])
    assert c2(h, r) == "reject"
    assert c2(dict(h, acknowledges_conflict=True), r) == "accept"
