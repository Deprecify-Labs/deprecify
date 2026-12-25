"""Which Python, Node.js and Java a project runs on, and when each stops getting security
updates.

* `data.toml`: the dates, from each project's own page
* `find`:      the files that name a version: .python-version, Dockerfile, workflows, pom.xml
* `versions`:  how each of those writes it
"""

from deprecify.runtimes.find import Runs, find
from deprecify.runtimes.versions import Runtime, runtimes

__all__ = ["Runs", "Runtime", "find", "runtimes"]
