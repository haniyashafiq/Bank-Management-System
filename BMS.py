# Bank Management System 
import datetime

# Global state
bank_name = "MyBank"
accounts = {}         # {account_number: {...}}
current_account = None
ADMIN_PIN = "9999"   # Default admin PIN


# ================= Helper Functions =================

def create_transaction(transaction_type, amount, balance_after):
    return {
        "type": transaction_type,
        "amount": amount,
        "timestamp": datetime.datetime.now(),
        "balance_after": balance_after
    }

def create_account(name, pin, initial_balance=0, acc_type="checking", recovery_q="", recovery_a=""):
    account_number = str(len(accounts) + 1000)
    accounts[account_number] = {
        "account_number": account_number,
        "name": name,
        "pin": pin,
        "balance": initial_balance,
        "transactions": [],
        "type": acc_type,
        "frozen": False,
        "recovery": {"question": recovery_q, "answer": recovery_a},
        "loan": {"amount": 0, "installments": 0, "monthly_due": 0}
    }

    if initial_balance > 0:
        accounts[account_number]["transactions"].append(
            create_transaction("Deposit", initial_balance, initial_balance)
        )

    return account_number

def get_account(account_number):
    return accounts.get(account_number)

def deposit(account, amount):
    if amount <= 0:
        return False, "Deposit amount must be positive"
    if accounts[current_account]["frozen"]:
        print("This account is frozen. Cannot deposit.")
        return
    # Interest bonus for savings accounts
    if account["type"] == "savings":
        amount += amount * 0.05  # 5% bonus

    account["balance"] += amount
    account["transactions"].append(
        create_transaction("Deposit", amount, account["balance"])
    )
    return True, f"Deposited ${amount:.2f}. New balance: ${account['balance']:.2f}"

def withdraw(account, amount):
    if amount <= 0:
        return False, "Withdrawal amount must be positive"
    if accounts[current_account]["frozen"]:
        print("This account is frozen. Cannot withdraw.")
        return

    if amount > account["balance"]:
        return False, "Insufficient funds"

    account["balance"] -= amount
    account["transactions"].append(
        create_transaction("Withdrawal", amount, account["balance"])
    )
    return True, f"Withdrew ${amount:.2f}. New balance: ${account['balance']:.2f}"

def transfer(from_account, to_account, amount, pin):
    if not from_account or not to_account:
        return False, "One or both accounts not found"

    if pin != from_account["pin"]:
        return False, "Invalid PIN"

    if amount <= 0:
        return False, "Transfer amount must be positive"

    if amount > from_account["balance"]:
        return False, "Insufficient funds"

    from_account["balance"] -= amount
    from_account["transactions"].append(
        create_transaction("Transfer Out", amount, from_account["balance"])
    )

    to_account["balance"] += amount
    to_account["transactions"].append(
        create_transaction("Transfer In", amount, to_account["balance"])
    )

    return True, f"Transferred ${amount:.2f} from {from_account['account_number']} to {to_account['account_number']}"

# replace your add_transaction with this
def log_admin_event(acc, action):
    """Append an admin event as a normal transaction dict (amount=0)."""
    acc["transactions"].append({
        "type": f"ADMIN - {action}",
        "amount": 0.0,
        "timestamp": datetime.datetime.now(),
        "balance_after": acc["balance"]
    })

def ensure_not_frozen():
    if current_account and current_account.get("frozen"):
        print("Account is frozen. Please contact admin.")
        return False
    return True

# ================= App Functions =================

def show_main_menu():
    print("\n===== MAIN MENU =====")
    print("1. Login")
    print("2. Create Account")
    print("3. Forgot PIN (Recovery)")
    print("4. Exit")

    choice = input("Enter your choice: ").strip()
    if choice == "1":
        login()
    elif choice == "2":
        create_account_flow()
    elif choice == "3":
        recover_account_flow()
    elif choice == "4":
        print("Thank you for using our system. Goodbye!")
        return
    else:
        print("Invalid choice. Please try again.")


def show_account_menu():
    global current_account
    print(f"\n===== ACCOUNT MENU =====")
    print(f"Account: {current_account['account_number']} - {current_account['name']}")
    print("1. Check Balance")
    print("2. Deposit")
    print("3. Withdraw")
    print("4. Transfer")
    print("5. View Transaction History")
    print("6. Mini Statement")
    print("7. Change PIN")
    print("8. Loan Services")
    print("9. Logout")

    choice = input("Enter your choice: ").strip()

    if choice == "1":
        print(f"Current balance: ${current_account['balance']:.2f}")
    elif choice == "2":
        deposit_flow()
    elif choice == "3":
        withdraw_flow()
    elif choice == "4":
        transfer_flow()
    elif choice == "5":
        view_transaction_history()
    elif choice == "6":
        mini_statement()
    elif choice == "7":
        change_pin_flow()
    elif choice == "8":
        loan_services_flow()
    elif choice == "9":
        logout()
    else:
        print("Invalid choice. Please try again.")


