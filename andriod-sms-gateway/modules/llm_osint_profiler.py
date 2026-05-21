import csv
import time
import requests
import phonenumbers
from bs4 import BeautifulSoup
from google import genai

# 1. Initialize your LLM Client (Set your API key in your terminal environment variable: GEMINI_API_KEY)
client = genai.Client()

def scrape_google_snippets(phone_number):
    """
    Scrapes the text snippets from a Google Search page for a number.
    Google CAPTCHAs: If you run this script on a CSV with more than 30 or 40 numbers, 
    Google will notice the automated traffic, think your script is a bot, and block your requests with a CAPTCHA wall. 
    For huge lists, you would need to route the requests through a paid web-scraping proxy like ScraperAPI.
    Inconclusive Data: If a number belongs to a private individual who has never posted their phone number on a public forum, blog, 
    or Facebook business profile, the scraper will return nothing, and the LLM will output "Inconclusive Profile".
    """
    # Use a realistic User-Agent to avoid immediate bot blocking
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    }
    
    # Target search query: Focuses on Tanzanian context and social handles
    query = f'"{phone_number}" Tanzania'
    url = f"https://google.com{requests.utils.quote(query)}"
    
    try:
        response = requests.get(url, headers=headers, timeout=10)
        if response.status_code != 200:
            return "Error: Could not retrieve search data (Rate limited or blocked)."
            
        soup = BeautifulSoup(response.text, "html.parser")
        
        # Extract standard text descriptive snippets from Google's search result cards
        snippets = []
        for g in soup.find_all('div', class_='VwiC3b'):
            snippets.append(g.get_text())
            
        if not snippets:
            return "No public text matches found on the open web."
            
        return "\n--- Result ---\n".join(snippets)
        
    except Exception as e:
        return f"Scraping failed: {str(e)}"

def generate_profile_with_llm(phone, raw_text):
    """Feeds raw web text into the LLM to extract names and build profiles."""
    if "Error:" in raw_text or "No public text" in raw_text:
        return f"Skipped: {raw_text}"

    # Craft a strict prompt to ensure the LLM doesn't hallucinate fake data
    prompt = f"""
    You are an expert OSINT intelligence analyst. Analyze the following raw search snippets found on the web for the Tanzanian phone number: {phone}.
    
    Raw Web Data:
    \"\"\"
    {raw_text}
    \"\"\"
    
    Task: Extract any clues about who owns this phone number. 
    Provide your output in exactly this format:
    - Suspected Name/Business: (Identify the specific individual or company name)
    - Primary Location: (e.g., Dar es Salaam, Arusha, etc., if mentioned)
    - Field/Industry: (What do they do? e.g., Mobile Money Agent, Retail, Transport, Unknown)
    - Confidence Score: (Low/Medium/High based on how clear the evidence is)
    - Summary Justification: (A 1-sentence reason for your conclusion)
    
    If the data is completely random or inconclusive, write 'Inconclusive Profile'. Do not guess.
    """
    
    try:
        response = client.models.generate_content(
            model='gemini-2.5-flash',
            contents=prompt,
        )
        return response.text
    except Exception as e:
        return f"LLM Processing error: {str(e)}"

def process_csv_pipeline(input_csv):
    with open(input_csv, mode='r', encoding='utf-8') as file:
        reader = csv.DictReader(file)
        
        if 'phone' not in reader.fieldnames:
            print("Error: CSV must contain a 'phone' column header.")
            return

        for row in reader:
            raw_phone = row['phone']
            if not raw_phone:
                continue
                
            print(f"\n[+] Analyzing target: {raw_phone}...")
            
            # Format to strict international layout
            try:
                parsed_num = phonenumbers.parse(raw_phone, "TZ")
                if not phonenumbers.is_valid_number(parsed_num):
                    print(f"[-] Skipped {raw_phone}: Invalid Tanzanian format.")
                    continue
                formatted_num = phonenumbers.format_number(parsed_num, phonenumbers.PhoneNumberFormat.E164)
            except:
                print(f"[-] Skipped {raw_phone}: Parsing failed.")
                continue

            # Step 1: Scrape text
            print("    Scraping public records...")
            scraped_text = scrape_google_snippets(formatted_num)
            
            # Step 2: Pass data to the LLM
            print("    Consulting LLM for profiling...")
            profile = generate_profile_with_llm(formatted_num, scraped_text)
            
            print("\n==============================================")
            print(f"TARGET NUMBER: {formatted_num}")
            print("==============================================")
            print(profile)
            print("==============================================\n")
            
            # CRITICAL: Sleep for 10 seconds between targets to prevent Google from blocking your IP address
            time.sleep(10)

if __name__ == "__main__":
    # Make sure you have setup your environment variable first: export GEMINI_API_KEY="your-key"
    process_csv_pipeline("numbers.csv")
