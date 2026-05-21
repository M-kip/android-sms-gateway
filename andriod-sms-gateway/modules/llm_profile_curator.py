import csv
import time
import os
import requests
from bs4 import BeautifulSoup
from google import genai

# Initialize the Gemini Client. 
# Make sure you set your API key in your terminal first: export GEMINI_API_KEY="your_key"
client = genai.Client()

def fetch_search_text(url):
    """Safely requests the search URL and extracts text blocks for the LLM."""
    # A standard browser user-agent helps prevent immediate server rejection
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    }
    try:
        response = requests.get(url, headers=headers, timeout=10)
        if response.status_code != 200:
            return ""
        
        soup = BeautifulSoup(response.text, "html.parser")
        
        # Extract Google descriptive text snippets (VwiC3b is the typical snippet class)
        snippets = [div.get_text() for div in soup.find_all('div', class_='VwiC3b')]
        
        # If the structure shifted, grab paragraph text as a backup
        if not snippets:
            snippets = [p.get_text() for p in soup.find_all('p')[:5]]
            
        return "\n".join(snippets)
    except Exception:
        return ""

def process_profile_and_message(phone, raw_text_dump):
    """Instructs the LLM to curate a dossier and personal outreach text based on found data."""
    if not raw_text_dump.strip():
        return "No public online data found. Unable to create a personalized profile."

    prompt = f"""
    You are a professional business development analyst. Review the following raw internet search remnants gathered for the Tanzanian phone number: {phone}.
    
    Raw Search Texts:
    \"\"\"
    {raw_text_dump}
    \"\"\"
    
    Task 1: Extract and synthesize a clean profile dashboard. 
    Task 2: Write a personalized, respectful WhatsApp or SMS outreach message tailored specifically to whatever clues you uncovered (e.g., mention their business niche, services, or platform context if found). Use localized context appropriate for Tanzania where helpful. Keep the message tone professional yet engaging.
    
    Format your response exactly like this:
    === DOSSIER ===
    - Name/Business Entity: 
    - Profession/Industry: 
    - Identified Locations/Links: 
    - Key Observations: 
    
    === PERSONALIZED MESSAGE ===
    (Insert your custom curated message text here)
    """
    
    try:
        response = client.models.generate_content(
            model='gemini-2.5-flash',
            contents=prompt,
        )
        return response.text
    except Exception as e:
        return f"LLM Generation Error: {str(e)}"

def run_profiler_pipeline(input_csv):
    if not os.path.exists(input_csv):
        print(f"Error: Missing input file '{input_csv}'. Please generate the links CSV first.")
        return

    with open(input_csv, mode='r', encoding='utf-8') as file:
        reader = csv.DictReader(file)
        
        # Verify the necessary link headers are present
        link_columns = ['facebook_search_url', 'instagram_search_url', 'linkedin_search_url', 'general_search_url']
        if not all(col in reader.fieldnames for col in link_columns):
            print("Error: Input CSV is missing required search URL columns.")
            return

        for row in reader:
            phone_target = row.get('formatted_number', row.get('phone'))
            print(f"\n🚀 Processing targets for: {phone_target}...")
            
            # Gather text snippets from all 4 configured tracking links
            accumulated_text = ""
            for platform in link_columns:
                platform_name = platform.split('_')[0].upper()
                print(f"   🔍 Gathering {platform_name} context...")
                scraped_snippet = fetch_search_text(row[platform])
                if scraped_snippet:
                    accumulated_text += f"\n[{platform_name} DATA]\n{scraped_snippet}\n"
            
            # Send gathered footprints to the LLM
            print("   🤖 Running intelligence profiling & message composition...")
            final_report = process_profile_and_message(phone_target, accumulated_text)
            
            # Visual output separator
            print("\n" + "="*50)
            print(f"📱 INTEL FOR NUMBER: {phone_target}")
            print("="*50)
            print(final_report)
            print("="*50 + "\n")
            
            # CRITICAL SAFETY SLEEP: Prevents getting your script blocked by search servers
            print("⏳ Pausing for 12 seconds to maintain connection health...")
            time.sleep(12)

if __name__ == "__main__":
    # Ensure your terminal environment variable is populated before launching
    run_profiler_pipeline("tz_phone_links_ready.csv")