def login():
    global current_account
    account_number = input("Enter account number: ").strip()
    pin = input("Enter PIN: ")

    # Admin login
    if account_number.lower() == "admin" and pin == ADMIN_PIN:
        admin_menu(); return

    account = get_account(account_number)
    if account and not account["frozen"] and pin == account["pin"]:
        current_account = account
        print(f"Login successful. Welcome, {account['name']}!")
    else:
        print("Invalid account number, PIN, or account is frozen.")


def create_account_flow():
    name = input("Enter your full name: ").strip()
    if not name:
        print("Name cannot be empty."); return
    pin = input("Create a 4-digit PIN: ")
    if not pin.isdigit() or len(pin) != 4:
        print("PIN must be 4 digits.")
        return

    acc_type = input("Enter account type (savings/checking/student): ").lower().strip()
    if acc_type not in ["savings", "checking", "student"]:
        acc_type = "checking"

    recovery_q = input("Enter a recovery question: ").strip()
    recovery_a = input("Enter the answer: ").strip()

    initial_deposit = input("Enter initial deposit amount (optional): ").strip()
    try:
        initial_deposit = float(initial_deposit) if initial_deposit else 0
        if initial_deposit < 0:
            print("Initial deposit cannot be negative."); return
    except ValueError:
        initial_deposit = 0

    acc_num = create_account(name, pin, initial_deposit, acc_type, recovery_q, recovery_a)
    print(f"Account created successfully! Your account number is: {acc_num}")


def deposit_flow():
    if not ensure_not_frozen(): return
    try:
        amount = float(input("Enter deposit amount: ")).strip()
        success, message = deposit(current_account, amount)
        print(message)
    except ValueError:
        print("Invalid amount.")


def withdraw_flow():
    if not ensure_not_frozen(): return
    try:
        amount = float(input("Enter withdrawal amount: ").strip())
        pin = input("Enter your PIN for verification: ").strip()
        if pin != current_account["pin"]:
            print("Invalid PIN.")
            return
        success, message = withdraw(current_account, amount)
        print(message)
    except ValueError:
        print("Invalid amount.")


def transfer_flow():
    if not ensure_not_frozen(): return
    try:
        to_account_number = input("Enter recipient account number: ").strip()
        amount = float(input("Enter transfer amount: ").strip())
        pin = input("Enter your PIN for verification: ").strip()
        to_account = get_account(to_account_number)
        success, message = transfer(current_account, to_account, amount, pin)
        print(message)
    except ValueError:
        print("Invalid amount.")

def view_transaction_history():
    if not ensure_not_frozen(): return
    txns = current_account["transactions"]
    if not txns:
        print("No transactions found."); return
    print("\n===== TRANSACTION HISTORY =====")
    for t in txns:
        ts = t['timestamp'].strftime('%Y-%m-%d %H:%M:%S')
        print(f"{t['type']} | ${t['amount']:.2f} | Balance: ${t['balance_after']:.2f} | {ts}")

def mini_statement():
    if not ensure_not_frozen(): return
    txns = current_account["transactions"][-5:]
    if not txns:
        print("No transactions found."); return
    print("\n===== MINI STATEMENT (Last 5) =====")
    for t in txns:
        ts = t['timestamp'].strftime('%Y-%m-%d %H:%M:%S')
        print(f"{t['type']} | ${t['amount']:.2f} | Balance: ${t['balance_after']:.2f} | {ts}")

def change_pin_flow():
    if not ensure_not_frozen(): return
    old_pin = input("Enter old PIN: ").strip()
    if old_pin != current_account["pin"]:
        print("Incorrect PIN.")
        return
    new_pin = input("Enter new 4-digit PIN: ").strip()
    if not new_pin.isdigit() or len(new_pin) != 4:
        print("PIN must be 4 digits.")
        return
    current_account["pin"] = new_pin
    print("PIN changed successfully!")


def recover_account_flow():
    if not ensure_not_frozen(): return
    acc_num = input("Enter your account number: ").strip()
    acc = get_account(acc_num)
    if not acc:
        print("Account not found.")
        return
    print(f"Recovery Question: {acc['recovery']['question']}")
    ans = input("Enter your answer: ").strip()
    if ans == acc['recovery']['answer']:
        new_pin = input("Enter new 4-digit PIN: ").strip()
        if new_pin.isdigit() and len(new_pin) == 4:
            acc["pin"] = new_pin
            print("PIN reset successfully!")
        else:
            print("Invalid PIN format.")
    else:
        print("Recovery failed. Incorrect answer.")


