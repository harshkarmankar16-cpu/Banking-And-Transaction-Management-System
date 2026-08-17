import streamlit as st
import json
import os
from abc import ABC, abstractmethod
from datetime import datetime
import pandas as pd


# =========================================================
# FILE NAMES
# =========================================================

ACCOUNT_FILE = "accounts.json"
TRANSACTION_FILE = "transactions.json"


# =========================================================
# FILE HANDLING FUNCTIONS
# =========================================================

def load_accounts():
    """Load account data from JSON file."""

    if not os.path.exists(ACCOUNT_FILE):
        return {}

    try:
        with open(ACCOUNT_FILE, "r") as file:
            return json.load(file)
    except:
        return {}


def save_accounts(accounts):
    """Save account data to JSON file."""

    with open(ACCOUNT_FILE, "w") as file:
        json.dump(accounts, file, indent=4)


def load_transactions():
    """Load transaction history."""

    if not os.path.exists(TRANSACTION_FILE):
        return []

    try:
        with open(TRANSACTION_FILE, "r") as file:
            return json.load(file)
    except:
        return []


def save_transactions(transactions):
    """Save transaction history."""

    with open(TRANSACTION_FILE, "w") as file:
        json.dump(transactions, file, indent=4)


# =========================================================
# ABSTRACT ACCOUNT CLASS
# =========================================================

class Account(ABC):

    def __init__(self, account_number, name, balance=0):
        self.account_number = account_number
        self.name = name
        self.balance = float(balance)

    @abstractmethod
    def account_type(self):
        pass

    @abstractmethod
    def withdraw(self, amount):
        pass

    def deposit(self, amount):

        if amount <= 0:
            raise ValueError("Deposit amount must be greater than zero.")

        self.balance += amount
        return True


# =========================================================
# SAVINGS ACCOUNT
# =========================================================

class SavingsAccount(Account):

    def account_type(self):
        return "Savings"

    def withdraw(self, amount):

        if amount <= 0:
            raise ValueError("Withdrawal amount must be greater than zero.")

        if amount > self.balance:
            raise ValueError("Insufficient balance.")

        self.balance -= amount
        return True


# =========================================================
# CURRENT ACCOUNT
# =========================================================

class CurrentAccount(Account):

    def account_type(self):
        return "Current"

    def withdraw(self, amount):

        if amount <= 0:
            raise ValueError("Withdrawal amount must be greater than zero.")

        # Allow small overdraft for current account
        overdraft_limit = 10000

        if amount > self.balance + overdraft_limit:
            raise ValueError(
                f"Withdrawal exceeds overdraft limit of ₹{overdraft_limit}"
            )

        self.balance -= amount
        return True


# =========================================================
# ACCOUNT OBJECT CREATOR
# =========================================================

def create_account_object(data):

    if data["account_type"] == "Savings":
        return SavingsAccount(
            data["account_number"],
            data["name"],
            data["balance"]
        )

    else:
        return CurrentAccount(
            data["account_number"],
            data["name"],
            data["balance"]
        )


# =========================================================
# TRANSACTION LOG
# =========================================================

def add_transaction(
    account_number,
    transaction_type,
    amount,
    balance,
    description=""
):

    transactions = load_transactions()

    transaction = {
        "transaction_id": len(transactions) + 1,
        "account_number": account_number,
        "type": transaction_type,
        "amount": amount,
        "balance_after": balance,
        "description": description,
        "date": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    }

    transactions.append(transaction)

    save_transactions(transactions)


# =========================================================
# SUSPICIOUS TRANSACTION DETECTION
# =========================================================

def check_suspicious_transaction(amount):

    # Simple rule for project demonstration
    if amount >= 100000:
        return True

    return False


# =========================================================
# STREAMLIT CONFIGURATION
# =========================================================

st.set_page_config(
    page_title="Banking & Transaction Management System",
    page_icon="🏦",
    layout="wide"
)


# =========================================================
# CUSTOM CSS
# =========================================================

def load_css():
    with open("style.css") as f:
        st.markdown(
            f"<style>{f.read()}</style>",
            unsafe_allow_html=True
        )

load_css()

# =========================================================
# TITLE
# =========================================================

st.markdown(
    '<div class="main-title">🏦 Banking & Transaction Management System</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="subtitle">FinTech - Financial Management and Banking System</div>',
    unsafe_allow_html=True
)


# =========================================================
# LOAD DATA
# =========================================================

