"""Domain exception hierarchy for HomeNet-AiSS."""


class HomeNetAiSSError(Exception):
    """Base exception for all HomeNet-AiSS domain errors."""


class FinalTestAccessBlockedError(HomeNetAiSSError):
    """Raised when an unauthorized access attempt to final-test data is detected."""


# Alias for leakage protection
LeakageProtectionError = FinalTestAccessBlockedError
FinalTestAccessForbiddenError = FinalTestAccessBlockedError



class EvidenceOverwriteBlockedError(HomeNetAiSSError):
    """Raised when an attempt to overwrite existing append-only evidence is detected."""


class PreprocessingIntegrityError(HomeNetAiSSError):
    """Raised when preprocessing invariants (e.g. non-finite columns in training) are violated."""


class SchemaMismatchError(HomeNetAiSSError):
    """Raised when input feature schema does not match the frozen 115-column specification."""


class ManifestIntegrityError(HomeNetAiSSError):
    """Raised when dataset acquisition or manifest checksum validation fails."""


class SplitIntegrityError(HomeNetAiSSError):
    """Raised when split partition ratios or non-overlapping partition boundaries fail."""


class ContractParityError(HomeNetAiSSError):
    """Raised when code execution parameters deviate from repository-governed contracts."""


class ProvenanceIntegrityError(HomeNetAiSSError):
    """Raised when provenance preconditions (e.g., dirty working tree in formal mode) are violated."""


class ArtifactIntegrityError(HomeNetAiSSError):
    """Raised when frozen model or preprocessing artifact checksum does not match expected digest."""


class WorkloadIntegrityError(HomeNetAiSSError):
    """Raised when representative resource workload generation or validation fails."""


class AdapterInputError(HomeNetAiSSError, ValueError):
    """Raised when packet metadata cannot be mapped without inventing semantics."""


class SemanticCompatibilityError(HomeNetAiSSError):
    """Raised when a vector would cross the canonical B6-B2 gate with unresolved semantics."""
