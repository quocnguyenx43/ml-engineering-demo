FROM python:3.12-slim

WORKDIR /app

COPY ./api/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy the api source code
COPY api /app/api

# Copy the model file
COPY models/iris-model.pkl /app/models/iris-model.pkl

# Set python path
ENV PYTHONPATH=/app

# Expose port
EXPOSE 8000

# Start the API server
CMD ["sh", "-c", "python3 ./api/main.py"]
