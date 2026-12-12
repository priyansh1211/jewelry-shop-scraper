"""Run the jewelry scraper one stage at a time, from the repo root.

    python main.py collect    # stage 1: collect Google Maps listing links

More stages (scrape, clean, export) get added here as they move out of the notebook.
"""
import argparse

def main():
    parser = argparse.ArgumentParser(description="Jewelry shop lead scraper")
    parser.add_argument("stage", choices=["collect"], help="which stage to run")
    args = parser.parse_args()

    # Each stage is imported only when it runs, so `clean` won't need Chrome or Selenium.
    if args.stage == "collect":
        from src import collect_links
        collect_links.run()


if __name__ == "__main__":
    main()
