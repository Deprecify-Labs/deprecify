from openai import OpenAI
import anthropic

client = OpenAI()
client.chat.completions.create(model="gpt-4o", messages=[])
anthropic.Anthropic().messages.create(model="claude-3-5-sonnet-20241022", max_tokens=10, messages=[])
client.chat.completions.create(model="gpt-4-1106-preview", messages=[])

PRICES = {"gpt-4o": 2.5}  # a price table: renaming the key would change its meaning
