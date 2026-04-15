"""
pipeline package
================
End-to-end pipeline from raw event data to OCPN complexity metrics.

Quick start
-----------
    from pipeline import OCPNPipeline

    result = OCPNPipeline().run(raw_data, name="My Process")
    result.print_full_report()
"""

from .pipeline  import OCPNPipeline, PipelineResult
from .parser    import EventParser
from .cleaner   import DataCleaner, CleaningReport
from .extractor import ModelExtractor, ExtractionReport
from .validator import ModelValidator, ValidationResult
from .schema    import EventRecord, RawEventLog

__all__ = [
    "OCPNPipeline",
    "PipelineResult",
    "EventParser",
    "DataCleaner",
    "CleaningReport",
    "ModelExtractor",
    "ExtractionReport",
    "ModelValidator",
    "ValidationResult",
    "EventRecord",
    "RawEventLog",
]
