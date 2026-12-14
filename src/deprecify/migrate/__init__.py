"""`deprecify migrate`: fix the code that `check` finds, with tested recipes.

* `model`:    what a migration reports: changed files, and notes for a person
* `recipe`:   what a recipe is: the knowledge-base entries it fixes, and a rewrite
* `engine`:   `migrate()`: run `check`, give each recipe the files its entries flag
* `manifests`: move a requirement to the version a recipe's code needs
* `writer`:   `apply()`: write the changes, skipping files edited since they were read
* `recipes/`: the recipes, each with before/after fixtures in tests/recipes/

Rewrites go through LibCST, so formatting and comments stay as they were. Nothing is
written unless `apply()` is called, and a file that changed since it was read is skipped.
"""

from deprecify.migrate.engine import migrate
from deprecify.migrate.model import FileChange, MigrationReport, Note
from deprecify.migrate.recipes import RECIPES, recipe
from deprecify.migrate.writer import apply

__all__ = ["RECIPES", "FileChange", "MigrationReport", "Note", "apply", "migrate", "recipe"]
