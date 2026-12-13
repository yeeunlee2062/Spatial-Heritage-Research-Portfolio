from pyshacl import validate
from rdflib import RDF, XSD, Graph, Literal, Namespace
from rdflib.namespace import PROV, SOSA

from src import config as C

T = Namespace("https://w3id.org/tse-u/ns#")
X = Namespace("https://example.org/test/")


def graph(decision="significant_change", estimate=6.0, threshold=2.0, run=True):
    g = Graph()
    el, o0, o1, ra, ea, e, u, a = (X[n] for n in ("el", "o0", "o1", "ra", "ea", "e", "u", "a"))
    g.add((el, RDF.type, T.HeritageElement))
    g.add((el, T.canonicalId, Literal("MGP_B1__S__1")))
    g.add((el, T.modelReference, Literal("model#MGP_B1__S__1")))
    g.add((el, T.physicalStoneStatus, Literal("face-piece record")))
    for o, ep in ((o0, "t0"), (o1, "t1")):
        g.add((o, RDF.type, T.EpochObservation))
        g.add((o, SOSA.hasFeatureOfInterest, el))
        g.add((o, T.sourceType, T.synthetic))
        g.add((o, T.epoch, Literal(ep)))
        g.add((o, T.unit, Literal("m")))
        g.add((o, T.coordinateFrame, Literal("model frame")))
        g.add((o, T.geometryHash, Literal("abc")))
        g.add((ra, PROV.used, o))
    g.add((ra, RDF.type, T.RegistrationActivity))
    g.add((ra, T.algorithm, Literal("point_to_plane")))
    g.add((ra, T.controlRegion, Literal("stable")))
    g.add((ra, T.configHash, Literal("h")))
    g.add((ra, T.transform, Literal("{}")))
    g.add((ra, T.runId, Literal("r1")))
    g.add((ea, RDF.type, T.EstimationActivity))
    g.add((ea, PROV.used, ra))
    g.add((e, RDF.type, T.DisplacementEstimate))
    g.add((e, T.aboutElement, el))
    g.add((e, T.estimator, Literal("median")))
    g.add((e, T.validCoreCount, Literal(40, datatype=XSD.integer)))
    g.add((e, T.estimateMm, Literal(f"{estimate:.3f}", datatype=XSD.decimal)))
    g.add((e, PROV.wasGeneratedBy, ea))
    g.add((u, RDF.type, T.UncertaintyEstimate))
    g.add((u, T.standardUncertaintyMm, Literal("1.000", datatype=XSD.decimal)))
    g.add((u, T.uncertaintyMethod, Literal("bootstrap")))
    g.add((u, T.assumptions, Literal("independent cores")))
    g.add((u, PROV.wasDerivedFrom, e))
    g.add((a, RDF.type, T.ChangeAssessment))
    g.add((a, T.decision, T[decision]))
    g.add((a, T.thresholdMm, Literal(f"{threshold:.3f}", datatype=XSD.decimal)))
    g.add((a, T.rule, Literal("calibrated_uncertainty")))
    g.add((a, T.methodVersion, Literal("1.0.0")))
    if run:
        g.add((a, T.runId, Literal("r1")))
    g.add((a, PROV.wasDerivedFrom, e))
    g.add((a, PROV.wasDerivedFrom, u))
    return g


def check(g):
    shapes = Graph().parse(C.ROOT / "ontology/shapes.ttl")
    onto = Graph().parse(C.ROOT / "ontology/tseu.ttl")
    return validate(g, shacl_graph=shapes, ont_graph=onto, inference="rdfs", advanced=True)[0]


def test_valid_record_conforms():
    assert check(graph())


def test_significant_change_below_threshold_fails():
    assert not check(graph(estimate=1.5, threshold=2.0))


def test_missing_run_id_fails():
    assert not check(graph(run=False))
