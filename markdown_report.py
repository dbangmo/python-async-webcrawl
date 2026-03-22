def write_markdown_report(page_data, filename="report.md"):
    # 1. Sort the pages just like before
    pages = sorted(
        [p for p in page_data.values() if p], 
        key=lambda p: p["url"]
    )
    
    with open(filename, "w", encoding="utf-8") as f:
        # 2. Write a nice Page Title
        f.write("# Website Crawl Report\n\n")
        f.write(f"**Total Pages Crawled:** {len(pages)}\n\n")
        f.write("---\n\n")
        
        # 3. Loop through each page and format it
        for page in pages:
            f.write(f"## {page['heading']}\n")
            f.write(f"- **URL:** {page['url']}\n")
            f.write(f"- **Internal Links Found:** {len(page['outgoing_links'])}\n")
            f.write("\n")
            
    print(f"Markdown report written to {filename}")