accounts = load_accounts()
transactions = load_transactions()


# =========================================================
# SIDEBAR
# =========================================================

st.sidebar.title("🏦 Banking System")

menu = st.sidebar.radio(
    "Select Option",
    [
        "Dashboard",
        "Create Account",
        "Deposit Money",
        "Withdraw Money",
        "Fund Transfer",
        "Transaction History",
        "Suspicious Transactions",
        "Monthly Statement",
        "All Accounts"
    ]
)


# =========================================================
# DASHBOARD
# =========================================================

if menu == "Dashboard":

    st.header("📊 Dashboard")

    total_accounts = len(accounts)

    total_balance = sum(
        float(account["balance"])
        for account in accounts.values()
    )

    total_transactions = len(transactions)

    savings_accounts = sum(
        1 for account in accounts.values()
        if account["account_type"] == "Savings"
    )

    current_accounts = sum(
        1 for account in accounts.values()
        if account["account_type"] == "Current"
    )

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Total Accounts",
        total_accounts
    )

    col2.metric(
        "Total Balance",
        f"₹{total_balance:,.2f}"
    )

    col3.metric(
        "Transactions",
        total_transactions
    )

    col4.metric(
        "Savings Accounts",
        savings_accounts
    )

    st.divider()

    col1, col2 = st.columns(2)

    with col1:

        st.subheader("Account Types")

        account_data = {
            "Savings": savings_accounts,
            "Current": current_accounts
        }

        if total_accounts > 0:

            chart_df = pd.DataFrame(
                list(account_data.items()),
                columns=["Account Type", "Count"]
            )

            st.bar_chart(
                chart_df.set_index("Account Type"),
                color="#1ADBB7"
            )

        else:
            st.info("No accounts available.")

    with col2:

        st.subheader("Recent Transactions")

        if transactions:

            recent = transactions[-5:]
            recent.reverse()

            df = pd.DataFrame(recent)

            st.dataframe(
                df,
                use_container_width=True,
                hide_index=True
            )

        else:
            st.info("No transactions available.")


# =========================================================
# CREATE ACCOUNT
# =========================================================

elif menu == "Create Account":

    st.header("👤 Create New Account")

    with st.form("create_account_form"):

        account_number = st.text_input(
            "Account Number"
        )

        name = st.text_input(
            "Account Holder Name"
        )

        account_type = st.selectbox(
            "Account Type",
            ["Savings", "Current"]
        )

        initial_deposit = st.number_input(
            "Initial Deposit",
            min_value=0.0,
            step=100.0
        )

        submit = st.form_submit_button(
            "Create Account"
        )

    if submit:

        if not account_number or not name:

            st.error(
                "Please enter account number and account holder name."
            )

        elif account_number in accounts:

            st.error(
                "Account number already exists."
            )

        else:

            if account_type == "Savings":

                account = SavingsAccount(
                    account_number,
                    name,
                    initial_deposit
                )

            else:

                account = CurrentAccount(
                    account_number,
                    name,
                    initial_deposit
                )

            accounts[account_number] = {
                "account_number": account.account_number,
                "name": account.name,
                "account_type": account.account_type(),
                "balance": account.balance,
                "created_date": datetime.now().strftime(
                    "%Y-%m-%d %H:%M:%S"
                )
            }

            save_accounts(accounts)

            if initial_deposit > 0:

                add_transaction(
                    account_number,
                    "Account Opening",
                    initial_deposit,
                    account.balance,
                    "Initial account deposit"
                )

            st.success(
                f"Account {account_number} created successfully!"
            )

            st.balloons()


# =========================================================
# DEPOSIT
# =========================================================

elif menu == "Deposit Money":

    st.header("💰 Deposit Money")

    if not accounts:

        st.warning("No accounts available.")

    else:

        account_number = st.selectbox(
            "Select Account",
            list(accounts.keys())
        )

        amount = st.number_input(
            "Enter Deposit Amount",
            min_value=0.0,
            step=100.0
        )

        if st.button("Deposit Money"):

            if amount <= 0:

                st.error(
                    "Amount must be greater than zero."
                )

            else:

                account_data = accounts[account_number]

                account = create_account_object(
                    account_data
                )

                account.deposit(amount)

                account_data["balance"] = account.balance

                save_accounts(accounts)

                add_transaction(
                    account_number,
                    "Deposit",
                    amount,
                    account.balance,
                    "Money deposited"
                )

                st.success(
                    f"₹{amount:,.2f} deposited successfully!"
                )

                st.info(
                    f"New Balance: ₹{account.balance:,.2f}"
                )


