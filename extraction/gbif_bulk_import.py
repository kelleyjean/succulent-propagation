import requests
import sqlite3
from datetime import datetime
import time

# Database configuration
DB_PATH = "/Users/kelleyshann/Documents/repositories/succulent-propagation/succulent_data.db"

# GBIF API base URL
GBIF_API = "https://api.gbif.org/v1"

# Succulent families to import
SUCCULENT_FAMILIES = [
    "Crassulaceae",      # Echeveria, Sedum, Kalanchoe, Crassula, etc.
    "Asphodelaceae",     # Aloe, Haworthia
    "Aizoaceae",         # Lithops, Delosperma, ice plants
    "Cactaceae",         # All cacti
    "Apocynaceae",       # Some succulent members
    "Euphorbiaceae",     # Euphorbia (succulent species)
    "Didiereaceae"       # Madagascar succulents
]

def get_family_key(family_name):
    """Get the GBIF taxon key for a family"""
    url = f"{GBIF_API}/species/match"
    params = {
        "name": family_name,
        "rank": "FAMILY"
    }
    
    response = requests.get(url, params=params)
    if response.status_code == 200:
        data = response.json()
        if data.get('matchType') != 'NONE':
            return data.get('usageKey')
    return None

def get_species_in_family(family_key, limit=1000):
    """Get all species for a given family key"""
    species_list = []
    offset = 0
    
    while True:
        url = f"{GBIF_API}/species/{family_key}/children"
        params = {
            "limit": limit,
            "offset": offset
        }
        
        print(f"  Fetching records {offset} to {offset + limit}...")
        response = requests.get(url, params=params)
        
        if response.status_code != 200:
            print(f"  Error: {response.status_code}")
            break
            
        data = response.json()
        results = data.get('results', [])
        
        if not results:
            break
            
        species_list.extend(results)
        
        if data.get('endOfRecords', False):
            break
            
        offset += limit
        time.sleep(0.5)  # Be nice to the API
    
    return species_list

def get_all_species_in_family(family_key):
    """Get all species in a family by first getting genera, then species in each genus"""
    all_species = []
    
    # First, get all genera in the family
    print(f"  Fetching genera in family...")
    genera = get_species_in_family(family_key, limit=1000)
    genera_only = [g for g in genera if g.get('rank') == 'GENUS']
    print(f"  Found {len(genera_only)} genera")
    
    # Then get species for each genus
    for i, genus in enumerate(genera_only, 1):
        genus_name = genus.get('canonicalName', 'Unknown')
        genus_key = genus.get('key')
        
        print(f"    Processing genus {i}/{len(genera_only)}: {genus_name}")
        
        species_in_genus = get_species_in_family(genus_key, limit=1000)
        species_only = [s for s in species_in_genus if s.get('rank') == 'SPECIES']
        
        print(f"      Found {len(species_only)} species")
        all_species.extend(species_only)
        
        time.sleep(0.3)  # Be nice to the API
    
    return all_species

def get_species_details(species_key):
    """Get detailed information for a species"""
    url = f"{GBIF_API}/species/{species_key}"
    response = requests.get(url)
    
    if response.status_code == 200:
        return response.json()
    return None

def transform_gbif_to_db(gbif_record, succulent_id):
    """Transform GBIF record to our database format"""
    
    # Build scientific name
    scientific_name = gbif_record.get('scientificName', '')
    if not scientific_name:
        canonical = gbif_record.get('canonicalName', '')
        authorship = gbif_record.get('authorship', '')
        scientific_name = f"{canonical} {authorship}".strip()
    
    db_record = {
        'succulent_id': succulent_id,
        'genus': gbif_record.get('genus', ''),
        'species': gbif_record.get('species', '') or gbif_record.get('specificEpithet', ''),
        'subspecies': '',  # GBIF uses different structure
        'variety': '',
        'cultivar': '',  # GBIF doesn't have cultivars
        'scientific_name': scientific_name,
        'taxonomic_status': gbif_record.get('taxonomicStatus', ''),
        'family': gbif_record.get('family', ''),
        'subfamily': gbif_record.get('subfamily', ''),
        'growth_habit': '',  # Not in GBIF
        'typical_size_cm': '',  # Not in GBIF
        'native_range': '',  # Would need additional API calls
        'notes': '',
        'image_url': '',  # GBIF has images but complex structure
        'data_source': 'GBIF',
        'source_id': str(gbif_record.get('key', '')),
        'etl_create_date': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
        'etl_update_date': None
    }
    
    return db_record

