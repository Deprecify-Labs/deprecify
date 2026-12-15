"""openai 0.x -> 1.x: module classes become client calls, responses become objects, and
openai.error's classes move to the top level. Tests that mock 0.x names follow along."""

from __future__ import annotations

from deprecify.migrate.recipe import PythonRecipe
from deprecify.migrate.recipes.openai_v1.calls import Calls
from deprecify.migrate.recipes.openai_v1.errors import Errors
from deprecify.migrate.recipes.openai_v1.responses import Responses
from deprecify.migrate.recipes.openai_v1.testing import TARGET, Testing


class OpenAIv1(PythonRecipe):
    id = "openai-python-v1"
    title = "openai 0.x to 1.x: client calls, response objects, errors and test mocks"
    entries = ("openai-python-v1-module-api", "openai-engines-search-answers-classifications")
    requirement = ("openai", ">=1,<2.34")  # 2.34 rejects the empty key a client is made with

    def wants(self, text: str) -> bool:
        return "openai" in text

    def also(self, text: str) -> bool:
        """Tests that patch 0.x names by string, and code that sets the key while running."""
        return bool(TARGET.search(text)) or "openai.api_key" in text

    def transformers(self):
        return [Errors, Calls, Responses, Testing]
