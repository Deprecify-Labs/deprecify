import openai as oai

oai.api_key = "sk-test"
oai.organization = "org-1"
oai.api_base = "https://proxy.example.com/v1"


async def reply(text):
    resp = await oai.ChatCompletion.acreate(model="gpt-4o", messages=[])
    return resp.choices[0].message.content


def old_edit(text):
    return oai.Edit.create(model="text-davinci-edit-001", input=text, instruction="fix")


def configure(key):
    oai.api_key = key
