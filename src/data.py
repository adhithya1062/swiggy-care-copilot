
import pandas as pd


def read_orders(path="data/raw/orders.csv"):
    return pd.read_csv(path)


def read_tickets(path="data/raw/tickets.csv"):
    return pd.read_csv(path)


def audit_orders(df):
    audit = {
        "shape": df.shape,
        "data_types": df.dtypes.astype(str),
        "missing_values": df.isnull().sum(),
        "duplicate_rows": df.duplicated().sum(),
        "numeric_summary": df.describe()
    }

    return audit


if __name__ == "__main__":
    orders = read_orders()
    tickets = read_tickets()

    audit = audit_orders(orders)

    print("Orders shape:", audit["shape"])
    print("\nData types:")
    print(audit["data_types"])
    print("\nMissing values:")
    print(audit["missing_values"])
    print("\nDuplicate rows:", audit["duplicate_rows"])
    print("\nNumeric summary:")
    print(audit["numeric_summary"])

    print("\nTickets shape:", tickets.shape)
