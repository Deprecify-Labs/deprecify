"""Cloud platform APIs: AWS, Google Cloud, Firebase, Azure and developer clouds."""

from deprecify.known_apis.model import CLOUD as C
from deprecify.known_apis.model import mvn, npm, provider, py

AWS_SDK_POLICY = "https://docs.aws.amazon.com/sdkref/latest/guide/maint-policy.html"

# fmt: off
PROVIDERS = (
    provider("aws", "AWS", C, "", AWS_SDK_POLICY),
    provider("aws-sdk-js-v2", "AWS SDK for JavaScript v2 (end of support)", C, "", AWS_SDK_POLICY),
    provider("aws-sdk-java-v1", "AWS SDK for Java 1.x (end of support)", C, "", AWS_SDK_POLICY),
    provider("google-cloud-storage", "Google Cloud Storage", C, "https://storage.googleapis.com"),
    provider("google-cloud-bigquery", "Google BigQuery", C, "https://bigquery.googleapis.com"),
    provider("google-cloud-pubsub", "Google Cloud Pub/Sub", C, "https://pubsub.googleapis.com"),
    provider("google-cloud-firestore", "Google Cloud Firestore", C,
             "https://firestore.googleapis.com"),
    provider("firebase", "Firebase Admin", C, "", "https://firebase.google.com/support/releases"),
    provider("azure-storage-blob", "Azure Blob Storage", C),
    provider("azure-cosmos", "Azure Cosmos DB", C),
    provider("azure-servicebus", "Azure Service Bus", C),
    provider("azure-keyvault", "Azure Key Vault", C),
    provider("cloudflare", "Cloudflare", C, "https://api.cloudflare.com",
             "https://developers.cloudflare.com/fundamentals/api/reference/deprecations/"),
    provider("supabase", "Supabase", C),
    provider("vercel", "Vercel", C, "https://api.vercel.com"),
    provider("digitalocean", "DigitalOcean", C, "https://api.digitalocean.com"),
    provider("heroku", "Heroku", C, "https://api.heroku.com"),
)

APIS = (
    py("aws", "boto3", "boto3"),
    npm("aws", "@aws-sdk/*"),  # AWS SDK for JavaScript v3
    mvn("aws", "software.amazon.awssdk:*", "software.amazon.awssdk"),  # AWS SDK for Java 2.x
    npm("aws-sdk-js-v2", "aws-sdk"),
    mvn("aws-sdk-java-v1", "com.amazonaws:*", "com.amazonaws"),
    py("google-cloud-storage", "google-cloud-storage", "google.cloud.storage"),
    npm("google-cloud-storage", "@google-cloud/storage"),
    mvn("google-cloud-storage", "com.google.cloud:google-cloud-storage",
        "com.google.cloud.storage"),
    py("google-cloud-bigquery", "google-cloud-bigquery", "google.cloud.bigquery"),
    npm("google-cloud-bigquery", "@google-cloud/bigquery"),
    mvn("google-cloud-bigquery", "com.google.cloud:google-cloud-bigquery",
        "com.google.cloud.bigquery"),
    py("google-cloud-pubsub", "google-cloud-pubsub", "google.cloud.pubsub_v1"),
    py("google-cloud-pubsub", "google-cloud-pubsub", "google.cloud.pubsub"),
    npm("google-cloud-pubsub", "@google-cloud/pubsub"),
    mvn("google-cloud-pubsub", "com.google.cloud:google-cloud-pubsub", "com.google.cloud.pubsub"),
    mvn("google-cloud-pubsub", "com.google.cloud:google-cloud-pubsub", "com.google.pubsub"),
    py("google-cloud-firestore", "google-cloud-firestore", "google.cloud.firestore"),
    npm("google-cloud-firestore", "@google-cloud/firestore"),
    mvn("google-cloud-firestore", "com.google.cloud:google-cloud-firestore",
        "com.google.cloud.firestore"),
    py("firebase", "firebase-admin", "firebase_admin"),
    npm("firebase", "firebase-admin"),
    mvn("firebase", "com.google.firebase:firebase-admin", "com.google.firebase"),
    py("azure-storage-blob", "azure-storage-blob", "azure.storage.blob"),
    npm("azure-storage-blob", "@azure/storage-blob"),
    mvn("azure-storage-blob", "com.azure:azure-storage-blob", "com.azure.storage.blob"),
    py("azure-cosmos", "azure-cosmos", "azure.cosmos"),
    npm("azure-cosmos", "@azure/cosmos"),
    mvn("azure-cosmos", "com.azure:azure-cosmos", "com.azure.cosmos"),
    py("azure-servicebus", "azure-servicebus", "azure.servicebus"),
    npm("azure-servicebus", "@azure/service-bus"),
    mvn("azure-servicebus", "com.azure:azure-messaging-servicebus",
        "com.azure.messaging.servicebus"),
    py("azure-keyvault", "azure-keyvault-secrets", "azure.keyvault.secrets"),
    npm("azure-keyvault", "@azure/keyvault-secrets"),
    mvn("azure-keyvault", "com.azure:azure-security-keyvault-secrets",
        "com.azure.security.keyvault.secrets"),
    py("cloudflare", "cloudflare", "cloudflare"),
    npm("cloudflare", "cloudflare"),
    py("supabase", "supabase", "supabase"),
    npm("supabase", "@supabase/supabase-js"),
    npm("vercel", "@vercel/sdk"),
    py("digitalocean", "pydo", "pydo"),
)
# fmt: on
