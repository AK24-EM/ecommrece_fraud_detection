from ecommerce.exception.exception import EcommerceFraudException
from ecommerce.logging.loggers import logging

from dataclasses import dataclass

@dataclass
class DataIngestionArtifacts:
    trained_file: str
    test_file: str
