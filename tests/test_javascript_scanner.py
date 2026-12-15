from deprecify.scanner.javascript import scan_source


def sites(source: str, file: str = "app.ts"):
    return [
        (api.provider, site.line, site.symbol, site.kind) for api, site in scan_source(source, file)
    ]


def calls(source: str, file: str = "app.ts"):
    return [(p, line, symbol) for p, line, symbol, kind in sites(source, file) if kind != "import"]


def test_default_import_and_client_calls():
    src = (
        'import OpenAI from "openai";\n'
        "const client = new OpenAI();\n"
        'await client.chat.completions.create({ model: "gpt-4o" });\n'
    )
    assert sites(src) == [
        ("openai", 1, 'import "openai"', "import"),
        ("openai", 2, "new openai", "call"),
        ("openai", 3, "openai().chat.completions.create", "call"),
    ]


def test_named_namespace_and_aliased_imports():
    src = (
        'import { Configuration, OpenAIApi as Api } from "openai";\n'
        'import * as AWS from "aws-sdk";\n'
        "const api = new Api(new Configuration({}));\n"
        "api.createChatCompletion({});\n"
        "new AWS.S3().getObject({});\n"
    )
    assert calls(src) == [
        ("openai", 3, "new openai.OpenAIApi"),
        ("openai", 3, "new openai.Configuration"),
        ("openai", 4, "openai.OpenAIApi().createChatCompletion"),
        ("aws-sdk-js-v2", 5, "aws-sdk.S3().getObject"),
    ]


def test_require_destructuring_and_dynamic_import():
    src = (
        'const Stripe = require("stripe");\n'
        'const { S3Client: S3, GetObjectCommand } = require("@aws-sdk/client-s3");\n'
        'const Anthropic = require("@anthropic-ai/sdk").default;\n'
        'const { default: Groq } = await import("groq-sdk");\n'
        "new Stripe(key).charges.create({});\n"
        "new S3({}).send(new GetObjectCommand({}));\n"
        "new Anthropic().messages.create({});\n"
        "new Groq().chat.completions.create({});\n"
    )
    assert [s for s in sites(src) if s[3] == "import"] == [
        ("stripe", 1, 'require("stripe")', "import"),
        ("aws", 2, 'require("@aws-sdk/client-s3")', "import"),
        ("anthropic", 3, 'require("@anthropic-ai/sdk")', "import"),
        ("groq", 4, 'import("groq-sdk")', "import"),
    ]
    assert calls(src) == [
        ("stripe", 5, "stripe().charges.create"),
        ("aws", 6, "@aws-sdk/client-s3.S3Client().send"),
        ("aws", 6, "new @aws-sdk/client-s3.GetObjectCommand"),
        ("anthropic", 7, "@anthropic-ai/sdk().messages.create"),
        ("groq", 8, "groq-sdk().chat.completions.create"),
    ]


def test_typescript_import_require_and_reexport():
    src = (
        'import Stripe = require("stripe");\n'
        'export { toFile } from "openai";\n'
        'import type { ChatCompletion } from "openai/resources";\n'
        "const s = new Stripe(k);\n"
    )
    assert sites(src) == [
        ("stripe", 1, 'import "stripe"', "import"),
        ("openai", 2, 'export from "openai"', "import"),
        ("openai", 3, 'import "openai/resources"', "import"),
        ("stripe", 4, "new stripe", "call"),
    ]


def test_class_members_fields_and_parameter_properties():
    src = (
        'import OpenAI from "openai";\n'
        'import Stripe from "stripe";\n'
        "class Service {\n"
        "  ai = new OpenAI();\n"
        "  constructor(private readonly stripe: Stripe) {}\n"
        "  async run() {\n"
        "    await this.ai.models.list();\n"
        "    await this.stripe.charges.create({});\n"
        "    return this.cache.create();\n"
        "  }\n"
        "  onEvent = async () => this.ai.files.list();\n"
        "}\n"
    )
    assert calls(src) == [
        ("openai", 4, "new openai"),
        ("openai", 7, "openai().models.list"),
        ("stripe", 8, "stripe().charges.create"),
        ("openai", 11, "openai().files.list"),
    ]


def test_this_assignment_in_any_method_and_constructor_injection():
    src = (
        'import OpenAI from "openai";\n'
        "class Bot {\n"
        "  reply() { return this.client.responses.create({}); }\n"
        "  constructor(client: OpenAI) { this.client = client; }\n"
        "}\n"
    )
    assert calls(src) == [("openai", 3, "openai().responses.create")]


