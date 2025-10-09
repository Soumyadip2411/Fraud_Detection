import streamlit as st
import pandas as pd
import joblib

# Load the trained model pipeline (keep your file name/path)
model = joblib.load('fraud_detection_pipeline.pkl')

# --- Page config ---
st.set_page_config(page_title="Fraud Detection (Smart Balances)", page_icon="💳", layout="centered")

# --- Helper: recompute values in a guarded way to avoid callback loops ---
def recompute():
    # guard against recursive updates
    if st.session_state.get("_updating", False):
        return

    st.session_state["_updating"] = True
    try:
        # read current values (with safe defaults)
        amt = float(st.session_state.get("amount", 1000.0))
        old_s = float(st.session_state.get("oldbalanceOrg", 10000.0))
        new_s = float(st.session_state.get("newbalanceOrig", old_s - amt))
        old_d = float(st.session_state.get("oldbalanceDest", 0.0))
        new_d = float(st.session_state.get("newbalanceDest", old_d + amt))
        last = st.session_state.get("last_changed", "amount")

        # compute according to which field was last changed
        if last == "amount":
            # amount is authoritative
            new_s = old_s - amt
            new_d = old_d + amt
        elif last == "oldbalanceOrg":
            # sender old changed -> keep amount constant, update sender new and receiver new
            new_s = old_s - amt
            new_d = old_d + amt
        elif last == "oldbalanceDest":
            # receiver old changed -> keep amount constant, update receiver new and sender new
            new_d = old_d + amt
            new_s = old_s - amt
        elif last == "newbalanceOrig":
            # sender new changed -> derive amount from sender balances
            derived = old_s - new_s
            amt = max(0.0, derived)
            new_d = old_d + amt
        elif last == "newbalanceDest":
            # receiver new changed -> derive amount from receiver balances
            derived = new_d - old_d
            amt = max(0.0, derived)
            new_s = old_s - amt
        else:
            # fallback: obey amount
            new_s = old_s - amt
            new_d = old_d + amt

        # normalize and avoid tiny negatives from float ops
        amt = round(max(0.0, float(amt)), 2)
        old_s = round(max(0.0, float(old_s)), 2)
        new_s = round(max(0.0, float(new_s)), 2)
        old_d = round(max(0.0, float(old_d)), 2)
        new_d = round(max(0.0, float(new_d)), 2)

        # write back to session_state (will not re-trigger logic due to the guard)
        st.session_state["amount"] = amt
        st.session_state["oldbalanceOrg"] = old_s
        st.session_state["newbalanceOrig"] = new_s
        st.session_state["oldbalanceDest"] = old_d
        st.session_state["newbalanceDest"] = new_d

    finally:
        st.session_state["_updating"] = False


# --- Callbacks that mark which field was changed and recompute ---
def on_change_amount():
    if st.session_state.get("_updating", False): return
    st.session_state["last_changed"] = "amount"
    recompute()

def on_change_old_s():
    if st.session_state.get("_updating", False): return
    st.session_state["last_changed"] = "oldbalanceOrg"
    recompute()

def on_change_new_s():
    if st.session_state.get("_updating", False): return
    st.session_state["last_changed"] = "newbalanceOrig"
    recompute()

def on_change_old_d():
    if st.session_state.get("_updating", False): return
    st.session_state["last_changed"] = "oldbalanceDest"
    recompute()

def on_change_new_d():
    if st.session_state.get("_updating", False): return
    st.session_state["last_changed"] = "newbalanceDest"
    recompute()


# --- Initialize session state once with sane defaults ---
if "initialized" not in st.session_state:
    st.session_state.update({
        "amount": 1000.0,
        "oldbalanceOrg": 10000.0,
        "newbalanceOrig": 9000.0,
        "oldbalanceDest": 0.0,
        "newbalanceDest": 1000.0,
        "last_changed": "amount",
        "_updating": False,
        "initialized": True,
    })
    recompute()


# --- UI ---
st.title("💳 Online Transaction Fraud Detection — Smart Balances")

st.divider()

# Transaction type & amount
col_t1, col_t2 = st.columns([2, 1])
with col_t1:
    transaction_type = st.selectbox("Transaction Type", ["PAYMENT", "TRANSFER", "CASH_OUT", "DEPOSIT"], key="type")
with col_t2:
    st.number_input(
        "Amount",
        min_value=0.0,
        step=1.0,
        format="%.2f",
        key="amount",
        on_change=on_change_amount,
        help="Editing amount updates sender/receiver balances."
    )

st.markdown("### 🧍 Sender (side-by-side)")
s_col1, s_col2 = st.columns(2)
with s_col1:
    st.number_input(
        "Old Balance (Sender)",
        min_value=0.0,
        step=1.0,
        format="%.2f",
        key="oldbalanceOrg",
        on_change=on_change_old_s,
        help="Editing old balance re-computes new balance using current amount."
    )
with s_col2:
    st.number_input(
        "New Balance (Sender)",
        min_value=0.0,
        step=1.0,
        format="%.2f",
        key="newbalanceOrig",
        on_change=on_change_new_s,
        help="Editing new sender balance will recalculate the amount (amount = old - new)."
    )

st.markdown("### 💼 Receiver (side-by-side)")
r_col1, r_col2 = st.columns(2)
with r_col1:
    st.number_input(
        "Old Balance (Receiver)",
        min_value=0.0,
        step=1.0,
        format="%.2f",
        key="oldbalanceDest",
        on_change=on_change_old_d,
        help="Editing receiver old balance re-applies the amount to compute new balance."
    )
with r_col2:
    st.number_input(
        "New Balance (Receiver)",
        min_value=0.0,
        step=1.0,
        format="%.2f",
        key="newbalanceDest",
        on_change=on_change_new_d,
        help="Editing new receiver balance will recalculate the amount (amount = new - old)."
    )

st.divider()


# --- Predict button and logic ---
if st.button("🔍 Predict"):
    input_data = pd.DataFrame([{
        "type": st.session_state.get("type"),
        "amount": st.session_state.get("amount"),
        "oldbalanceOrg": st.session_state.get("oldbalanceOrg"),
        "newbalanceOrig": st.session_state.get("newbalanceOrig"),
        "oldbalanceDest": st.session_state.get("oldbalanceDest"),
        "newbalanceDest": st.session_state.get("newbalanceDest"),
    }])

    try:
        prediction = model.predict(input_data)[0]
        st.markdown("## 🧾 Prediction Result")
        if int(prediction) == 1:
            st.error("⚠️ This transaction appears to be FRAUDULENT.")
        else:
            st.success("✅ This transaction appears to be SAFE.")
    except Exception as e:
        st.error(f"Prediction error: {e}")

st.markdown("---")
