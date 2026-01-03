import os

class Settings:
    MODEL_PATH: str = os.getenv("MODEL_PATH", "models/iris_model.pkl")
    API_TITLE: str = "Iris Model API"
    API_VERSION: str = "1.0.0"

settings = Settings()
