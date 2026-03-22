import sys
import asyncio
#from crawl import get_html
#from crawl import crawl_page   (this is the old function)
from crawl import crawl_site_async
from json_report import write_json_report
from markdown_report import write_markdown_report

async def main():
    print("Hello from webcrawl!")
    # sys.argv[0] is the script name (main.py)
    # sys.argv[1] should be the BASE_URL
    
    # Check if the user forgot the URL
    if len(sys.argv) < 2:
        print("no website provided")
        sys.exit(1)

    # 0: script name, 1: url, 2: concurrency, 3: max_pages
    # Total length should be 4
    if len(sys.argv) != 4:
        print("Usage: uv run main.py <url> <max_concurrency> <max_pages>")
        print("Example: uv run main.py https://wagslane.dev 5 20")
        sys.exit(1)
    # Check if the user provided extra arguments
    # len(sys.argv) > 2:
    #   print("too many arguments provided")
    #  sys.exit(1)
        
    # If we got here, we have exactly 2 arguments
    base_url = sys.argv[1]

    try:
        # Convert strings from the command line into integers
        max_concurrency = int(sys.argv[2])
        max_pages = int(sys.argv[3])
    except ValueError:
        print("Error: Concurrency and Max Pages must be numbers.")
        sys.exit(1)

    print(f"starting crawl of: {base_url}")
    # Start the recursive engine
    # Usage: uv run main.py URL CONCURRENCY MAX_PAGES
    if len(sys.argv) < 4:
        print("Usage: uv run main.py <url> <max_concurrency> <max_pages>")
        sys.exit(1)
    
    base_url = sys.argv[1]
    
    try:
        max_concurrency = int(sys.argv[2])
        max_pages = int(sys.argv[3])
    except ValueError:
        print("Concurrency and Max Pages must be integers.")
        sys.exit(1)

    print(f"Starting async crawl of: {base_url}")
    print(f"Max Concurrency: {max_concurrency}, Max Pages: {max_pages}")
    
   
    results = await crawl_site_async(base_url, max_concurrency, max_pages)
    # old line was results =crawl_page(base_url)

    # NEW: Generate the JSON report
    write_json_report(results)
    write_markdown_report(results)

    # Summary report
    print("\n--- Async Crawl Complete ---")
    print(f"Crawl complete. Total unique pages processed: {len(results)}")
    print("\n--- End of Program ---")


if __name__ == "__main__":
    asyncio.run(main())

