"""Code hosting, issue tracking and observability APIs."""

from deprecify.known_apis.model import DEVTOOLS as C
from deprecify.known_apis.model import mvn, npm, provider, py

# fmt: off
PROVIDERS = (
    provider("github", "GitHub", C, "https://api.github.com", "https://github.blog/changelog/"),
    provider("gitlab", "GitLab", C, "https://gitlab.com/api",
             "https://docs.gitlab.com/update/deprecations/"),
    provider("atlassian", "Atlassian (Jira, Confluence)", C, "https://api.atlassian.com",
             "https://developer.atlassian.com/changelog/"),
    provider("linear", "Linear", C, "https://api.linear.app", "https://linear.app/changelog"),
    provider("datadog", "Datadog", C, "https://api.datadoghq.com https://api.datadoghq.eu"),
    provider("pagerduty", "PagerDuty", C, "https://api.pagerduty.com"),
)

APIS = (
    py("github", "PyGithub", "github"),
    npm("github", "@octokit/rest"),
    npm("github", "octokit"),
    npm("github", "@octokit/core"),
    mvn("github", "org.kohsuke:github-api", "org.kohsuke.github"),
    py("gitlab", "python-gitlab", "gitlab"),
    npm("gitlab", "@gitbeaker/rest"),
    py("atlassian", "jira", "jira"),
    py("atlassian", "atlassian-python-api", "atlassian"),
    npm("atlassian", "jira.js"),
    npm("linear", "@linear/sdk"),
    py("datadog", "datadog-api-client", "datadog_api_client"),
    npm("datadog", "@datadog/datadog-api-client"),
    mvn("datadog", "com.datadoghq:datadog-api-client", "com.datadog.api"),
)
# fmt: on
