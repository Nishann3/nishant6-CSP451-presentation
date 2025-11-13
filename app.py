from flask import Flask, render_template, request
from azure.ai.textanalytics import TextAnalyticsClient
from azure.core.credentials import AzureKeyCredential
import os
import uuid
from azure.cosmos import CosmosClient

app = Flask(__name__)

# Connect to services
endpoint = os.getenv("TEXT_ANALYTICS_ENDPOINT")
key = os.getenv("TEXT_ANALYTICS_KEY")
cosmos_conn = os.getenv("COSMOS_CONNECTION_STRING")

text_analytics_client = TextAnalyticsClient(endpoint=endpoint, credential=AzureKeyCredential(key))
cosmos_client = CosmosClient.from_connection_string(cosmos_conn)
container = cosmos_client.get_database_client("SentimentDB").get_container_client("SentimentContainer")

@app.route("/", methods=["GET", "POST"])
def index():
    sentiment = ""
    key_phrases = []
    if request.method == "POST":
        text = request.form["text"]
        response = text_analytics_client.analyze_sentiment([text])[0]
        sentiment = response.sentiment
        key_phrases = text_analytics_client.extract_key_phrases([text])[0].key_phrases

        container.create_item({
            "id": str(uuid.uuid4()),
            "text": text,
            "sentiment": sentiment,
            "key_phrases": key_phrases
        })
    return render_template("index.html", sentiment=sentiment, key_phrases=key_phrases)

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8080)
