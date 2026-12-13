from deprecify.scanner.java import scan_source


def sites(source: str):
    return [
        (api.provider, site.line, site.symbol, site.kind)
        for api, site in scan_source(source, "A.java")
    ]


def calls(source: str):
    return [(p, line, symbol) for p, line, symbol, kind in sites(source) if kind != "import"]


OPENAI_IMPORTS = (
    "import com.openai.client.OpenAIClient;\n"
    "import com.openai.client.okhttp.OpenAIOkHttpClient;\n"
    "import com.openai.models.ChatModel;\n"
    "import com.openai.models.chat.completions.ChatCompletionCreateParams;\n"
)


def test_imports_typed_fields_and_builder_chains():
    src = OPENAI_IMPORTS + (
        "class Bot {\n"  # line 5
        "  private final OpenAIClient client = OpenAIOkHttpClient.fromEnv();\n"
        "  String ask() {\n"
        "    var params = ChatCompletionCreateParams.builder()\n"
        '        .model(ChatModel.GPT_4O).addUserMessage("hi").build();\n'
        "    return client.chat().completions().create(params).toString();\n"
        "  }\n"
        "}\n"
    )
    assert [s for s in sites(src) if s[3] == "import"][0] == (
        "openai",
        1,
        "import com.openai.client.OpenAIClient",
        "import",
    )
    assert calls(src) == [
        ("openai", 6, "com.openai.client.okhttp.OpenAIOkHttpClient.fromEnv"),
        (
            "openai",
            8,
            "com.openai.models.chat.completions.ChatCompletionCreateParams.builder()"
            ".model().addUserMessage().build",
        ),
        ("openai", 9, "com.openai.models.ChatModel.GPT_4O"),
        ("openai", 10, "com.openai.client.OpenAIClient().chat().completions().create"),
    ]


def test_var_parameters_and_fields_declared_after_methods():
    src = OPENAI_IMPORTS + (
        "class Svc {\n"
        "  void a(OpenAIClient injected) { injected.models().list(); }\n"
        "  void b() { var c = OpenAIOkHttpClient.fromEnv(); c.files().list(); }\n"
        "  void d() { later.batches().list(); }\n"
        "  private OpenAIClient later;\n"
        "}\n"
    )
    assert calls(src) == [
        ("openai", 6, "com.openai.client.OpenAIClient().models().list"),
        ("openai", 7, "com.openai.client.okhttp.OpenAIOkHttpClient.fromEnv"),
        ("openai", 7, "com.openai.client.okhttp.OpenAIOkHttpClient.fromEnv().files().list"),
        ("openai", 8, "com.openai.client.OpenAIClient().batches().list"),
    ]


def test_local_names_hide_fields():
    src = OPENAI_IMPORTS + (
        "class Svc {\n"
        "  private OpenAIClient client;\n"
        "  int f(String client) { return client.length(); }\n"
        "}\n"
    )
    assert calls(src) == []


def test_fully_qualified_names_static_imports_and_new():
    src = (
        "import static com.stripe.Stripe.apiKey;\n"
        "import com.stripe.param.ChargeCreateParams;\n"
        "class Pay {\n"
        "  void run() throws Exception {\n"
        '    com.stripe.Stripe.apiKey = "sk_test";\n'
        "    com.stripe.model.Charge.create(ChargeCreateParams.builder().build());\n"
        "    var b = new ChargeCreateParams.Builder();\n"
        "  }\n"
        "}\n"
    )
    assert sites(src) == [
        ("stripe", 1, "import static com.stripe.Stripe.apiKey", "import"),
        ("stripe", 2, "import com.stripe.param.ChargeCreateParams", "import"),
        ("stripe", 5, "com.stripe.Stripe.apiKey", "reference"),
        ("stripe", 6, "com.stripe.model.Charge.create", "call"),
        ("stripe", 6, "com.stripe.param.ChargeCreateParams.builder().build", "call"),
        ("stripe", 7, "new com.stripe.param.ChargeCreateParams.Builder", "call"),
    ]


def test_catch_types_exception_variables_and_method_references():
    src = (
        "import com.stripe.exception.CardException;\n"
        "import com.stripe.model.Charge;\n"
        "class Pay {\n"
        "  void run(java.util.List<String> ids) {\n"
        "    try { ids.forEach(Charge::retrieve); }\n"
        "    catch (CardException | IllegalStateException e) { log(e.getDeclineCode()); }\n"
        "  }\n"
        "}\n"
    )
    assert calls(src) == [
        ("stripe", 5, "com.stripe.model.Charge.retrieve"),
        ("stripe", 6, "com.stripe.exception.CardException"),
        ("stripe", 6, "com.stripe.exception.CardException().getDeclineCode"),
    ]


