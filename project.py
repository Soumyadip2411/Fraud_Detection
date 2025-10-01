import streamlit as st
import pandas as pd
import joblib

# Load the trained model pipeline
model = joblib.load('fraud_detection_pipeline.pkl')

st.title("Online transaction Fraud Detection")
st.markdown("This app predicts whether a transaction is fraudulent or not")

st.divider()

# Input widgets
transaction_type = st.selectbox("Transaction Type", ["PAYMENT", "TRANSFER", "CASH_OUT", "DEPOSIT"])
amount = st.number_input("Amount", min_value=0.0, value=1000.0)
oldbalanceOrg = st.number_input("Old Balance (Sender)", min_value=0.0, value=1000.0)
newbalanceOrig = st.number_input("New Balance (Sender)", min_value=0.0, value=9000.0)
oldbalanceDest = st.number_input("Old Balance (Receiver)", min_value=0.0, value=0.0)
newbalanceDest = st.number_input("New Balance (Receiver)", min_value=0.0, value=1000.0)

# Prediction logic inside the button's if block
if st.button("Predict"):
    # Create the input_data DataFrame ONLY when the button is clicked
    input_data = pd.DataFrame([{
        "type": transaction_type,
        "amount": amount,
        "oldbalanceOrg": oldbalanceOrg,
        "newbalanceOrig": newbalanceOrig, 
        "oldbalanceDest": oldbalanceDest,
        "newbalanceDest": newbalanceDest
    }])

    # Make the prediction
    try:
        prediction = model.predict(input_data)[0]

        # Display the prediction result
        st.subheader(f"Prediction: '{int(prediction)}'")
        if prediction == 1:
            st.error("This transaction can be fraud")
        else:
            st.success("This transaction looks like it is not a fraud")
    except Exception as e:
        st.error(f"An error occurred during prediction: {e}")

