#!/usr/bin/env bash
# The Action's migrate mode: one branch and one pull request per recipe, never merged.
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
cd "$GITHUB_WORKSPACE"

base="${INPUT_BASE:-$(gh repo view --json defaultBranchRef --jq .defaultBranchRef.name)}"
git fetch --quiet origin "$base"
git config user.name "github-actions[bot]"
git config user.email "41898282+github-actions[bot]@users.noreply.github.com"
recipes="$INPUT_RECIPES"
if [[ -z "$recipes" ]]; then
  recipes=$(deprecify migrate "$INPUT_PATH" --json | jq -r '[.changes[].recipes[]] | unique | .[]')
fi
verify=()
[[ "$INPUT_VERIFY" == "true" ]] && verify=(--verify)

urls=()
for recipe in $recipes; do
  branch="deprecify/$recipe"
  body="$RUNNER_TEMP/pr-$recipe.md"
  git checkout --quiet -B "$branch" "origin/$base"
  deprecify migrate "$INPUT_PATH" -r "$recipe" ${verify[@]+"${verify[@]}"} --apply -f markdown -o "$body" \
    || [[ $? -eq 1 ]]  # 1: a change broke a test, and what passed is applied; 2: an error
  if [[ -z "$(git status --porcelain)" ]]; then
    echo "::notice::$recipe: nothing to change, or every change broke a test"
    continue
  fi
  # awk reads the whole list: stopping early would end deprecify with SIGPIPE under pipefail
  title="Deprecify: $(deprecify migrate --list | awk -v id="$recipe" '$0 == id && !done { getline; sub(/^ +/, ""); print; done = 1 }')"
  git add -A
  git commit --quiet -m "$title"
  git push --quiet --force origin "$branch"
  url=$(gh pr list --head "$branch" --state open --json url --jq '.[0].url // empty')
  if [[ -n "$url" ]]; then
    gh pr edit "$url" --title "$title" --body-file "$body" > /dev/null
  else
    url=$(gh pr create --base "$base" --head "$branch" --title "$title" --body-file "$body")
  fi
  urls+=("$url")
done
git checkout --quiet "origin/$base"
echo "pull-requests=${urls[*]:-}" >> "$GITHUB_OUTPUT"
