import joblib
import pandas as pd
import os
import uvicorn
import pika
import json
import threading
import time
from fastapi import FastAPI, HTTPException
from models.schema import IrisInput, IrisPrediction
from configs import settings
from contextlib import asynccontextmanager

global model
model = None

def run_worker():
    rabbitmq_host = os.getenv("RABBITMQ_HOST", "rabbitmq")
    print(f"Worker starting, connecting to {rabbitmq_host}...")

    while True:
        try:
            connection = pika.BlockingConnection(
                pika.ConnectionParameters(host=rabbitmq_host)
            )
            channel = connection.channel()
            channel.queue_declare(queue='prediction_queue')

            def on_request(ch, method, props, body):
                global model
                if model is None:
                    print("Model not loaded, cannot process request.")
                    # Optionally nack or retry, but here we just ack to clear it
                    ch.basic_ack(delivery_tag=method.delivery_tag)
                    return

                print(f" [x] Received request from RabbitMQ: {body}")
                try:
                    data = json.loads(body)
                    # Convert dict to DataFrame, matching expected format
                    df = pd.DataFrame([data])

                    try:
                        prediction = model.predict(df)[0]
                    except ValueError:
                        # Fallback for some sklearn versions/formats
                        prediction = model.predict(df.values)[0]

                    classes = {0: "setosa", 1: "versicolor", 2: "virginica"}

                    response = {
                        "class_id": int(prediction),
                        "class_name": classes.get(int(prediction), "unknown")
                    }
                except Exception as e:
                    print(f"Error processing message: {e}")
                    response = {"error": str(e)}

                # Publish response
                ch.basic_publish(
                    exchange='',
                    routing_key=props.reply_to,
                    properties=pika.BasicProperties(correlation_id=props.correlation_id),
                    body=json.dumps(response)
                )
                ch.basic_ack(delivery_tag=method.delivery_tag)

            channel.basic_qos(prefetch_count=1)
            channel.basic_consume(queue='prediction_queue', on_message_callback=on_request)
            print(" [x] Worker Awaiting RPC requests")
            channel.start_consuming()

        except pika.exceptions.AMQPConnectionError:
            print("RabbitMQ connection failed, retrying in 5s...")
            time.sleep(5)
        except Exception as e:
            print(f"Worker encountered error: {e}, restarting in 5s...")
            time.sleep(5)

@asynccontextmanager
async def lifespan(app: FastAPI):
    global model
    try:
        if os.path.exists(settings.MODEL_PATH):
            print("Loading model...")
            model = joblib.load(settings.MODEL_PATH)
            print(f"Model loaded from {settings.MODEL_PATH}")
        else:
            print(f"Warning: Model not found at {settings.MODEL_PATH}")
    except Exception as e:
        print(f"Error loading model: {e}")

    # Start the RabbitMQ worker in a background thread
    worker_thread = threading.Thread(target=run_worker, daemon=True)
    worker_thread.start()

    yield

app = FastAPI(title=settings.API_TITLE, version=settings.API_VERSION, lifespan=lifespan)

# API for prediction (HTTP Fallback/Flow 1)
@app.post("/predict", response_model=IrisPrediction)
def predict(input_data: IrisInput):
    if not model:
        raise HTTPException(status_code=503, detail="Model not loaded")

    data_dict = input_data.model_dump()
    df = pd.DataFrame([data_dict])

    try:
        prediction = model.predict(df)[0]
    except ValueError:
        prediction = model.predict(df.values)[0]

    classes = {0: "setosa", 1: "versicolor", 2: "virginica"}

    return IrisPrediction(
        class_id=int(prediction),
        class_name=classes.get(int(prediction), "unknown")
    )

# API for health check
@app.get("/health")
def health():
    return {
        "status": "ok"
    }

if __name__ == "__main__":
    uvicorn.run(
        app,
        host=os.getenv("HOST"),
        port=int(os.getenv("LISTEN_PORT", 8000))
    )
