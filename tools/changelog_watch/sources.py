"""Where the watcher reads each provider, when the page people read doesn't work for a program.

Many deprecation pages only fill in their text with JavaScript; a program that reads the HTML
sees nothing. For those, the watcher reads a plain copy of the same information instead. The
page people read (the registry's `changelog`) is still the one the report links to.
"""

from __future__ import annotations

READ_FROM = {
    # Google publishes a plain-text copy of every Gemini API docs page.
    "google-genai": "https://ai.google.dev/gemini-api/docs/deprecations.md.txt",
    "google-generativeai": "https://ai.google.dev/gemini-api/docs/deprecations.md.txt",
    # The source file the GitLab docs page is built from.
    "gitlab": "https://gitlab.com/gitlab-org/gitlab/-/raw/master/doc/update/deprecations.md",
    # The Graph API's versions page, at its older address, still serves plain HTML.
    "meta-graph": "https://developers.facebook.com/docs/graph-api/changelog/versions",
    # AWS announces SDK end-of-support on its developer blog; the retired SDKs say so in
    # their READMEs.
    "aws": "https://aws.amazon.com/blogs/developer/feed/",
    "aws-sdk-java-v1": "https://raw.githubusercontent.com/aws/aws-sdk-java/master/README.md",
    "aws-sdk-js-v2": "https://raw.githubusercontent.com/aws/aws-sdk-js/master/README.md",
}

# No program-readable copy exists: someone looks at these by hand. Reported, but not as broken.
BY_HAND = {
    "adyen": "its release notes load from a server after the page opens",
}


def source(name: str, changelog: str) -> str:
    return READ_FROM.get(name, changelog)
