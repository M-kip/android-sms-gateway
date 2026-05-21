import csv
import webbrowser
import urllib.parse
import phonenumbers

def generate_osint_report(input_csv, output_html):
    # HTML template setup for a clean, clickable visual dashboard
    html_content = """
    <html>
    <head>
        <title>TZ Phone OSINT Report</title>
        <style>
            body { font-family: Arial, sans-serif; margin: 30px; background-color: #f4f6f9; }
            h2 { color: #333; }
            table { width: 100%; border-collapse: collapse; margin-top: 20px; background: white; }
            th, td { padding: 12px; text-align: left; border-bottom: 1px solid #ddd; }
            th { background-color: #0056b3; color: white; }
            tr:hover { background-color: #f1f1f1; }
            .btn { display: inline-block; padding: 6px 12px; margin: 2px; 
                   background-color: #007bff; color: white; text-decoration: none; 
                   border-radius: 4px; font-size: 12px; }
            .btn-fb { background-color: #3b5998; }
            .btn-ig { background-color: #e1306c; }
            .btn-ln { background-color: #0077b5; }
            .btn-go { background-color: #28a745; }
        </style>
    </head>
    <body>
        <h2>Tanzania Phone Number OSINT Dashboard</h2>
        <p>Click the buttons below to scan public internet records for the owners' names.</p>
        <table>
            <tr>
                <th>Original Input</th>
                <th>Formatted (Intl)</th>
                <th>Facebook Lookup</th>
                <th>Instagram Lookup</th>
                <th>LinkedIn Lookup</th>
                <th>Deep Web Search</th>
            </tr>
    """

    try:
        with open(input_csv, mode='r', encoding='utf-8') as file:
            reader = csv.DictReader(file)
            
            # Check if phone column exists
            if 'phone' not in reader.fieldnames:
                print("Error: Your CSV must have a header column named exactly 'phone'")
                return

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
                
                # General deep search looks for mentions on blogs, forums, or TZ business directories
                general_q = urllib.parse.quote(f'"{formatted_num}" OR "{raw_digits}" Tanzania')

                # Base Google search URLs
                fb_url = f"https://google.com{fb_q}"
                ig_url = f"https://google.com{ig_q}"
                ln_url = f"https://google.com{ln_q}"
                go_url = f"https://google.com{general_q}"

                # Append row to HTML table
                html_content += f"""
                <tr>
                    <td><b>{raw_phone}</b></td>
                    <td>{formatted_num}</td>
                    <td><a href="{fb_url}" target="_blank" class="btn btn-fb">Find FB Page</a></td>
                    <td><a href="{ig_url}" target="_blank" class="btn btn-ig">Find Instagram</a></td>
                    <td><a href="{ln_url}" target="_blank" class="btn btn-ln">Find LinkedIn</a></td>
                    <td><a href="{go_url}" target="_blank" class="btn btn-go">Deep Search</a></td>
                </tr>
                """
                
        html_content += """
        </table>
    </body>
    </html>
        """

        with open(output_html, "w", encoding="utf-8") as out_file:
            out_file.write(html_content)
        
        print(f"Success! Report generated successfully: '{output_html}'")
        # Automatically open the dashboard in your default browser
        webbrowser.open(output_html)

    except FileNotFoundError:
        print(f"Error: Could not find the file '{input_csv}'. Check the file path.")

# Run the script
if __name__ == "__main__":
    # Replace 'numbers.csv' with the actual path to your CSV file
    generate_osint_report("numbers.csv", "tz_phone_report.html")
