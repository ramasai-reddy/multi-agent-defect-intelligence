class DefectIntelligenceError(Exception):
    """
    Base exception for the project.
    """


class ConfigurationError(DefectIntelligenceError):
    """
    Raised when configuration is invalid or missing.
    """


class AgentExecutionError(DefectIntelligenceError):
    """
    Raised when an agent fails during execution.
    """


class DataLoadError(DefectIntelligenceError):
    """
    Raised when a data file cannot be loaded or saved.
    """


class SchemaValidationError(DefectIntelligenceError):
    """
    Raised when schema validation fails.
    """