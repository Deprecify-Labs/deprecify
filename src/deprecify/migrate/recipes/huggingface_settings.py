"""huggingface_hub 1.0 removed update_repo_visibility: update_repo_visibility(repo, True)
-> update_repo_settings(repo, private=True). `private` is keyword-only in the new method."""

from __future__ import annotations

import libcst as cst

from deprecify.migrate.recipes.calls_on_lines import MethodRecipe, OnLines

EQUAL = cst.AssignEqual(cst.SimpleWhitespace(""), cst.SimpleWhitespace(""))


class Settings(OnLines):
    method = "update_repo_visibility"

    def fix(self, original: cst.Call, updated: cst.Call) -> cst.Call:
        args = list(updated.args)
        positional = [i for i, arg in enumerate(args) if not arg.keyword and not arg.star]
        if len(positional) >= 2:  # (repo_id, private)
            index = positional[1]
            args[index] = args[index].with_changes(keyword=cst.Name("private"), equal=EQUAL)
        return self.renamed(updated, "update_repo_settings").with_changes(args=args)

    def leave_ImportFrom(self, original: cst.ImportFrom, updated: cst.ImportFrom):
        if isinstance(updated.names, cst.ImportStar):
            return updated
        names = [
            alias.with_changes(name=cst.Name("update_repo_settings"))
            if getattr(alias.name, "value", "") == self.method else alias
            for alias in updated.names
        ]  # fmt: skip
        return updated.with_changes(names=names)


class HuggingFaceRepoSettings(MethodRecipe):
    id = "huggingface-repo-settings"
    title = "huggingface_hub 1.0: update_repo_visibility to update_repo_settings"
    entries = ("huggingface-hub-v1-removals",)
    transformer = Settings