def test_wildcard_imports_resolve_only_when_unambiguous():
    one_sdk = (
        "import com.stripe.model.*;\n"
        "import java.util.*;\n"
        "class A<T> { void f(List<T> xs) { Charge.create(null); Map.of(); T.class.getName(); } }\n"
    )
    assert sites(one_sdk) == [
        ("stripe", 1, "import com.stripe.model.*", "import"),
        ("stripe", 3, "com.stripe.model.Charge.create", "call"),
    ]
    other_wildcard = (
        "import com.stripe.model.*;\n"
        "import org.junit.*;\n"
        "class A { void f() { Charge.create(null); } }\n"
    )
    assert sites(other_wildcard) == [("stripe", 1, "import com.stripe.model.*", "import")]
    jdk_security = (
        "import com.amazonaws.services.s3.model.*;\n"
        "import java.security.*;\n"
        "class A { void f(KeyPairGenerator g) { g.generateKeyPair(); } }\n"
    )
    assert [s for s in sites(jdk_security) if s[3] != "import"] == []
    two_sdks = (
        "import com.stripe.model.*;\n"
        "import com.stripe.param.*;\n"
        "class A { void f() { Charge.create(null); } }\n"
    )
    assert [s for s in sites(two_sdks) if s[3] != "import"] == []


def test_call_followed_by_field_access_is_still_recorded():
    src = (
        "import dev.langchain4j.data.embedding.Embedding;\n"
        "class A { void f(Embedding e) { int n = e.vector().length; } }\n"
    )
    assert calls(src) == [("langchain4j", 2, "dev.langchain4j.data.embedding.Embedding().vector")]


def test_lambdas_for_each_try_with_resources_records_and_anonymous_classes():
    src = (
        "import com.openai.client.OpenAIClient;\n"
        "import com.openai.models.files.FileObject;\n"
        "import software.amazon.awssdk.services.s3.S3Client;\n"
        "record Deps(OpenAIClient ai) {\n"
        "  void a(java.util.List<FileObject> files) {\n"
        "    for (FileObject f : files) { f.filename(); }\n"
        "    try (S3Client s3 = S3Client.create()) { s3.listBuckets(); }\n"
        "    Runnable r = () -> ai.models().list();\n"
        "    new Thread(new Runnable() { public void run() { ai.files().list(); } });\n"
        "  }\n"
        "}\n"
    )
    assert calls(src) == [
        ("openai", 6, "com.openai.models.files.FileObject().filename"),
        ("aws", 7, "software.amazon.awssdk.services.s3.S3Client.create"),
        ("aws", 7, "software.amazon.awssdk.services.s3.S3Client().listBuckets"),
        ("openai", 8, "com.openai.client.OpenAIClient().models().list"),
        ("openai", 9, "com.openai.client.OpenAIClient().files().list"),
    ]


def test_legacy_aws_sdk_is_its_own_provider():
    src = (
        "import com.amazonaws.services.s3.AmazonS3ClientBuilder;\n"
        "class A { void f() { AmazonS3ClientBuilder.defaultClient().listBuckets(); } }\n"
    )
    assert calls(src) == [
        (
            "aws-sdk-java-v1",
            2,
            "com.amazonaws.services.s3.AmazonS3ClientBuilder.defaultClient().listBuckets",
        )
    ]


def test_raw_http_calls():
    src = (
        "class Http {\n"
        '  private static final String STRIPE = "https://api.stripe.com/v1";\n'
        "  void run() {\n"
        '    HttpRequest.newBuilder(URI.create(STRIPE + "/charges")).build();\n'
        '    rest.postForObject("https://api.openai.com/v1/chat/completions", body, T.class);\n'
        '    webClient.post().uri("https://api.anthropic.com/v1/messages").retrieve();\n'
        '    new HttpGet("https://api.github.com/repos/x/y?page=2");\n'
        '    log.info("https://api.openai.com/v1/models");\n'
        '    URI.create("https://api.stripe.com.example.org/v1");\n'
        "  }\n"
        "}\n"
    )
    assert [(p, line, s) for p, line, s, kind in sites(src) if kind == "http"] == [
        ("stripe", 4, "HTTP https://api.stripe.com/v1/charges"),
        ("openai", 5, "POST https://api.openai.com/v1/chat/completions"),
        ("anthropic", 6, "POST https://api.anthropic.com/v1/messages"),
        ("github", 7, "GET https://api.github.com/repos/x/y"),
    ]


def test_broken_java_still_gives_what_can_be_read():
    src = (
        "import com.twilio.Twilio;\nclass A { void f() { Twilio.init(sid, token); }\n  void g( {\n"
    )
    assert calls(src) == [("twilio", 2, "com.twilio.Twilio.init")]