def insert_succulent(conn, record):
    """Insert a succulent record into the database"""
    cursor = conn.cursor()
    
    cursor.execute('''
        INSERT OR IGNORE INTO succulent_reference 
        (succulent_id, genus, species, subspecies, variety, cultivar, scientific_name,
         taxonomic_status, family, subfamily, growth_habit, typical_size_cm,
         native_range, notes, image_url, data_source, source_id, etl_create_date, etl_update_date)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    ''', (
        record['succulent_id'],
        record['genus'],
        record['species'],
        record['subspecies'],
        record['variety'],
        record['cultivar'],
        record['scientific_name'],
        record['taxonomic_status'],
        record['family'],
        record['subfamily'],
        record['growth_habit'],
        record['typical_size_cm'],
        record['native_range'],
        record['notes'],
        record['image_url'],
        record['data_source'],
        record['source_id'],
        record['etl_create_date'],
        record['etl_update_date']
    ))
    
    conn.commit()

def get_next_succulent_id(conn):
    """Get the next available succulent_id"""
    cursor = conn.cursor()
    cursor.execute('SELECT MAX(CAST(succulent_id AS INTEGER)) FROM succulent_reference')
    result = cursor.fetchone()[0]
    
    if result is None:
        return 1
    return result + 1

def import_family(conn, family_name):
    """Import all species from a family"""
    print(f"\n{'='*60}")
    print(f"Processing family: {family_name}")
    print(f"{'='*60}")
    
    # Get family key
    family_key = get_family_key(family_name)
    if not family_key:
        print(f"  Could not find family key for {family_name}")
        return 0
    
    print(f"  Found family key: {family_key}")
    
    # Get all species in family (through genera)
    species_list = get_all_species_in_family(family_key)  # NEW FUNCTION
    print(f"  Total species found: {len(species_list)}")
    
    # DEBUG: Show first few species
    if species_list:
        print(f"  Sample species:")
        for s in species_list[:3]:
            print(f"    - {s.get('canonicalName', 'Unknown')}")
    else:
        print(f"  No species found!")
        return 0
    
    # Get current max ID
    next_id = get_next_succulent_id(conn)
    
    # Process each species
    inserted = 0
    for i, species in enumerate(species_list, 1):
        species_name = species.get('canonicalName', 'Unknown')
        
        if i % 50 == 0:
            print(f"  Progress: {i}/{len(species_list)} species processed...")
        
        # Transform to our format
        succulent_id = f"{next_id:05d}"
        db_record = transform_gbif_to_db(species, succulent_id)
        
        # Insert into database
        try:
            insert_succulent(conn, db_record)
            inserted += 1
            next_id += 1
        except Exception as e:
            print(f"  Error inserting {species_name}: {e}")
    
    print(f"  Inserted {inserted} species from {family_name}")
    return inserted


def main():
    print("GBIF Succulent Database Import")
    print("=" * 60)
    
    # Connect to database
    conn = sqlite3.connect(DB_PATH)
    print(f"✓ Connected to database: {DB_PATH}\n")
    
    total_imported = 0
    
    # Import each family
    for family in SUCCULENT_FAMILIES:
        try:
            count = import_family(conn, family)
            total_imported += count
        except Exception as e:
            print(f"✗ Error processing {family}: {e}")
    
    conn.close()
    
    print(f"\n{'='*60}")
    print(f"Import Complete!")
    print(f"Total species imported: {total_imported}")
    print(f"{'='*60}")

if __name__ == "__main__":
    main()