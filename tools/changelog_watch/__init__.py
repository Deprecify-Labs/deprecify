"""Watch providers' deprecation pages and report what changed since the last run.

Only facts are kept: the dates, model IDs and API paths each page mentions, stored
in watch/facts/<provider>.json. A new fact (a sunset date, a model ID) is the signal
that the knowledge base may need an entry. A person reviews every change: nothing
here edits the knowledge base itself.
"""