# =========================================================
# WITHDRAW
# =========================================================

elif menu == "Withdraw Money":

    st.header("💸 Withdraw Money")

    if not accounts:
        st.warning("No accounts available.")

    else:
        # Select account
        account_number = st.selectbox(
            "Select Account",
            list(accounts.keys())
        )

        # Get current balance
        current_balance = accounts[account_number]["balance"]

        st.info(
            f"Current Balance: ₹{current_balance:,.2f}"
        )

        # Enter withdrawal amount
        amount = st.number_input(
            "Enter Withdrawal Amount",
            min_value=0.0,
            step=100.0
        )

        # Withdraw button
        if st.button("Withdraw Money"):

            try:
                # Check for invalid amount
                if amount <= 0:
                    st.error(
                        "Withdrawal amount must be greater than ₹0."
                    )

                # Check insufficient balance
                elif amount > current_balance:
                    st.error(
                        "❌ Insufficient balance."
                    )

                else:
                    # Check suspicious transaction
                    if check_suspicious_transaction(amount):
                        st.warning(
                            "⚠️ Large transaction detected. "
                            "This transaction has been marked as suspicious."
                        )

                    # Get account data
                    account_data = accounts[account_number]

                    # Create account object
                    account = create_account_object(
                        account_data
                    )

                    # Withdraw money
                    account.withdraw(amount)

                    # Update balance
                    account_data["balance"] = account.balance

                    # Save updated account
                    save_accounts(accounts)

                    # Add transaction history
                    add_transaction(
                        account_number,
                        "Withdrawal",
                        amount,
                        account.balance,
                        "Money withdrawn"
                    )

                    # Success message
                    st.success(
                        f"₹{amount:,.2f} withdrawn successfully!"
                    )

                    st.info(
                        f"Remaining Balance: ₹{account.balance:,.2f}"
                    )

            except ValueError as e:
                st.error(str(e))


# =========================================================
# FUND TRANSFER
# =========================================================

elif menu == "Fund Transfer":

    st.header("🔄 Fund Transfer")

    if len(accounts) < 2:

        st.warning(
            "At least two accounts are required for transfer."
        )

    else:

        account_list = list(accounts.keys())

        sender = st.selectbox(
            "Sender Account",
            account_list
        )

        receiver = st.selectbox(
            "Receiver Account",
            [
                account for account in account_list
                if account != sender
            ]
        )

        amount = st.number_input(
            "Transfer Amount",
            min_value=0.0,
            step=100.0
        )

        if st.button("Transfer Money"):

            if amount <= 0:

                st.error(
                    "Transfer amount must be greater than zero."
                )

            else:

                sender_data = accounts[sender]
                receiver_data = accounts[receiver]

                sender_account = create_account_object(
                    sender_data
                )

                receiver_account = create_account_object(
                    receiver_data
                )

                original_sender_balance = (
                    sender_account.balance
                )

                original_receiver_balance = (
                    receiver_account.balance
                )

                try:

                    # Withdraw from sender
                    sender_account.withdraw(amount)

                    # Deposit to receiver
                    receiver_account.deposit(amount)

                    # Update balances
                    sender_data["balance"] = (
                        sender_account.balance
                    )

                    receiver_data["balance"] = (
                        receiver_account.balance
                    )

                    save_accounts(accounts)

                    # Add transaction logs
                    add_transaction(
                        sender,
                        "Transfer Sent",
                        amount,
                        sender_account.balance,
                        f"Transferred to {receiver}"
                    )

                    add_transaction(
                        receiver,
                        "Transfer Received",
                        amount,
                        receiver_account.balance,
                        f"Received from {sender}"
                    )

                    st.success(
                        "✅ Fund transfer completed successfully!"
                    )

                    st.info(
                        f"Sender New Balance: "
                        f"₹{sender_account.balance:,.2f}"
                    )

                    st.info(
                        f"Receiver New Balance: "
                        f"₹{receiver_account.balance:,.2f}"
                    )

                except Exception as e:

                    # ROLLBACK
                    sender_data["balance"] = (
                        original_sender_balance
                    )

                    receiver_data["balance"] = (
                        original_receiver_balance
                    )

                    save_accounts(accounts)

                    st.error(
                        "❌ Transfer failed. Transaction rolled back."
                    )

                    st.error(str(e))


