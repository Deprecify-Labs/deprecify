"""Speech, image, embedding and model-hosting APIs."""

from deprecify.known_apis.model import AI_MEDIA as C
from deprecify.known_apis.model import mvn, npm, provider, py

# fmt: off
PROVIDERS = (
    provider("huggingface", "Hugging Face", C,
             "https://huggingface.co/api https://api-inference.huggingface.co",
             "https://github.com/huggingface/huggingface_hub/releases"),
    provider("replicate", "Replicate", C, "https://api.replicate.com"),
    provider("stability", "Stability AI", C, "https://api.stability.ai"),
    provider("voyage", "Voyage AI", C, "https://api.voyageai.com"),
    provider("elevenlabs", "ElevenLabs", C, "https://api.elevenlabs.io",
             "https://elevenlabs.io/docs/changelog"),
    provider("assemblyai", "AssemblyAI", C, "https://api.assemblyai.com",
             "https://www.assemblyai.com/changelog"),
    provider("deepgram", "Deepgram", C, "https://api.deepgram.com",
             "https://developers.deepgram.com/changelog"),
)

APIS = (
    py("huggingface", "huggingface-hub", "huggingface_hub"),
    npm("huggingface", "@huggingface/inference"),
    npm("huggingface", "@huggingface/hub"),
    py("replicate", "replicate", "replicate"),
    npm("replicate", "replicate"),
    py("voyage", "voyageai", "voyageai"),
    py("elevenlabs", "elevenlabs", "elevenlabs"),
    npm("elevenlabs", "@elevenlabs/elevenlabs-js"),
    npm("elevenlabs", "elevenlabs"),
    py("assemblyai", "assemblyai", "assemblyai"),
    npm("assemblyai", "assemblyai"),
    mvn("assemblyai", "com.assemblyai:assemblyai-java", "com.assemblyai.api"),
    py("deepgram", "deepgram-sdk", "deepgram"),
    npm("deepgram", "@deepgram/sdk"),
)
# fmt: on
