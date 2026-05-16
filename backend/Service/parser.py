import pandas as pd
import pdfplumber

# CSV PARSER
def parse_csv(file):
    df = pd.read_csv(file)
    transactions = []

    for _, row in df.iterrows():
        transactions.append({
            "title": str(row["Description"]),
            "amount": abs(float(row["Amount"]))
        })

    return transactions


# PDF PARSER (basic version)
def parse_pdf(file):
    transactions = []

    with pdfplumber.open(file) as pdf:
        for page in pdf.pages:
            text = page.extract_text()

            if not text:
                continue

            lines = text.split("\n")

            for line in lines:
                parts = line.split()

                # VERY SIMPLE LOGIC (can improve later)
                if len(parts) >= 3:
                    try:
                        amount = float(parts[-1])

                        title = " ".join(parts[:-1])

                        transactions.append({
                            "title": title,
                            "amount": abs(amount)
                        })
                    except:
                        continue

    return transactions