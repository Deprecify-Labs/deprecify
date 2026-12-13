"""Messaging, chat, email and push notification APIs."""

from deprecify.known_apis.model import MESSAGING as C
from deprecify.known_apis.model import mvn, npm, provider, py

# fmt: off
PROVIDERS = (
    provider("twilio", "Twilio", C, "https://api.twilio.com", "https://www.twilio.com/en-us/changelog"),
    provider("sendgrid", "Twilio SendGrid", C, "https://api.sendgrid.com"),
    provider("resend", "Resend", C, "https://api.resend.com", "https://resend.com/changelog"),
    provider("slack", "Slack", C, "https://slack.com/api", "https://docs.slack.dev/changelog"),
    provider("vonage", "Vonage", C, "https://api.nexmo.com https://rest.nexmo.com"),
    provider("mailgun", "Mailgun", C, "https://api.mailgun.net https://api.eu.mailgun.net"),
    provider("postmark", "Postmark", C, "https://api.postmarkapp.com"),
    provider("mailchimp", "Mailchimp", C, "https://mandrillapp.com/api"),
    provider("discord", "Discord", C, "https://discord.com/api",
             "https://docs.discord.com/developers/change-log"),
    provider("telegram", "Telegram Bot API", C, "https://api.telegram.org"),
    provider("pusher", "Pusher", C),
    provider("onesignal", "OneSignal", C, "https://onesignal.com/api https://api.onesignal.com"),
)

APIS = (
    py("twilio", "twilio", "twilio"),
    npm("twilio", "twilio"),
    mvn("twilio", "com.twilio.sdk:twilio", "com.twilio"),
    py("sendgrid", "sendgrid", "sendgrid"),
    npm("sendgrid", "@sendgrid/mail"),
    npm("sendgrid", "@sendgrid/client"),
    mvn("sendgrid", "com.sendgrid:sendgrid-java", "com.sendgrid"),
    py("resend", "resend", "resend"),
    npm("resend", "resend"),
    mvn("resend", "com.resend:resend-java", "com.resend"),
    py("slack", "slack-sdk", "slack_sdk"),
    npm("slack", "@slack/web-api"),
    npm("slack", "@slack/bolt"),
    mvn("slack", "com.slack.api:*", "com.slack.api"),
    py("vonage", "vonage", "vonage"),
    npm("vonage", "@vonage/server-sdk"),
    mvn("vonage", "com.vonage:server-sdk", "com.vonage.client"),
    npm("mailgun", "mailgun.js"),
    npm("postmark", "postmark"),
    py("mailchimp", "mailchimp-marketing", "mailchimp_marketing"),
    py("mailchimp", "mailchimp-transactional", "mailchimp_transactional"),
    npm("mailchimp", "@mailchimp/mailchimp_marketing"),
    py("discord", "discord.py", "discord"),
    npm("discord", "discord.js"),
    mvn("discord", "net.dv8tion:JDA", "net.dv8tion.jda"),
    py("telegram", "python-telegram-bot", "telegram"),
    npm("telegram", "telegraf"),
    npm("telegram", "node-telegram-bot-api"),
    py("pusher", "pusher", "pusher"),
    npm("pusher", "pusher"),
    mvn("pusher", "com.pusher:pusher-http-java", "com.pusher.rest"),
    npm("onesignal", "@onesignal/node-onesignal"),
)
# fmt: on
