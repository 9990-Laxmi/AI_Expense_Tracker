import csv
import io

def transactions_to_csv(rows):
    output = io.StringIO()
    fields = ["date", "description", "type", "category", "amount", "notes"]
    writer = csv.DictWriter(output, fieldnames=fields)
    writer.writeheader()
    for row in rows:
        writer.writerow({k: row.get(k, "") for k in fields})
    return output.getvalue().encode("utf-8-sig")
