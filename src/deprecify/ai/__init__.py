"""AI fixes for what no recipe covers, opt-in: `deprecify migrate --verify --allow-llm`.

* `model`:    Claude through the Anthropic SDK, with the user's own key or sign-in
* `budget`:   a limit per run and per month, each fix priced at its most before it is sent
* `keys`:     the key, kept in the operating system's keychain
* `prompt`:   what is asked (the notice and one function), and how the reply is read
* `patch`:    put the rewritten function back, and check the file still parses
* `fallback`: which findings to ask about, one function per file

A fix is only applied after `deprecify.verify` has run the project's tests with it.
"""
