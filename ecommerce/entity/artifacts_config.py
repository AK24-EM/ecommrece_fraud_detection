from dataclasses import dataclass

@dataclass
class DataIngestionArtifacts:
    trained_file: str
    test_file: str

@dataclass
class DataValidationArtifacts:
    validation_status: bool
    valid_train_file_path: str
    valid_test_file_path: str
    invalid_train_file_path: str
    invalid_test_file_path: str
    drift_report_file_path: str 
