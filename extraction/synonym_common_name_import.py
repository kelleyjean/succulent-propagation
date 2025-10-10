import requests
import sqlite3
from datetime import datetime
import time

# Database configuration
DB_PATH = "/Users/kelleyshann/Documents/repositories/succulent-propagation/succulent_data.db"

# GBIF API base URL
GBIF_API = "https://api.gbif.org/v1"

def get_synonyms(species_key):
    """Get all synonyms for a species from GBIF"""
    synonyms = []
    offset = 0
    limit = 100
    
    while True:
        url = f"{GBIF_API}/species/{species_key}/synonyms"
        params = {
            "limit": limit,
            "offset": offset
        }
        
        response = requests.get(url, params=params)
        
        if response.status_code != 200:
            break
            
        data = response.json()
        results = data.get('results', [])
        
        if not results:
            break
        
        for syn in results:
            synonym_info = {
                'name': syn.get('scientificName', ''),
                'author': syn.get('authorship', '')
            }
            synonyms.append(synonym_info)
        
        if data.get('endOfRecords', False):
            break
            
        offset += limit
        time.sleep(0.2)
    
    return synonyms

def get_vernacular_names(species_key):
    """Get common names (vernacular names) for a species from GBIF"""
    common_names = []
    offset = 0
    limit = 100
    
    while True:
        url = f"{GBIF_API}/species/{species_key}/vernacularNames"
        params = {
            "limit": limit,
            "offset": offset
        }
        
        response = requests.get(url, params=params)
        
        if response.status_code != 200:
            break
            
        data = response.json()
        results = data.get('results', [])
        
        if not results:
            break
        
        for vern in results:
            common_name_info = {
                'name': vern.get('vernacularName', ''),
                'language': vern.get('language', 'en')
            }
            if common_name_info['name']:
                common_names.append(common_name_info)
        
        if data.get('endOfRecords', False):
            break
            
        offset += limit
        time.sleep(0.2)
    
    return common_names

def insert_synonym(conn, succulent_id, synonym_name, synonym_author):
    """Insert a synonym into the database"""
    cursor = conn.cursor()
    
    try:
        cursor.execute('''
            INSERT INTO succulent_synonyms (succulent_id, synonym_name, synonym_author)
            VALUES (?, ?, ?)
        ''', (succulent_id, synonym_name, synonym_author))
        conn.commit()
        return True
    except sqlite3.IntegrityError:
        # Already exists, skip
        return False

def insert_common_name(conn, succulent_id, common_name, language):
    """Insert a common name into the database"""
    cursor = conn.cursor()
    
    try:
        cursor.execute('''
            INSERT INTO succulent_common_names (succulent_id, common_name, language)
            VALUES (?, ?, ?)
        ''', (succulent_id, common_name, language))
        conn.commit()
        return True
    except sqlite3.IntegrityError:
        # Already exists, skip
        return False

def get_all_gbif_records(conn):
    """Get all Crassulaceae records that came from GBIF"""
    cursor = conn.cursor()
    cursor.execute('''
        SELECT succulent_id, source_id, scientific_name 
        FROM succulent_reference 
        WHERE data_source = 'GBIF' 
        AND family = 'Crassulaceae'
        AND source_id IS NOT NULL 
        AND source_id != ''
    ''')
    return cursor.fetchall()

def enhance_record(conn, succulent_id, source_id, scientific_name):
    """Enhance a single record with synonyms and common names"""
    print(f"  Processing: {scientific_name} (ID: {succulent_id})")
    
    synonyms_added = 0
    names_added = 0
    
    # Get and insert synonyms
    synonyms = get_synonyms(source_id)
    for syn in synonyms:
        if insert_synonym(conn, succulent_id, syn['name'], syn['author']):
            synonyms_added += 1
    
    # Get and insert common names
    common_names = get_vernacular_names(source_id)
    for cn in common_names:
        if insert_common_name(conn, succulent_id, cn['name'], cn['language']):
            names_added += 1
    
    print(f"    Added {synonyms_added} synonyms, {names_added} common names")
    
    return synonyms_added, names_added

def main():
    print("GBIF Data Enhancement: Synonyms and Common Names")
    print("=" * 60)
    
    # Connect to database
    conn = sqlite3.connect(DB_PATH)
    print(f"Connected to database: {DB_PATH}\n")
    
    # Get all GBIF records
    print("Fetching GBIF records from database...")
    records = get_all_gbif_records(conn)
    print(f"Found {len(records)} GBIF records to enhance\n")
    
    if not records:
        print("No GBIF records found. Make sure the main import has completed.")
        conn.close()
        return
    
    total_synonyms = 0
    total_names = 0
    
    # Process each record
    for i, (succulent_id, source_id, scientific_name) in enumerate(records, 1):
        if i % 10 == 0:
            print(f"\nProgress: {i}/{len(records)} records processed")
            print(f"Running totals: {total_synonyms} synonyms, {total_names} common names\n")
        
        try:
            syn_count, name_count = enhance_record(conn, succulent_id, source_id, scientific_name)
            total_synonyms += syn_count
            total_names += name_count
        except Exception as e:
            print(f"    Error: {e}")
        
        # Be nice to the API
        time.sleep(0.5)
    
    conn.close()
    
    print(f"\n{'='*60}")
    print(f"Enhancement Complete!")
    print(f"Total synonyms added: {total_synonyms}")
    print(f"Total common names added: {total_names}")
    print(f"{'='*60}")

if __name__ == "__main__":
    main()