def test_type_annotations_and_late_binding():
    src = (
        'import OpenAI from "openai";\n'
        "function a(c: OpenAI | null) { return c?.models.list(); }\n"
        "function b() { return shared.embeddings.create({}); }\n"
        "const shared = new OpenAI();\n"
    )
    assert calls(src) == [
        ("openai", 2, "openai().models.list"),
        ("openai", 3, "openai().embeddings.create"),
        ("openai", 4, "new openai"),
    ]


def test_shadowing_and_rebinding_stop_tracking():
    src = (
        'import OpenAI from "openai";\n'
        "let client = new OpenAI();\n"
        "function f(client) { return client.chat.completions.create({}); }\n"
        "const g = (OpenAI) => new OpenAI();\n"
        "client = makeOther();\n"
        "client.chat.completions.create({});\n"
    )
    assert calls(src) == [("openai", 2, "new openai")]


def test_null_placeholder_keeps_client():
    src = (
        'import OpenAI from "openai";\n'
        "let client = new OpenAI();\n"
        "client = null;\n"
        "client.models.list();\n"
    )
    assert calls(src)[-1] == ("openai", 4, "openai().models.list")


def test_chain_is_one_call_and_promise_methods_are_ignored():
    src = (
        'import OpenAI from "openai";\n'
        "const c = new OpenAI();\n"
        "c.chat.completions.create({}).then((r) => r).catch(console.error);\n"
        "const r = await c.files.create({}).withResponse();\n"
        "(await c.batches.create({})).id;\n"
    )
    assert calls(src) == [
        ("openai", 2, "new openai"),
        ("openai", 3, "openai().chat.completions.create"),
        ("openai", 4, "openai().files.create().withResponse"),
        ("openai", 5, "openai().batches.create"),
    ]


def test_references_instanceof_static_members_and_extends():
    src = (
        'import Stripe from "stripe";\n'
        'import OpenAI, { APIError } from "openai";\n'
        "try {} catch (e) {\n"
        "  if (e instanceof Stripe.errors.StripeCardError) {}\n"
        "  if (e instanceof APIError) {}\n"
        "}\n"
        "class MyClient extends OpenAI {}\n"
    )
    assert calls(src) == [
        ("stripe", 4, "stripe.errors.StripeCardError"),
        ("openai", 5, "openai.APIError"),
        ("openai", 7, "openai"),
    ]


def test_raw_http_calls():
    src = (
        'const BASE = process.env.STRIPE_API ?? "https://api.stripe.com/v1";\n'
        'await fetch(`${BASE}/refunds`, { method: "post" });\n'
        'await fetch("https://api.openai.com/v1/models?limit=5");\n'
        'axios.post("https://api.anthropic.com/v1/messages", body);\n'
        'const http = axios.create({ baseURL: "https://api.github.com" });\n'
        'new URL("/v1/messages", "https://api.anthropic.com");\n'
        'console.log("https://api.openai.com/v1/models");\n'
        'fetch("https://api.stripe.com.evil.example/v1");\n'
    )
    assert [(p, line, s) for p, line, s, kind in sites(src) if kind == "http"] == [
        ("stripe", 2, "POST https://api.stripe.com/v1/refunds"),
        ("openai", 3, "GET https://api.openai.com/v1/models"),
        ("anthropic", 4, "POST https://api.anthropic.com/v1/messages"),
        ("github", 5, "HTTP https://api.github.com"),
        ("anthropic", 6, "HTTP https://api.anthropic.com/v1/messages"),
    ]


def test_this_base_url_in_class():
    src = (
        "class Api {\n"
        '  base = "https://api.openai.com/v1";\n'
        "  list() { return fetch(this.base + '/models'); }\n"
        "}\n"
    )
    assert calls(src) == [("openai", 3, "GET https://api.openai.com/v1/models")]


def test_subpaths_match_but_lookalike_packages_do_not():
    src = (
        'import { toFile } from "openai/uploads";\n'
        'import { OpenAIStream } from "openai-edge";\n'
        'import express from "express";\n'
        'import "openai/shims/node";\n'
    )
    assert [s[2] for s in sites(src)] == ['import "openai/uploads"', 'import "openai/shims/node"']


def test_javascript_jsx_and_tsx_files():
    jsx = (
        'import { Octokit } from "@octokit/rest";\n'
        "const gh = new Octokit();\n"
        "export const App = () => <button onClick={() => gh.repos.get({})}>Go</button>;\n"
    )
    assert calls(jsx, "App.jsx") == [
        ("github", 2, "new @octokit/rest.Octokit"),
        ("github", 3, "@octokit/rest.Octokit().repos.get"),
    ]
    assert calls(jsx, "App.tsx") == calls(jsx, "App.jsx")


