import streamlit as st
import pika
from ui.mq_client import IrisRpcClient
from ui.api_client import predict_http, check_health

# Example input
example_input = {
    'sepal_length': 5.5,
    'sepal_width': 3.0,
    'petal_length': 4.0,
    'petal_width': 1.5
}

# Streamlit UI Setup
st.set_page_config(page_title="Iris Prediction App", layout="wide")
st.title("Iris Flower Prediction")
st.write("Predict iris flower species based on measurements.")

# Sidebar Configuration
st.sidebar.header("Configuration")
prediction_mode = st.sidebar.radio(
    "Prediction Mode",
    (
        "Flow 1: Direct API (HTTP)",
        "Flow 2: Async Queue (RabbitMQ)"
    )
)

st.sidebar.markdown("---")
st.sidebar.header("System Status")

# Health Check (Always checks HTTP API availability)
is_healthy, status_code = check_health()
if is_healthy:
    st.sidebar.success("API (HTTP) is Online")
else:
    error_msg = f"Error: {status_code}" if status_code else "Offline"
    st.sidebar.error(f"API (HTTP): {error_msg}")


# Main Input Area
col1, col2 = st.columns(2)

with col1:
    sepal_length = st.slider("Sepal Length (cm)", 4.0, 8.0, example_input['sepal_length'])
    sepal_width = st.slider("Sepal Width (cm)", 2.0, 4.5, example_input['sepal_width'])

with col2:
    petal_length = st.slider("Petal Length (cm)", 1.0, 7.0, example_input['petal_length'])
    petal_width = st.slider("Petal Width (cm)", 0.1, 2.5, example_input['petal_width'])

# Predict Button
if st.button("Predict Species"):
    payload = {
        "sepal_length": sepal_length,
        "sepal_width": sepal_width,
        "petal_length": petal_length,
        "petal_width": petal_width
    }

    response = None

    # Flow 1: Direct API (HTTP)
    if prediction_mode == "Flow 1: Direct API (HTTP)":
        with st.spinner("Calling API directly (HTTP)..."):
            response = predict_http(payload)
    # Flow 2: RabbitMQ
    else:
        with st.spinner("Sending task to RabbitMQ (Async)..."):
            try:
                rpc = IrisRpcClient()
                response = rpc.call(payload)
                rpc.close()
            except pika.exceptions.AMQPConnectionError:
                st.error("Could not connect to RabbitMQ. Is the service running?")
            except Exception as e:
                st.error(f"An error occurred: {e}")

    # Display Results
    if response:
        if "error" in response:
            st.error(f"Prediction Failed: {response['error']}")
        else:
            species = response.get("class_name", "Unknown")
            class_id = response.get("class_id", -1)
            
            st.success(f"Predicted Species: **{species}**")
            st.info(f"Class ID: {class_id}")
