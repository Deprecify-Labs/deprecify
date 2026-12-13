"""CRM, productivity, documents and accounting APIs."""

from deprecify.known_apis.model import BUSINESS as C
from deprecify.known_apis.model import mvn, npm, provider, py

# fmt: off
PROVIDERS = (
    provider("hubspot", "HubSpot", C, "https://api.hubapi.com",
             "https://developers.hubspot.com/changelog"),
    provider("salesforce", "Salesforce", C),
    provider("notion", "Notion", C, "https://api.notion.com",
             "https://developers.notion.com/page/changelog"),
    provider("airtable", "Airtable", C, "https://api.airtable.com"),
    provider("asana", "Asana", C, "https://app.asana.com/api"),
    provider("intercom", "Intercom", C, "https://api.intercom.io"),
    provider("zendesk", "Zendesk", C),
    provider("docusign", "Docusign", C),
    provider("dropbox", "Dropbox", C, "https://api.dropboxapi.com https://content.dropboxapi.com"),
    provider("xero", "Xero", C, "https://api.xero.com"),
    provider("contentful", "Contentful", C, "https://cdn.contentful.com https://api.contentful.com"),
)

APIS = (
    py("hubspot", "hubspot-api-client", "hubspot"),
    npm("hubspot", "@hubspot/api-client"),
    py("salesforce", "simple-salesforce", "simple_salesforce"),
    npm("salesforce", "jsforce"),
    py("notion", "notion-client", "notion_client"),
    npm("notion", "@notionhq/client"),
    py("airtable", "pyairtable", "pyairtable"),
    npm("airtable", "airtable"),
    py("asana", "asana", "asana"),
    npm("asana", "asana"),
    mvn("asana", "com.asana:asana", "com.asana"),
    npm("intercom", "intercom-client"),
    py("zendesk", "zenpy", "zenpy"),
    npm("zendesk", "node-zendesk"),
    py("docusign", "docusign-esign", "docusign_esign"),
    npm("docusign", "docusign-esign"),
    mvn("docusign", "com.docusign:docusign-esign-java", "com.docusign.esign"),
    py("dropbox", "dropbox", "dropbox"),
    npm("dropbox", "dropbox"),
    mvn("dropbox", "com.dropbox.core:dropbox-core-sdk", "com.dropbox.core"),
    py("xero", "xero-python", "xero_python"),
    npm("xero", "xero-node"),
    py("contentful", "contentful", "contentful"),
    npm("contentful", "contentful"),
)
# fmt: on
