import json

def write_json_report(page_data, filename="report.json"):
    # 1. Filter out any None values (safety first!)
    # 2. Sort the page objects by their "url" key
    pages = sorted(
        [p for p in page_data.values() if p], 
        key=lambda p: p["url"]
    )
    
    # 3. Write to the file
    with open(filename, "w", encoding="utf-8") as f:
        json.dump(pages, f, indent=2)
    
    print(f"Report written to {filename}")