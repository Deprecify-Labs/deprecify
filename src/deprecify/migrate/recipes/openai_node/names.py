"""openai-node v3 -> the current client: method paths, argument names, types, and notes.

Sources: the v3 to v4 guide (github.com/openai/openai-node/discussions/217), v3's own type
definitions for the positional methods, and openai-node 5's MIGRATION.md (`del` -> `delete`).
"""

from __future__ import annotations

# v3 method -> (path on the client, names of its positional arguments, or None when it
# already takes one request object or one ID)
METHODS: dict[str, tuple[str, tuple[str, ...] | None]] = {
    "createChatCompletion": ("chat.completions.create", None),
    "createCompletion": ("completions.create", None),
    "createEmbedding": ("embeddings.create", None),
    "createModeration": ("moderations.create", None),
    "createImage": ("images.generate", None),
    "createImageEdit": (
        "images.edit",
        ("image", "prompt", "mask", "n", "size", "response_format", "user"),
    ),
    "createImageVariation": (
        "images.createVariation",
        ("image", "n", "size", "response_format", "user"),
    ),
    "createTranscription": (
        "audio.transcriptions.create",
        ("file", "model", "prompt", "response_format", "temperature", "language"),
    ),
    "createTranslation": (
        "audio.translations.create",
        ("file", "model", "prompt", "response_format", "temperature"),
    ),
    "createFile": ("files.create", ("file", "purpose")),
    "listModels": ("models.list", None),
    "retrieveModel": ("models.retrieve", None),
    "deleteModel": ("models.delete", None),
    "listFiles": ("files.list", None),
    "retrieveFile": ("files.retrieve", None),
    "deleteFile": ("files.delete", None),
}
REMOVED = {
    "createEdit": "The Edits endpoint was shut down: use chat.completions.create",
    "createFineTune": "Legacy fine-tunes were shut down: use fineTuning.jobs.create",
    "listFineTunes": "Legacy fine-tunes were shut down: use fineTuning.jobs.list",
    "retrieveFineTune": "Legacy fine-tunes were shut down: use fineTuning.jobs.retrieve",
    "cancelFineTune": "Legacy fine-tunes were shut down: use fineTuning.jobs.cancel",
    "listFineTuneEvents": "Legacy fine-tunes were shut down: use fineTuning.jobs.listEvents",
    "downloadFile": "files.content(id) returns a Response: read it with .text() or .json()",
}
# v3 types that have a direct counterpart on the OpenAI class
TYPES = {
    "ChatCompletionRequestMessage": "OpenAI.Chat.ChatCompletionMessageParam",
    "ChatCompletionResponseMessage": "OpenAI.Chat.ChatCompletionMessage",
    "CreateChatCompletionRequest": "OpenAI.Chat.ChatCompletionCreateParamsNonStreaming",
    "CreateChatCompletionResponse": "OpenAI.Chat.ChatCompletion",
    "CreateCompletionRequest": "OpenAI.CompletionCreateParamsNonStreaming",
    "CreateCompletionResponse": "OpenAI.Completion",
    "CreateEmbeddingRequest": "OpenAI.EmbeddingCreateParams",
    "CreateEmbeddingResponse": "OpenAI.CreateEmbeddingResponse",
}
ROLES = "ChatCompletionRequestMessageRoleEnum"  # ROLES.User -> "user"

KEY_NOTE = (
    "openai 4 and later throw when a client is made without an API key, where v3 waited for "
    "the first request. Tests that import this file need OPENAI_API_KEY set or 'openai' mocked"
)
OPTIONS_NOTE = (
    "Not changed: Configuration takes options the new client doesn't ({keys}). Move them by "
    "hand: headers go in defaultHeaders, axios settings in fetchOptions"
)
UNSEEN_NOTE = (
    "Not changed: the client is made from {arg}, which is defined elsewhere or used for "
    "more than this. Make it with new OpenAI({{ apiKey }}) by hand"
)
WHOLE_NOTE = (
    "Not changed: this file stays on v3 as a whole until its client is moved by hand, so it "
    "isn't left half migrated"
)
AXIOS_NOTE = (
    "The last argument was v3's axios options. The new client takes request options there "
    "(timeout, headers); for streaming, pass stream: true and read it with for await"
)
RESPONSE_NOTE = (
    "{code} reads v3's axios response ({field}). The new client returns the body; "
    "for status and headers use .withResponse()"
)
ERROR_NOTE = (
    "{code}: v3 errors were axios errors. Errors from the new client are OpenAI.APIError, "
    "with .status, .error (v3's error.response.data.error) and .headers"
)
MOCK_NOTE = (
    "This file mocks v3's Configuration or OpenAIApi. Mock the OpenAI class and its "
    "chat.completions.create (and so on) instead"
)
TYPE_NOTE = "{name} isn't exported by openai 4 or later: use the types under OpenAI.*"
VERSION_NOTE = "openai 7 needs Node.js 22; on Node 22, ^7.0.0 works the same for this code"
