import csv
import phonenumbers
from phonenumbers import carrier, geocoder

def analyze_tz_csv(input_file, output_file):
    try:
        with open(input_file, mode='r', encoding='utf-8') as infile:
            reader = csv.DictReader(infile)
            
            # Ensure 'phone' column exists
            if 'phone' not in reader.fieldnames:
                print("Error: Input CSV must have a header column named 'phone'")
                return
            
            # Prepare new headers for the output file
            output_headers = reader.fieldnames + ['formatted_number', 'is_valid', 'number_type', 'carrier_network', 'region_location']
            
            rows_to_write = []
            
            for row in reader:
                raw_phone = row['phone']
                if not raw_phone.strip():
                    continue
                
                # Default fallback values
                formatted_num = raw_phone
                is_valid = False
                num_type = "Unknown"
                network = "Unknown"
                region = "Unknown"
                
                try:
                    # Parse assuming Tanzania context (+255) if country code is missing
                    parsed_number = phonenumbers.parse(raw_phone, "TZ")
                    is_valid = phonenumbers.is_valid_number(parsed_number)
                    
                    if is_valid:
                        # Convert to standard format (+255XXXXXXXXX)
                        formatted_num = phonenumbers.format_number(parsed_number, phonenumbers.PhoneNumberFormat.E164)
                        
                        # Determine if Mobile or Landline
                        number_type_raw = phonenumbers.number_type(parsed_number)
                        if number_type_raw == phonenumbers.PhoneNumberType.MOBILE:
                            num_type = "Mobile"
                        elif number_type_raw == phonenumbers.PhoneNumberType.FIXED_LINE:
                            num_type = "Fixed Line (Landline)"
                        
                        # Extract Carrier Name (Vodacom, Airtel, Tigo, Halotel, Zantel, etc.)
                        network = carrier.name_for_number(parsed_number, "en")
                        if not network:
                            network = "Unknown Carrier"
                            
                        # Extract Region/Location (e.g., Dar es Salaam, Arusha, Zanzibar)
                        region = geocoder.description_for_number(parsed_number, "en")
                        if not region:
                            region = "Tanzania"
                    else:
                        num_type = "Invalid Format"
                        
                except Exception as e:
                    num_type = f"Parsing Error: {str(e)}"
                
                # Append the new analysis data to the original row data
                row['formatted_number'] = formatted_num
                row['is_valid'] = str(is_valid)
                row['number_type'] = num_type
                row['carrier_network'] = network
                row['region_location'] = region
                rows_to_write.append(row)
                
        # Write everything into a fresh analyzed CSV file
        with open(output_file, mode='w', encoding='utf-8', newline='') as outfile:
            writer = csv.DictWriter(outfile, fieldnames=output_headers)
            writer.writeheader()
            writer.writerows(rows_to_write)
            
        print(f"Analysis complete! Cleaned data saved to: '{output_file}'")

    except FileNotFoundError:
        print(f"Error: Could not find the file '{input_file}'")

# Run the cleaning process
if __name__ == "__main__":
    # Replace 'numbers.csv' with your actual input file name
    analyze_tz_csv("numbers.csv", "cleaned_tz_numbers.csv")
