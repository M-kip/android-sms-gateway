import csv
import urllib.parse
import phonenumbers

def generate_osint_links_csv(input_csv, output_csv):
    try:
        with open(input_csv, mode='r', encoding='utf-8') as file:
            reader = csv.DictReader(file)
            
            # Check if phone column exists
            if 'phone' not in reader.fieldnames:
                print("Error: Your CSV must have a header column named exactly 'phone'")
                return
            
            # Define the new headers to store search links for your scraper
            new_headers = reader.fieldnames + [
                'formatted_number', 
                'facebook_search_url', 
                'instagram_search_url', 
                'linkedin_search_url', 
                'general_search_url'
            ]
            
            rows_to_write = []

            for row in reader:
                raw_phone = row['phone']
                if not raw_phone:
                    continue
                
                try:
                    # Clean and parse the number forcing Tanzania context (+255)
                    parsed_num = phonenumbers.parse(raw_phone, "TZ")
                    
                    if phonenumbers.is_valid_number(parsed_num):
                        # Format as global string: e.g., +255712345678
                        formatted_num = phonenumbers.format_number(parsed_num, phonenumbers.PhoneNumberFormat.E164)
                        # Format without plus sign for specific platform quirks
                        raw_digits = formatted_num.replace("+", "")
                    else:
                        formatted_num = f"{raw_phone} (Invalid TZ Format)"
                        raw_digits = raw_phone
                except Exception:
                    formatted_num = f"{raw_phone} (Parsing Error)"
                    raw_digits = raw_phone

                # Build targeted Google Dork queries safely URL-encoded
                fb_q = urllib.parse.quote(f'site:facebook.com "{formatted_num}" OR "{raw_digits}"')
                ig_q = urllib.parse.quote(f'site:instagram.com "{formatted_num}" OR "{raw_digits}"')
                ln_q = urllib.parse.quote(f'site:://linkedin.com OR site:://linkedin.com "{formatted_num}"')
                general_q = urllib.parse.quote(f'"{formatted_num}" OR "{raw_digits}" Tanzania')

                # Base Google search URLs (Fixed with '/search?q=' structure to make them live scraper endpoints)
                fb_url = f"https://google.com{fb_q}"
                ig_url = f"https://google.com{ig_q}"
                ln_url = f"https://google.com{ln_q}"
                go_url = f"https://google.com{general_q}"

                # Append the generated URLs back to the row's dictionary
                row['formatted_number'] = formatted_num
                row['facebook_search_url'] = fb_url
                row['instagram_search_url'] = ig_url
                row['linkedin_search_url'] = ln_url
                row['general_search_url'] = go_url
                
                rows_to_write.append(row)
                
        # Save the structured links to a fresh CSV file
        with open(output_csv, mode='w', encoding='utf-8', newline='') as out_file:
            writer = csv.DictWriter(out_file, fieldnames=new_headers)
            writer.writeheader()
            writer.writerows(rows_to_write)
            
        print(f"Success! Enriched link registry saved to: '{output_csv}'")
        print("You can now pass this CSV file directly into your scraper loop.")

    except FileNotFoundError:
        print(f"Error: Could not find the file '{input_csv}'. Check the file path.")

# Run the script
if __name__ == "__main__":
    # Replace 'numbers.csv' with the actual path to your initial file
    generate_osint_links_csv("numbers.csv", "tz_phone_links_ready.csv")
