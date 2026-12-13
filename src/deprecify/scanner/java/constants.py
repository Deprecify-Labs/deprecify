"""Names the Java scanner treats specially: URL-taking methods and class-like nodes."""

from __future__ import annotations

# Method names whose first argument is often a URL, and the HTTP method they imply.
URL_METHODS = {
    "create": "HTTP",  # URI.create
    "uri": "HTTP",  # WebClient
    "url": "HTTP",  # OkHttp Request.Builder
    "baseUrl": "HTTP",  # WebClient.builder(), Retrofit
    "newBuilder": "HTTP",  # HttpRequest.newBuilder(URI)
    "fromHttpUrl": "HTTP",
    "fromUriString": "HTTP",
    "getForObject": "GET",
    "getForEntity": "GET",
    "postForObject": "POST",
    "postForEntity": "POST",
    "postForLocation": "POST",
    "put": "PUT",
    "patchForObject": "PATCH",
    "delete": "DELETE",
    "exchange": "HTTP",
}
URL_TYPES = {
    "URI": "HTTP",
    "URL": "HTTP",
    "HttpGet": "GET",
    "HttpPost": "POST",
    "HttpPut": "PUT",
    "HttpPatch": "PATCH",
    "HttpDelete": "DELETE",
    "HttpHead": "HEAD",
}


CLASS_LIKE = {
    "class_declaration",
    "interface_declaration",
    "enum_declaration",
    "record_declaration",
    "annotation_type_declaration",
}
