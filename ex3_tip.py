import streamlit as st

st.title("ანგარიშის გამყოფი")

bill = st.number_input("ანგარიში (₾)", min_value=0.0, value=0.0)
commission = st.slider("მომსახურების საკომისიო (%)", 0, 30, 10)
people = st.number_input("ადამიანების რაოდენობა", min_value=1, value=2, step=1)

if bill == 0:
    st.info("შეიყვანეთ ანგარიშის თანხა.")
else:
    commission_amount = bill * commission / 100
    total = bill + commission_amount
    per_person = total / people

    col1, col2, col3 = st.columns(3)
    col1.metric("საკომისიო", f"{commission_amount:.2f} ₾")
    col2.metric("სულ", f"{total:.2f} ₾")
    col3.metric("თითოეულზე", f"{per_person:.2f} ₾")
