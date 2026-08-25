import os

from azure.identity import DefaultAzureCredential, get_bearer_token_provider
from dotenv import load_dotenv
from openai import AuthenticationError, NotFoundError, OpenAI


load_dotenv()

endpoint = os.getenv("AZURE_OPENAI_ENDPOINT", "").strip().strip('"').rstrip("/")
model_deployment = os.getenv("MODEL_DEPLOYMENT", "").strip().strip('"')
api_key = (
    os.getenv("AZURE_OPENAI_API_KEY", "").strip().strip('"')
    or os.getenv("AZURE_OPENAI_KEY", "").strip().strip('"')
)

if not endpoint:
    raise ValueError("AZURE_OPENAI_ENDPOINT is not set.")
if not model_deployment:
    raise ValueError("MODEL_DEPLOYMENT is not set.")

base_url = f"{endpoint}/openai/v1/"

if api_key:
    client = OpenAI(base_url=base_url, api_key=api_key)
else:
    token_provider = get_bearer_token_provider(
        DefaultAzureCredential(), "https://cognitiveservices.azure.com/.default"
    )
    client = OpenAI(base_url=base_url, api_key=token_provider)

print("Using endpoint:", base_url)
print("Using deployment:", model_deployment)
print("Auth mode:", "api-key" if api_key else "entra-token")

try:
    response = client.responses.create(
        model=model_deployment,
        input="Explain the purpose of an API in one sentence.",
    )
    print(response.output_text)
except NotFoundError as ex:
    print("404 Not Found. Verify the resource endpoint and deployment name.")
    print("Deployment names are custom and must match exactly in Azure OpenAI.")
    raise
except AuthenticationError as ex:
    print("401 Authentication failed. Verify API key or assign Cognitive Services OpenAI User role.")
    raise