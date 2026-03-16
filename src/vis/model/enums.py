from enum import StrEnum


class EntryKind(StrEnum):
    SCRIPT = "script"
    CLI = "cli"
    HTTP_ROUTE = "http_route"
    TASK = "task"


class EdgeKind(StrEnum):
    INVOKE = "invoke"
    INSTANTIATE = "instantiate"
    REGISTER = "register"
    READ = "read"
    WRITE = "write"
    DEPEND_ON = "depend_on"


class Mechanism(StrEnum):
    PYTHON_FUNCTION_CALL = "python_function_call"
    PYTHON_METHOD_CALL = "python_method_call"
    CONSTRUCTOR_CALL = "constructor_call"
    DECORATOR_REGISTRATION = "decorator_registration"
    IMPORT_BINDING = "import_binding"
    DB_ACCESS = "db_access"
    HTTP_CALL = "http_call"
    FILE_IO = "file_io"


class BoundaryType(StrEnum):
    IN_PROCESS = "in_process"
    EXTERNAL_RESOURCE = "external_resource"


class SyncMode(StrEnum):
    SYNC = "sync"
    ASYNC = "async"
    UNKNOWN = "unknown"


class ConfidenceLevel(StrEnum):
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"


class EvidenceKind(StrEnum):
    SOURCE_SPAN = "source_span"
    IMPORT = "import"
    DECORATOR = "decorator"
    CALL_SITE = "call_site"
    INFERENCE = "inference"
