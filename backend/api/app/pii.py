from typing import Dict, Any, List
from presidio_analyzer import AnalyzerEngine
from presidio_analyzer.nlp_engine import NlpEngineProvider
from presidio_anonymizer import AnonymizerEngine
from presidio_anonymizer.entities import OperatorConfig

_provider = NlpEngineProvider(nlp_configuration={
    "nlp_engine_name": "spacy",
    "models": [{"lang_code": "en", "model_name": "en_core_web_sm"}]
})
_nlp = _provider.create_engine()

_analyzer = AnalyzerEngine(nlp_engine=_nlp, supported_languages=["en"])
_anonymizer = AnonymizerEngine()

def detect_and_redact(text: str) -> Dict[str, Any]:
    """
    Returns dict with keys:
        - counts: {entity_type: count}
        - redacted_text: str
        - total_detections: int
    """
    results = _analyzer.analyze(text=text, language="en")
    counts: Dict[str, int] = {}
    for r in results:
        counts[r.entity_type] = counts.get(r.entity_type, 0) + 1

    # Mask everything by default with solid block (nice in reports)
    operators = {"DEFAULT": OperatorConfig("mask", {"masking_char": "█"})}
    redacted = _anonymizer.anonymize(text=text, analyzer_results=results, operators=operators).text

    return {
        "counts": counts,
        "total_detections": sum(counts.values()),
        "redacted_text": redacted,
    }

