"""What changed between openai 0.x and 1.x: the tables the recipe works from.

Sources: OpenAI's v1.0.0 migration guide (github.com/openai/openai-python/discussions/742)
and the 1.x package itself.
"""

# 0.x class -> 1.x resource path, and the class whose method a test can patch.
RESOURCES = {
    "ChatCompletion": ("chat.completions", "chat.Completions"),
    "Completion": ("completions", "Completions"),
    "Embedding": ("embeddings", "Embeddings"),
    "Moderation": ("moderations", "Moderations"),
    "Model": ("models", "Models"),
    "Engine": ("models", "Models"),  # /v1/engines shut down; /v1/models replaces it
    "Image": ("images", "Images"),
    "File": ("files", "Files"),
    "FineTuningJob": ("fine_tuning.jobs", "fine_tuning.Jobs"),
    "Audio": ("audio", "audio"),
}
# (class, 0.x method) -> 1.x method on the resource.
METHODS = {
    **{
        (c, "create"): "create" for c in ("ChatCompletion", "Completion", "Embedding", "Moderation")
    },
    **{(c, m): m for c in ("Model", "File", "FineTuningJob") for m in ("list", "retrieve")},
    ("Model", "delete"): "delete",
    ("Engine", "list"): "list",
    ("Engine", "retrieve"): "retrieve",
    ("Image", "create"): "generate",
    ("Image", "create_edit"): "edit",
    ("Image", "create_variation"): "create_variation",
    ("Audio", "transcribe"): "transcriptions.create",
    ("Audio", "translate"): "translations.create",
    ("File", "create"): "create",
    ("File", "delete"): "delete",
    ("File", "download"): "content",  # returns the response; `.content` holds the bytes
    ("FineTuningJob", "create"): "create",
    ("FineTuningJob", "cancel"): "cancel",
    ("FineTuningJob", "list_events"): "list_events",
}
# Audio methods took the model and file by position; 1.x takes them by name.
POSITIONAL = {"transcribe": ("model", "file"), "translate": ("model", "file")}
# Classes 1.0 removed with no counterpart.
REMOVED = {"Edit", "FineTune", "Customer", "Deployment", "ErrorObject"}

# openai.error.X (and openai.X for the few 0.x exported at the top) -> 1.x name, and the
# HTTP status a raised one needs (None: built from a request, not a response).
ERRORS = {
    "OpenAIError": ("OpenAIError", None),
    "APIError": ("APIError", None),
    "Timeout": ("APITimeoutError", None),
    "APIConnectionError": ("APIConnectionError", None),
    "InvalidRequestError": ("BadRequestError", 400),
    "AuthenticationError": ("AuthenticationError", 401),
    "PermissionError": ("PermissionDeniedError", 403),
    "RateLimitError": ("RateLimitError", 429),
    "ServiceUnavailableError": ("InternalServerError", 503),
}
TOP_LEVEL_ERRORS = {"InvalidRequestError"}  # openai.InvalidRequestError in 0.x

# Per-call settings 0.x took on every method, and what 1.x calls them.
CLIENT_OPTIONS = {"api_key": "api_key", "organization": "organization", "api_base": "base_url"}
RENAMED_ARGS = {"request_timeout": "timeout"}
AZURE = {"api_type", "api_version", "deployment_id", "engine"}  # engine is Azure-only with api_type
# Module settings that can set up the client, when this file assigns them at the top level.
MODULE_SETTINGS = {"api_key": "api_key", "organization": "organization", "api_base": "base_url"}

AZURE_NOTE = (
    "Not changed: this file configures Azure OpenAI (api_type or deployment_id). "
    "Move it to openai.AzureOpenAI by hand; see the migration guide's Azure section"
)
RUNTIME_NOTE = (
    "openai.{setting} is set here while the program runs, but 1.x clients are made when "
    "their module is imported. Pass it to openai.OpenAI(...) instead"
)
INSTRUCTOR_NOTE = (
    "instructor.patch() patched the 0.x module API; the client is wrapped with "
    "instructor.from_openai(...) instead, which needs instructor 1.0 or later"
)
RESPONSE_KEYS = {"choices", "message", "delta", "usage", "embedding", "finish_reason"}
DICT_NOTE = (
    "{code} reads a value Deprecify can't trace to a response here. If it holds one, 1.x "
    "responses are objects, not dicts: use .{key}"
)
