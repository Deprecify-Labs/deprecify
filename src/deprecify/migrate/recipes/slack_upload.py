"""Slack's files.upload is sunset: client.files_upload(channels="C1", ...) ->
client.files_upload_v2(channel="C1", ...), which uses files.getUploadURLExternal and
files.completeUploadExternal. v2 posts to one channel, so only a single literal one moves."""

from __future__ import annotations

import libcst as cst

from deprecify.migrate.recipes.calls_on_lines import MethodRecipe, OnLines
from deprecify.migrate.recipes.pytools import string

UNSUPPORTED = {"filetype"}  # files_upload_v2 has no counterpart


class Upload(OnLines):
    method = "files_upload"

    def fix(self, original: cst.Call, updated: cst.Call) -> cst.Call:
        args = list(updated.args)
        keys = {arg.keyword.value: i for i, arg in enumerate(args) if arg.keyword}
        if keys.keys() & UNSUPPORTED:
            self.context.note(original, "Not changed: files_upload_v2 has no filetype option")
            return updated
        if "channels" in keys:
            channel = string(args[keys["channels"]].value)
            if channel is None or "," in channel:
                self.context.note(original, "Not changed: files_upload_v2 takes one channel; "
                                  "pass it as channel=")  # fmt: skip
                return updated
            index = keys["channels"]
            args[index] = args[index].with_changes(keyword=cst.Name("channel"))
        return self.renamed(updated, "files_upload_v2").with_changes(args=args)


class SlackUploadV2(MethodRecipe):
    id = "slack-files-upload-v2"
    title = "Slack: files_upload to files_upload_v2"
    entries = ("slack-files-upload",)
    transformer = Upload