def test_declared_types_win_and_object_methods_are_not_sdk_uses():
    """Found by the benchmark: plain Java values were tracked as SDK objects."""
    src = OPENAI_IMPORTS + (
        "class A {\n"
        "  void f(OpenAIClient client, java.util.List<String> ids) {\n"
        "    String text = client.models().list().toString();\n"
        "    text.substring(1);\n"
        "    java.util.List<Object> items = client.files().list().data();\n"
        "    items.forEach(System.out::println);\n"
        "    var inferred = client.batches();\n"
        "    inferred.list();\n"
        "    try { } catch (com.openai.errors.OpenAIException e) {\n"
        "      e.printStackTrace(); e.getMessage(); }\n"
        "  }\n"
        "}\n"
    )
    assert calls(src) == [
        ("openai", 7, "com.openai.client.OpenAIClient().models().list"),
        ("openai", 9, "com.openai.client.OpenAIClient().files().list().data"),
        ("openai", 11, "com.openai.client.OpenAIClient().batches"),
        ("openai", 12, "com.openai.client.OpenAIClient().batches().list"),
        ("openai", 13, "com.openai.errors.OpenAIException"),
    ]


def test_same_package_classes_and_instanceof_patterns():
    """Found by the benchmark: Azure's samples sit inside the SDK's own package."""
    src = (
        "package com.azure.storage.blob;\n"
        "import software.amazon.awssdk.services.s3.model.S3Exception;\n"
        "class Snippets {\n"
        "  private BlobClient client;\n"
        "  void f(Throwable t) {\n"
        "    client.exists();\n"
        "    if (t instanceof S3Exception s3) { s3.awsErrorDetails(); }\n"
        "  }\n"
        "}\n"
    )
    assert calls(src) == [
        ("azure-storage-blob", 6, "com.azure.storage.blob.BlobClient().exists"),
        ("aws", 7, "software.amazon.awssdk.services.s3.model.S3Exception"),
        ("aws", 7, "software.amazon.awssdk.services.s3.model.S3Exception().awsErrorDetails"),
    ]


def test_explicit_wildcard_wins_over_the_files_own_package():
    """Found by the benchmark: SDK examples in com.anthropic.example lost their wildcard."""
    src = (
        "package com.anthropic.example;\n"
        "import com.anthropic.models.messages.batches.*;\n"
        "class A { void f() { BatchCreateParams.builder().build(); } }\n"
    )
    assert calls(src) == [
        ("anthropic", 3, "com.anthropic.models.messages.batches.BatchCreateParams.builder().build")
    ]


LAMBDA_IMPORTS = (
    "import com.azure.storage.blob.BlobAsyncClient;\n"  # 1
    "import com.azure.storage.blob.BlobContainerClient;\n"  # 2
    "import com.azure.storage.blob.models.BlobItem;\n"  # 3
    "import software.amazon.awssdk.services.s3.S3Client;\n"  # 4
    "import software.amazon.awssdk.services.s3.model.ListObjectsV2Response;\n"  # 5
    "import dev.langchain4j.store.embedding.EmbeddingMatch;\n"  # 6
    "import dev.langchain4j.data.segment.TextSegment;\n"  # 7
)


def test_lambdas_on_sdk_results_get_the_delivered_value():
    src = LAMBDA_IMPORTS + (
        "class A {\n"  # 8
        "  void f(BlobAsyncClient client, S3Client s3) {\n"  # 9
        "    client.getProperties().subscribe(r -> System.out.println(r.getBlobType()),\n"  # 10
        "        error -> error.getMessage());\n"  # 11
        '    s3.putObject(b -> b.bucket("x").key("y"), body);\n'  # 12
        "  }\n"
        "}\n"
    )
    blob, s3 = "com.azure.storage.blob.BlobAsyncClient()", "software.amazon.awssdk.services.s3"
    assert calls(src) == [
        ("azure-storage-blob", 10, f"{blob}.getProperties"),
        ("azure-storage-blob", 10, f"{blob}.getProperties()[].getBlobType"),
        ("aws", 12, f"{s3}.S3Client().putObject"),
        ("aws", 12, f"{s3}.S3Client().putObject(λ).bucket().key"),
    ]


