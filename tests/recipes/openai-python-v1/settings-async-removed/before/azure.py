import openai

openai.api_type = "azure"
openai.api_base = "https://example.openai.azure.com/"


def ask():
    return openai.ChatCompletion.create(engine="my-deployment", messages=[])