def test_commonjs_module_file_and_broken_syntax_still_scanned():
    src = (
        'const twilio = require("twilio");\n'
        "const c = twilio(sid, token);\n"
        "c.messages.create({});\n"
        "function (\n"
    )
    assert calls(src, "notify.cjs") == [
        ("twilio", 2, "twilio"),
        ("twilio", 3, "twilio().messages.create"),
    ]


def test_compiled_typescript_call_idiom():
    src = 'const openai_1 = require("openai");\n(0, openai_1.toFile)(buffer);\n'
    assert calls(src, "dist.js") == [("openai", 2, "openai.toFile")]


def test_builtin_error_properties_and_prototype():
    """Found by the benchmark: `err.name = ...` was recorded as an SDK reference."""
    src = (
        'import { S3Client, S3ServiceException } from "@aws-sdk/client-s3";\n'
        "const err = new S3ServiceException({});\n"
        'err.name = "NoSuchBucket";\n'
        'err.$fault = "server";\n'
        'vi.spyOn(S3Client.prototype, "send");\n'
    )
    assert calls(src) == [
        ("aws", 2, "new @aws-sdk/client-s3.S3ServiceException"),
        ("aws", 4, "@aws-sdk/client-s3.S3ServiceException().$fault"),
        ("aws", 5, "@aws-sdk/client-s3.S3Client"),
    ]


def test_constructor_locals_and_getters():
    """Found by the benchmark: anything-llm creates clients this way."""
    src = (
        "class Provider {\n"
        "  constructor() {\n"
        '    const OpenAI = require("openai");\n'
        "    const client = new OpenAI({});\n"
        "    this._client = client;\n"
        "  }\n"
        "  get client() { return this._client; }\n"
        "  run() { return this.client.chat.completions.create({}); }\n"
        "}\n"
    )
    assert calls(src)[-1] == ("openai", 8, "openai().chat.completions.create")


def test_typescript_qualified_types_are_references():
    src = (
        'import Anthropic from "@anthropic-ai/sdk";\n'
        "type Event = Anthropic.Beta.BetaWebhookEvent;\n"
        "function reply(e: Anthropic.Messages.Message): Anthropic.Usage {}\n"
        "let c: Anthropic;\n"
    )
    assert calls(src) == [
        ("anthropic", 2, "@anthropic-ai/sdk.Beta.BetaWebhookEvent"),
        ("anthropic", 3, "@anthropic-ai/sdk.Messages.Message"),
        ("anthropic", 3, "@anthropic-ai/sdk.Usage"),
    ]


def test_javascript_builtins_on_sdk_values_are_not_sdk_uses():
    """Found in the Phase 8 benchmark: `choices.map(...)` and `response.arrayBuffer()`."""
    found = {symbol for _, _, symbol in calls(
        'import OpenAI from "openai";\nimport { createClient } from "@supabase/supabase-js";\n'
        'import { GoogleGenerativeAI } from "@google/generative-ai";\n'
        "const client = new OpenAI();\nconst supabase = createClient('u', 'k');\n"
        "const r = await client.chat.completions.create({});\nr.choices.map((c) => c.message);\n"
        "const s = await client.audio.speech.create({});\nawait s.arrayBuffer();\n"
        "const stream = client.chat.completions.stream({});\nconst [a, b] = stream.tee();\n"
        "stream.toReadableStream().pipeThrough(t);\n"
        "supabase.from('t').select().filter('id', 'eq', 1);\n"
        "const g = new GoogleGenerativeAI('k').getGenerativeModel({ model: 'm' });\n"
        "const out = await g.generateContent('hi');\nout.response.text();\n"
    )}  # fmt: skip
    assert not any(symbol.endswith((".map", ".arrayBuffer", ".pipeThrough")) for symbol in found)
    assert "openai().chat.completions.stream().tee" in found  # the SDK's own stream method
    assert "@supabase/supabase-js.createClient().from().select().filter" in found
    assert any(symbol.endswith("generateContent().response.text") for symbol in found)


def test_typescript_import_types_count_as_imports():
    found = sites("type C = import('openai').OpenAI;\nlet x: import('stripe').Stripe;\n", "a.ts")
    assert {(line, symbol) for _, line, symbol, kind in found if kind == "import"} >= {
        (1, 'import("openai")')
    }
