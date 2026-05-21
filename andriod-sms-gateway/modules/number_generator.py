import random
import pandas as pd

def generate_tz_number(number_type="mobile"):
    """
    Generates a structurally valid, random Tanzanian phone number.
    Supported types: 'mobile' or 'landline'
    
    1. Mobile Numbers (Start with 6 or 7)Format: 0XX XXX XXXHow it works: 
    The first two digits identify the specific network provider. 
    For example:Numbers starting with 065 or 071 belong to Tigo.
    Numbers starting with 074, 075, or 076 belong to Vodacom.
    Numbers starting with 068 or 078 belong to Airtel.
    International dialing: When calling from abroad, replace the leading zero with the country code, 
    resulting in +255 XX XXX XXX.2. 
    Landlines (Start with 2)Format: 02X XXX XXX
    How it works: The second digit identifies the geographical region. 
    For example, landlines in Dar es Salaam start with 022, while those in Arusha start with 027
    """
    if number_type == "mobile":
        # Realistic carrier prefixes (excluding the leading 0)
        prefixes = ['65', '71', '74', '75', '76', '68', '78', '62', '66', '77']
        prefix = random.choice(prefixes)
    elif number_type == "landline":
        # Realistic regional prefixes (excluding the leading 0)
        prefixes = ['22', '23', '24', '25', '26', '27', '28']
        prefix = random.choice(prefixes)
    else:
        raise ValueError("Invalid number type. Choose 'mobile' or 'landline'.")
        
    # Generate the remaining 7 digits randomly
    remaining_digits = "".join([str(random.randint(0, 9)) for _ in range(7)])
    
    # Store local numbers as strings to keep the leading '0' intact
    local_format = f"0{prefix}{remaining_digits}"
    intl_format = f"+255{prefix}{remaining_digits}"
    
    return {
        "Type": number_type.capitalize(),
        "Local Format": local_format,
        "International Format": intl_format
    }

def export_numbers_to_csv(filename="tz_phone_numbers.csv", count=100, mobile_ratio=0.8):
    """
    Generates a list of numbers and exports them to a CSV file using pandas.
    mobile_ratio: percentage of mobile numbers vs landlines (0.8 = 80% mobile)
    """
    data_list = []
    
    for _ in range(count):
        # Decide between mobile and landline based on the ratio
        num_type = "mobile" if random.random() < mobile_ratio else "landline"
        number_data = generate_tz_number(num_type)
        data_list.append(number_data)
        
    # Create the pandas DataFrame
    df = pd.DataFrame(data_list)
    
    # Export to CSV (index=False prevents pandas from adding an extra column of numbers)
    df.to_csv(filename, index=False)
    print(f" Successfully generated {count} numbers and saved to '{filename}'!")

# --- Execute Code ---
if __name__ == "__main__":
    # Change the count to generate more or fewer numbers
    export_numbers_to_csv(filename="tanzania_contacts.csv", count=50, mobile_ratio=0.8)
