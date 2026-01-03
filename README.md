# Iris Prediction System

A Microservices ML Engineering demo featuring synchronous (REST API) and asynchronous (RabbitMQ) prediction flows.

## System Components

1.  **UI (Streamlit)**: Frontend for user interaction.
2.  **API (FastAPI)**: Serves model predictions via HTTP and acts as a background worker.
3.  **RabbitMQ**: Message broker for asynchronous tasks.

### Prediction Flows
*   **Flow 1 (Sync)**: UI ➡ HTTP POST ➡ API ➡ Model ➡ Response
*   **Flow 2 (Async)**: UI ➡ RabbitMQ (Queue) ➡ API (Worker) ➡ Model ➡ RabbitMQ (Reply) ➡ UI

![System Architecture Diagram](./diagram.webp)

## Quick Start

### Create .env files
```bash
cp ./api/.env.example ./api/.env
cp ./ui/.env.example ./ui/.env
```

### Run the Application
1.  **Build and Start Services:**
    ```bash
    docker-compose up --build
    ```

2.  **Access Interfaces:**
    *   **App UI**: [http://localhost:8501](http://localhost:8501)
    *   **API Docs**: [http://localhost:8000/health](http://localhost:8000/health)
    *   **RabbitMQ Dashboard**: [http://localhost:15672](http://localhost:15672) (User/Pass: `guest`/`guest`)

## Usage Guide

### 1. Using the UI
1.  Go to [http://localhost:8501](http://localhost:8501).
2.  Select **Prediction Mode** in the sidebar:
    *   **Flow 1**: Direct HTTP call.
    *   **Flow 2**: Asynchronous RabbitMQ task.
3.  Adjust sliders and click **Predict Species**.

### 2. Using the API (cURL)
Test the model directly via the REST endpoint:
```bash
curl -X POST http://localhost:8000/predict \
  -H "Content-Type: application/json" \
  -d 
   '{ 
        "sepal_length": 5.1,
        "sepal_width": 3.5,
        "petal_length": 1.4,
        "petal_width": 0.2
    }'
```
