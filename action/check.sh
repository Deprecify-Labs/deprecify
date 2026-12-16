#!/usr/bin/env bash
# The Action's check mode: SARIF for code scanning, a job summary, one pull request comment.
set -euo pipefail
# From this checkout, or what DEPRECIFY_SOURCE names: the Marketplace listing repository
# (Deprecify-Labs/deprecify-action) sets it to a PyPI release and ships these same scripts.
kit=()  # a provider's migration kit: TOML data, read by Deprecify, never run
if [[ -n "${INPUT_KIT:-}" ]]; then
  curl --fail --silent --show-error --location --proto '=https' "$INPUT_KIT" -o "$RUNNER_TEMP/kit.toml"
  kit=(--kit "$RUNNER_TEMP/kit.toml")
fi
# Pinned to a release tag (@v0.9.1), the Action's own copy has no git history to read its
# version from, so the tag gives it.
if [[ "${ACTION_REF:-}" =~ ^v([0-9]+\.[0-9]+\.[0-9]+)$ ]]; then
  export SETUPTOOLS_SCM_PRETEND_VERSION="${BASH_REMATCH[1]}"
fi
deprecify() {
  uvx --quiet --from "${DEPRECIFY_SOURCE:-$GITHUB_ACTION_PATH}" deprecify "$@" ${kit[@]+"${kit[@]}"}
}
out="$RUNNER_TEMP"

code=0
args=(check "$INPUT_PATH" --format sarif --output "$out/deprecify.sarif")
[[ -n "$INPUT_FAIL_ON" ]] && args+=(--fail-on "$INPUT_FAIL_ON")
deprecify "${args[@]}" || code=$?
if [[ $code -gt 1 ]]; then exit "$code"; fi  # 2: bad input, not a finding
echo "$code" > "$out/deprecify-exit"

deprecify check "$INPUT_PATH" --format markdown --output "$out/deprecify.md"
cat "$out/deprecify.md" >> "$GITHUB_STEP_SUMMARY"
echo "findings=$(deprecify check "$INPUT_PATH" --json | jq '.findings | length')" >> "$GITHUB_OUTPUT"

if [[ "$INPUT_COMMENT" == "true" && -n "${PR_NUMBER:-}" ]]; then
  marker="<!-- deprecify -->"
  { echo "$marker"; cat "$out/deprecify.md"; } > "$out/comment.md"
  existing=$(gh api "repos/$GITHUB_REPOSITORY/issues/$PR_NUMBER/comments" --paginate \
    --jq ".[] | select(.body | startswith(\"$marker\")) | .id" | awk 'NR == 1') || existing=""
  if [[ -n "$existing" ]]; then
    gh api -X PATCH "repos/$GITHUB_REPOSITORY/issues/comments/$existing" -F "body=@$out/comment.md" \
      > /dev/null || echo "::warning::Deprecify couldn't update its comment (pull-requests: write?)"
  else
    gh pr comment "$PR_NUMBER" --body-file "$out/comment.md" \
      || echo "::warning::Deprecify couldn't comment (pull-requests: write?)"
  fi
fi