def loan_services_flow():
    if not ensure_not_frozen(): return
    loan = current_account["loan"]
    print("\n===== LOAN MENU =====")
    print("1. Apply for Loan")
    print("2. Repay Loan")
    print("3. View Loan Status")
    choice = input("Enter choice: ").strip()

    if choice == "1":
        try:
            amt = float(input("Enter loan amount: ").strip())
            inst = int(input("Enter number of installments: ").strip())
        except ValueError:
            print("Invalid inputs."); return
        if amt <= 0 or inst <= 0:
            print("Amount and installments must be positive."); return
        loan["amount"] = amt
        loan["installments"] = inst
        loan["monthly_due"] = amt / inst
        current_account["balance"] += amt
        current_account["transactions"].append(create_transaction("Loan Taken", amt, current_account["balance"]))
        print(f"Loan of ${amt:.2f} granted. Monthly due: ${loan['monthly_due']:.2f}")

    elif choice == "2":
        if loan["amount"] <= 0:
            print("No active loan."); return
        try:
            pay = float(input("Enter repayment amount: ").strip())
        except ValueError:
            print("Invalid amount."); return
        if pay <= 0:
            print("Repayment must be positive."); return
        if pay > current_account["balance"]:
            print("Insufficient balance to repay."); return
        # cap to outstanding loan
        pay = min(pay, loan["amount"])
        current_account["balance"] -= pay
        loan["amount"] -= pay
        current_account["transactions"].append(create_transaction("Loan Repayment", pay, current_account["balance"]))
        print(f"Repaid ${pay:.2f}. Remaining loan: ${loan['amount']:.2f}")
        if loan["amount"] == 0:
            loan["installments"] = 0
            loan["monthly_due"] = 0
    elif choice == "3":
        print(f"Outstanding Loan: ${loan['amount']:.2f}, Monthly Due: ${loan['monthly_due']:.2f}")
    else:
        print("Invalid choice.")


def logout():
    global current_account
    current_account = None
    print("Logged out successfully.")

def admin_menu():
    global accounts
    while True:
        print("\n--- Admin Panel ---")
        print("1. View all accounts")
        print("2. Freeze account")
        print("3. Unfreeze account")
        print("4. Delete account")
        print("5. Reset account PIN")
        print("6. Exit Admin Panel")

        choice = input("Enter choice: ").strip()

        if choice == "1":
            for acc_num, data in accounts.items():
                print(f"{acc_num} -> Balance: {data['balance']}, Frozen: {data['frozen']}, Type: {data['type']}")

        elif choice == "2":
            acc_num = input("Enter account number to freeze: ").strip()
            if acc_num in accounts:
                if accounts[acc_num]["frozen"]:
                    print("Account already frozen.")
                else:
                    accounts[acc_num]["frozen"] = True
                    log_admin_event(accounts[acc_num], "[ADMIN] Account frozen")
                    print("Account frozen.")
            else:
                print("Account not found."); continue        

        elif choice == "3":
            acc_num = input("Enter account number to unfreeze: ").strip()
            if acc_num in accounts:
                if not accounts[acc_num]["frozen"]:
                    print("Account already unfrozen.")
                else:
                    accounts[acc_num]["frozen"] = False
                    log_admin_event(accounts[acc_num], "[ADMIN] Account unfrozen")
                    print("Account unfrozen.")

        elif choice == "4":
            acc_num = input("Enter account number to delete: ").strip()
            if acc_num in accounts:
                log_admin_event(accounts[acc_num], "[ADMIN] Account deleted")
                del accounts[acc_num]
                print("Account deleted.")

        elif choice == "5":
            acc_num = input("Enter account number to change pin: ").strip()
            if acc_num in accounts:
                new_pin = input("Enter new 4-digit PIN: ").strip()
                if new_pin.isdigit() and len(new_pin) == 4:
                    accounts[acc_num]["pin"] = new_pin
                    log_admin_event(accounts[acc_num], "[ADMIN] PIN reset")
                    print("Account PIN changed successfully.")
                else:
                    print("Invalid PIN format. Must be 4 digits.")

        elif choice == "6":
            return
        else:
            print("Invalid choice.")


# ================= Run App =================

def run():
    print(f"Welcome to {bank_name} Management System")
    while True:
        if not current_account:
            show_main_menu()
        else:
            show_account_menu()


if __name__ == "__main__":
    run()