def test_typed_containers_give_typed_elements():
    src = LAMBDA_IMPORTS + (
        "import com.openai.core.http.StreamResponse;\n"  # 8
        "import com.openai.models.chat.completions.ChatCompletionChunk;\n"  # 9
        "class A {\n"  # 10
        "  void f(java.util.List<EmbeddingMatch<TextSegment>> matches,\n"  # 11
        "         java.util.concurrent.CompletableFuture<ListObjectsV2Response> future,\n"  # 12
        "         StreamResponse<ChatCompletionChunk> stream) {\n"  # 13
        "    matches.forEach(m -> m.score());\n"  # 14
        "    matches.get(0).embedded().text();\n"  # 15
        "    for (var m : matches) { m.embeddingId(); }\n"  # 16
        "    future.thenAccept(r -> r.contents());\n"  # 17
        "    matches.stream().filter(m -> m.score() > 0.5).count();\n"  # 18
        "    stream.stream().forEach(chunk -> chunk.choices());\n"  # 19
        "    matches.size();\n"  # 20
        "  }\n"
        "}\n"
    )
    match = "dev.langchain4j.store.embedding.EmbeddingMatch()"
    assert calls(src) == [
        ("langchain4j", 14, f"{match}.score"),
        ("langchain4j", 15, f"{match}.embedded().text"),
        ("langchain4j", 16, f"{match}.embeddingId"),
        ("aws", 17, "software.amazon.awssdk.services.s3.model.ListObjectsV2Response().contents"),
        ("langchain4j", 18, f"{match}.score"),
        ("openai", 19, "com.openai.core.http.StreamResponse().stream"),
        ("openai", 19, "com.openai.models.chat.completions.ChatCompletionChunk().choices"),
    ]


def test_plain_java_values_from_sdk_calls_are_not_sdk_uses():
    """Guards for lambda parameters: unknown element types may be plain Java values."""
    src = LAMBDA_IMPORTS + (
        "class A {\n"  # 8
        "  void f(BlobContainerClient client) {\n"  # 9
        "    client.listBlobs().stream().map(BlobItem::getName)\n"  # 10
        "        .forEach(name -> name.toUpperCase());\n"  # 11
        "    client.listBlobNames().forEach(name -> name.length());\n"  # 12
        "    client.getProperties().getMetadata().size();\n"  # 13
        "    var tags = client.getTags();\n"  # 14
        '    tags.get("k");\n'  # 15
        "  }\n"
        "}\n"
    )
    blob = "com.azure.storage.blob"
    assert calls(src) == [
        ("azure-storage-blob", 10, f"{blob}.BlobContainerClient().listBlobs"),
        ("azure-storage-blob", 10, f"{blob}.models.BlobItem.getName"),
        ("azure-storage-blob", 12, f"{blob}.BlobContainerClient().listBlobNames"),
        ("azure-storage-blob", 13, f"{blob}.BlobContainerClient().getProperties().getMetadata"),
        ("azure-storage-blob", 14, f"{blob}.BlobContainerClient().getTags"),
    ]


def test_sdk_call_before_container_methods_is_recorded():
    """Found by the benchmark: streamResponse.stream().flatMap(...) recorded nothing."""
    src = (
        "import com.anthropic.core.http.StreamResponse;\n"
        "import com.anthropic.models.messages.RawMessageStreamEvent;\n"
        "class A {\n"
        "  void f(StreamResponse<RawMessageStreamEvent> streamResponse) {\n"
        "    streamResponse.stream()\n"
        "        .flatMap(event -> event.contentBlockDelta().stream())\n"
        "        .forEach(text -> System.out.print(text));\n"
        "  }\n"
        "}\n"
    )
    assert calls(src) == [
        ("anthropic", 5, "com.anthropic.core.http.StreamResponse().stream"),
        ("anthropic", 6, "com.anthropic.models.messages.RawMessageStreamEvent().contentBlockDelta"),
    ]


def test_container_accessors_and_byte_buffers_are_plain_java():
    """Found by the benchmark: future.join() and ByteBuffer.array() were recorded."""
    src = (
        "import dev.langchain4j.model.chat.response.ChatResponse;\n"
        "import dev.langchain4j.store.embedding.EmbeddingStore;\n"
        "import com.azure.storage.blob.BlobAsyncClient;\n"
        "class A {\n"
        "  void f(java.util.concurrent.CompletableFuture<ChatResponse> future,\n"
        "         EmbeddingStore<String> store, BlobAsyncClient client) {\n"
        "    future.join();\n"
        "    future.join().aiMessage();\n"
        "    store.search(request).matches();\n"
        "    client.download().subscribe(piece -> out.write(piece.array()));\n"
        "  }\n"
        "}\n"
    )
    assert [symbol for _, _, symbol in calls(src)] == [
        "dev.langchain4j.model.chat.response.ChatResponse().aiMessage",
        "dev.langchain4j.store.embedding.EmbeddingStore().search().matches",
        "com.azure.storage.blob.BlobAsyncClient().download",
    ]