# =========================================================
# TRANSACTION HISTORY
# =========================================================

elif menu == "Transaction History":

    st.header("📜 Transaction History")

    if not transactions:

        st.info("No transactions available.")

    else:

        account_filter = st.selectbox(
            "Filter by Account",
            ["All"] + list(accounts.keys())
        )

        if account_filter == "All":

            filtered_transactions = transactions

        else:

            filtered_transactions = [
                transaction
                for transaction in transactions
                if transaction["account_number"]
                == account_filter
            ]

        if filtered_transactions:

            df = pd.DataFrame(
                filtered_transactions
            )

            st.dataframe(
                df,
                use_container_width=True,
                hide_index=True
            )

        else:

            st.info(
                "No transactions found for this account."
            )


# =========================================================
# SUSPICIOUS TRANSACTIONS
# =========================================================

elif menu == "Suspicious Transactions":

    st.header("🚨 Suspicious Transactions")

    suspicious = [
        transaction
        for transaction in transactions
        if float(transaction["amount"]) >= 100000
    ]

    if suspicious:

        st.warning(
            f"{len(suspicious)} suspicious transaction(s) detected."
        )

        df = pd.DataFrame(suspicious)

        st.dataframe(
            df,
            use_container_width=True,
            hide_index=True
        )

    else:

        st.success(
            "✅ No suspicious transactions detected."
        )


# =========================================================
# MONTHLY STATEMENT
# =========================================================

elif menu == "Monthly Statement":

    st.header("📄 Monthly Account Statement")

    if not accounts:

        st.warning("No accounts available.")

    else:

        account_number = st.selectbox(
            "Select Account",
            list(accounts.keys())
        )

        selected_month = st.selectbox(
            "Select Month",
            [
                f"{year}-{month:02d}"
                for year in range(
                    datetime.now().year - 1,
                    datetime.now().year + 1
                )
                for month in range(1, 13)
            ]
        )

        if st.button("Generate Statement"):

            account_transactions = []

            for transaction in transactions:

                if (
                    transaction["account_number"]
                    == account_number
                    and transaction["date"].startswith(
                        selected_month
                    )
                ):

                    account_transactions.append(
                        transaction
                    )

            account_data = accounts[
                account_number
            ]

            st.subheader(
                "Account Details"
            )

            col1, col2, col3 = st.columns(3)

            col1.write(
                f"**Account Number:** {account_number}"
            )

            col2.write(
                f"**Account Holder:** "
                f"{account_data['name']}"
            )

            col3.write(
                f"**Account Type:** "
                f"{account_data['account_type']}"
            )

            st.write(
                f"**Current Balance:** "
                f"₹{account_data['balance']:,.2f}"
            )

            st.divider()

            if account_transactions:

                df = pd.DataFrame(
                    account_transactions
                )

                st.dataframe(
                    df,
                    use_container_width=True,
                    hide_index=True
                )

                total_deposit = sum(
                    float(t["amount"])
                    for t in account_transactions
                    if t["type"] in [
                        "Deposit",
                        "Transfer Received",
                        "Account Opening"
                    ]
                )

                total_withdrawal = sum(
                    float(t["amount"])
                    for t in account_transactions
                    if t["type"] in [
                        "Withdrawal",
                        "Transfer Sent"
                    ]
                )

                col1, col2 = st.columns(2)

                col1.metric(
                    "Total Credit",
                    f"₹{total_deposit:,.2f}"
                )

                col2.metric(
                    "Total Debit",
                    f"₹{total_withdrawal:,.2f}"
                )

            else:

                st.info(
                    "No transactions found for this month."
                )


# =========================================================
# ALL ACCOUNTS
# =========================================================

elif menu == "All Accounts":

    st.header("👥 All Accounts")

    if not accounts:

        st.info("No accounts available.")

    else:

        account_list = []

        for account in accounts.values():

            account_list.append({
                "Account Number":
                    account["account_number"],

                "Name":
                    account["name"],

                "Account Type":
                    account["account_type"],

                "Balance":
                    f"₹{account['balance']:,.2f}",

                "Created Date":
                    account["created_date"]
            })

        df = pd.DataFrame(account_list)

        st.dataframe(
            df,
            use_container_width=True,
            hide_index=True
        )


# =========================================================
# FOOTER
# =========================================================

st.sidebar.divider()

st.sidebar.info(
    "Banking & Transaction Management System\n\n"
    "Industry: FinTech\n"
)