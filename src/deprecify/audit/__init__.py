"""`audit()`: a health check of a repository, and one list of everything wrong with it.

* `problem`:   the one shape every kind of problem has
* `score`:     the health score out of 100
* `parts`:     own code, tests, examples or docs
* `shutdowns`: deprecations as problems
* `services`:  what the code talks to, and every date in order
* `choices`:   deprecify.toml, with what a team skips and ignores; `choices_edit` writes it
* `saved`:     one entry a day on this computer, for History
* `repo`:      name, branch and commit, read from .git without running git
* `engine`:    `audit()` itself
* `report`:    the JSON that the dashboard reads
"""

from deprecify.audit.engine import Audit, audit
from deprecify.audit.problem import KINDS, SEVERITIES, Place, Problem
from deprecify.audit.report import to_dict

__all__ = ["KINDS", "SEVERITIES", "Audit", "Place", "Problem", "audit", "to_dict"]
