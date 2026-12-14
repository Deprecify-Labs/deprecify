from slack_sdk import WebClient

client = WebClient(token="xoxb-test")
client.files_upload_v2(channel="C123", file="report.pdf", title="Report")
client.files_upload(channels="C1,C2", file="report.pdf")
client.files_upload(channels="C123", content="x", filetype="text")
