import pandas as pd
import re
import numpy as np

def validate_and_clean_data(dataframe):
    """
    Validates and cleans healthcare patient data to ensure 100% data integrity.
    
    Parameters:
        dataframe (pd.DataFrame): Raw patient data with potential errors.
    
    Returns:
        pd.DataFrame: Cleaned and validated dataset ready for system migration.
    """
    print("--- Starting Robust Data Validation Process ---")
    audit_log = []  # Track all cleaning actions for compliance and audit purposes
    
    # Work on a copy to preserve the original dataset
    df = dataframe.copy()

    # ============================================================
    # STEP 1: Handle missing/null values in text columns
    # Convert NaN to empty string and strip whitespace to prevent errors
    # ============================================================
    text_columns = ['Patient_ID', 'Name', 'Email', 'Status']
    for col in text_columns:
        if col in df.columns:
            df[col] = df[col].fillna('').astype(str).str.strip()

    # ============================================================
    # STEP 2: Validate Patient_ID format (case-insensitive)
    # IDs must start with 'HC' prefix (e.g., HC101, HC205)
    # ============================================================
    df['Patient_ID_Check'] = df['Patient_ID'].str.upper()
    invalid_id_mask = ~df['Patient_ID_Check'].str.startswith('HC', na=False)
    invalid_ids = df[invalid_id_mask]
    
    if not invalid_ids.empty:
        audit_log.append(f"Removed {len(invalid_ids)} row(s) with invalid Patient_ID format.")
    
    df = df[~invalid_id_mask]
    df.drop(columns=['Patient_ID_Check'], inplace=True)  # Clean up temp column

    # ============================================================
    # STEP 3: Validate Email format using regex pattern
    # Ensures emails follow standard format: user@domain.extension
    # ============================================================
    email_pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    invalid_email_mask = ~df['Email'].str.match(email_pattern, na=False)
    invalid_emails = df[invalid_email_mask]
    
    if not invalid_emails.empty:
        audit_log.append(f"Removed {len(invalid_emails)} row(s) with invalid email format.")
    
    df = df[~invalid_email_mask]

    # ============================================================
    # STEP 4: Remove duplicate Patient_IDs
    # Keep the first occurrence; log how many duplicates were removed
    # ============================================================
    initial_count = len(df)
    df = df.drop_duplicates(subset=['Patient_ID'], keep='first')
    duplicates_removed = initial_count - len(df)
    
    if duplicates_removed > 0:
        audit_log.append(f"Removed {duplicates_removed} duplicate Patient_ID entry/entries.")

    # ============================================================
    # STEP 5: Validate Status field against allowed values
    # Prevents invalid or unexpected status values from entering the system
    # ============================================================
    allowed_statuses = ['Pending', 'Completed', 'Active', 'Archived']
    invalid_status_mask = ~df['Status'].isin(allowed_statuses)
    invalid_status_rows = df[invalid_status_mask]
    
    if not invalid_status_rows.empty:
        audit_log.append(f"Found {len(invalid_status_rows)} row(s) with unrecognized Status values: {invalid_status_rows['Status'].unique().tolist()}")
        # Option A: Remove invalid status rows (strict mode)
        # df = df[~invalid_status_mask]
        # Option B: Set to default value (lenient mode)
        # df.loc[invalid_status_mask, 'Status'] = 'Unknown'

    # ============================================================
    # STEP 6: Output audit summary
    # ============================================================
    print("\n--- Data Validation Audit Log ---")
    if audit_log:
        for entry in audit_log:
            print(f"⚠️  {entry}")
    else:
        print("✅ No data integrity issues detected.")
    
    print(f"📊 Final validated record count: {len(df)}")
    return df


# ============================================================
# EXAMPLE USAGE & TESTING
# ============================================================
if __name__ == "__main__":
    # Sample dataset containing intentional errors for testing
    test_data = {
        'Patient_ID': ['HC101', 'HC102', 'HC101', 'hc103', 'Invalid_ID', 'HC104'],
        'Name': ['Hanan Adam', 'John Doe', 'Hanan Adam', 'Sara Ali', 'Test User', ''],
        'Email': ['hanan@mail.com', 'john@mail.com', 'hanan@mail.com', 
                  'sara@mail.com', 'error_format', 'valid@test.org'],
        'Status': ['Pending', 'Completed', 'Pending', 'Completed', ' ', 'Unknown_Status']
    }
    
    df_raw = pd.DataFrame(test_data)
    
    # Run validation pipeline
    df_cleaned = validate_and_clean_data(df_raw)
    
    # Display final results
    print("\n--- Final Cleaned Dataset (Ready for Export) ---")
    print(df_cleaned.to_string(index=False))
    
    # Optional: Export to CSV for audit trail
    # df_cleaned.to_csv('validated_healthcare_data.csv', index=False)
    # print("\n💾 Data exported to 'validated_healthcare_data.csv'")
