"""Identity, analytics, maps, advertising and social APIs."""

from deprecify.known_apis.model import WEB as C
from deprecify.known_apis.model import mvn, npm, provider, py

# fmt: off
PROVIDERS = (
    provider("auth0", "Auth0", C),
    provider("okta", "Okta", C),
    provider("clerk", "Clerk", C, "https://api.clerk.com"),
    provider("mixpanel", "Mixpanel", C, "https://api.mixpanel.com"),
    provider("segment", "Segment", C, "https://api.segment.io"),
    provider("google-maps", "Google Maps Platform", C, "https://maps.googleapis.com",
             "https://developers.google.com/maps/deprecations"),
    provider("mapbox", "Mapbox", C, "https://api.mapbox.com"),
    provider("google-ads", "Google Ads API", C, "https://googleads.googleapis.com",
             "https://developers.google.com/google-ads/api/docs/sunset-dates"),
    provider("google-apis", "Google APIs (discovery client)", C, "https://www.googleapis.com"),
    provider("meta-graph", "Meta Graph API (Facebook, Instagram, WhatsApp)", C,
             "https://graph.facebook.com",
             "https://developers.facebook.com/documentation/development/graph-api/changelog"),
    provider("x-twitter", "X (Twitter)", C, "https://api.twitter.com https://api.x.com",
             "https://docs.x.com/changelog"),
    provider("reddit", "Reddit", C, "https://oauth.reddit.com"),
)

APIS = (
    py("auth0", "auth0-python", "auth0"),
    npm("auth0", "auth0"),
    mvn("auth0", "com.auth0:auth0", "com.auth0.client"),
    py("okta", "okta", "okta"),
    npm("okta", "@okta/okta-sdk-nodejs"),
    mvn("okta", "com.okta.sdk:okta-sdk-api", "com.okta.sdk"),
    npm("clerk", "@clerk/backend"),
    py("mixpanel", "mixpanel", "mixpanel"),
    npm("mixpanel", "mixpanel"),
    npm("segment", "@segment/analytics-node"),
    py("google-maps", "googlemaps", "googlemaps"),
    npm("google-maps", "@googlemaps/google-maps-services-js"),
    mvn("google-maps", "com.google.maps:google-maps-services", "com.google.maps"),
    py("google-ads", "google-ads", "google.ads.googleads"),
    mvn("google-ads", "com.google.api-ads:google-ads", "com.google.ads.googleads"),
    py("google-apis", "google-api-python-client", "googleapiclient"),
    npm("google-apis", "googleapis"),
    mvn("google-apis", "com.google.apis:google-api-services-*", "com.google.api.services"),
    py("meta-graph", "facebook-business", "facebook_business"),
    npm("meta-graph", "facebook-nodejs-business-sdk"),
    mvn("meta-graph", "com.facebook.business.sdk:facebook-java-business-sdk",
        "com.facebook.ads.sdk"),
    py("x-twitter", "tweepy", "tweepy"),
    npm("x-twitter", "twitter-api-v2"),
    mvn("x-twitter", "com.twitter:twitter-api-java-sdk", "com.twitter.clientlib"),
    py("reddit", "praw", "praw"),
)
# fmt: on
