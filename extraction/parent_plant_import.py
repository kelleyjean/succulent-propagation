import sqlite3
import csv
from datetime import datetime
import re

# Database configuration
DB_PATH = "/Users/kelleyshann/Documents/repositories/succulent-propagation/succulent_data.db"

# Your plant collection
PLANT_COLLECTION = [
    ("Crassula Globularioides 'Money Maker'", "2025-09-07", 1),
    ("Haworthiopsis Fasciata", "2025-08-16", 1),
    ("Echeveria Lime n Chile", "2025-09-07", 1),
    ("xSedeveria 'Dark Elf'", "2025-09-03", 1),
    ("Echeveria agavoides", "2025-09-15", 1),
    ("Agave isthmensis", "2025-08-31", 1),
    ("Haworthiopsis tessellata", "2025-08-16", 1),
    ("Echeveria 'Blue Bird'", "2025-08-31", 1),
    ("Aloe 'Firecracker'", "2025-09-03", 1),
    ("Echeveria 'Pink Diamond'", "2025-08-22", 1),
    ("Delosperma lehmanii", "2025-08-22", 1),
    ("Echeveria 'Lola'", "2024-07-18", 1),
    ("xSedeveria 'Lilac Mist'", "2024-07-14", 1),
    ("xGraptosedum 'Blue Giant'", "2025-08-06", 1),
    ("Echeveria pulidonis", "2025-09-24", 1),
    ("Opuntia Monacantha Variegata", "2024-07-14", 1),
    ("Echeveria 'Perle von Nurnberg'", "2025-08-13", 1),
    ("Sempervivum 'Pink Lemonade'", "2025-09-29", 1),
    ("Echeveria Vampire 'Red Ball'", "2025-09-29", 1),
    ("Kalanchoe orgyalis 'Copper Spoons'", "2025-09-29", 1),
    ("Sedum 'Pink Berry'", "2025-09-29", 1),
    ("Graptopetalum 'Allen'", "2025-09-29", 1),
    ("Graptoveria White Dew", "2025-09-29", 1),
    ("Echeveria Maroon Hill", "2025-09-29", 1),
    ("Echeveria Orion", "2025-09-29", 2),
    ("xSedeveria 'Blue elf'", "2025-09-29", 1),
    ("Sedum Dazzleberry", "2025-09-29", 1),
    ("Graptopetalum Margrit", "2025-10-02", 1),
    ("Graptopetalum Pentandrum", "2025-10-02", 1),
    ("Echeveria 'Blue Heron'", "2025-10-02", 1),
    ("Graptopetalum 'Marquise de Sevigne'", "2025-10-02", 1),
]

def search_database(conn, search_term):
    """Search for a plant in the database"""
    cursor = conn.cursor()
    
    cursor.execute('''
        SELECT succulent_id, genus, species, scientific_name, family
        FROM succulent_reference
        WHERE LOWER(scientific_name) LIKE LOWER(?)
        LIMIT 5
    ''', (f'%{search_term}%',))
    
    results = cursor.fetchall()
    
    if not results:
        cursor.execute('''
            SELECT succulent_id, genus, species, scientific_name, family
            FROM succulent_reference
            WHERE LOWER(genus) LIKE LOWER(?)
            LIMIT 5
        ''', (f'%{search_term}%',))
        results = cursor.fetchall()
    
    return results

def extract_genus_species(plant_name):
    """Extract genus and species from common plant names"""
    base_name = re.sub(r"'[^']*'", "", plant_name)
    base_name = re.sub(r'"[^"]*"', "", base_name)
    base_name = base_name.replace('x', '').strip()
    
    parts = base_name.split()
    if len(parts) >= 2:
        return parts[0], parts[1] if len(parts) > 1 else ''
    elif len(parts) == 1:
        return parts[0], ''
    return '', ''

def generate_parent_plant_id(plant_name, instance=1):
    """Generate a parent_plant_id from plant name"""
    cultivar_match = re.search(r"'([^']+)'", plant_name)
    if cultivar_match:
        cultivar = cultivar_match.group(1)
        words = cultivar.split()
        if len(words) == 1:
            short = words[0][:4].upper()
        else:
            short = ''.join(w[0].upper() for w in words[:3])
    else:
        genus, species = extract_genus_species(plant_name)
        short = species[:4].upper() if species else genus[:4].upper()
    
    return f"{short}_{instance:02d}"

def create_manual_succulent_entry(conn, plant_name):
    """Create a manual entry in succulent_reference for plants not in GBIF"""
    cursor = conn.cursor()
    
    cursor.execute('SELECT MAX(CAST(succulent_id AS INTEGER)) FROM succulent_reference')
    result = cursor.fetchone()[0]
    next_id = (result + 1) if result else 1
    succulent_id = f"{next_id:05d}"
    
    genus, species = extract_genus_species(plant_name)
    
    cursor.execute('''
        INSERT INTO succulent_reference 
        (succulent_id, genus, species, scientific_name, family, 
         data_source, etl_create_date)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    ''', (succulent_id, genus, species, plant_name, '', 'MANUAL', 
          datetime.now().strftime('%Y-%m-%d %H:%M:%S')))
    
    conn.commit()
    return succulent_id

def insert_parent_plant(conn, parent_plant_id, succulent_id, plant_name, date_obtained, quantity=1):
    """Insert a parent plant record"""
    cursor = conn.cursor()
    
    try:
        cursor.execute('''
            INSERT INTO experimental_parent_plants 
            (parent_plant_id, succulent_id, plant_name, health_status_at_start, 
             date_obtained, location_during_experiment, quantity)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', (parent_plant_id, succulent_id, plant_name, '', date_obtained, '', quantity))
        
        conn.commit()
        return True
    except sqlite3.IntegrityError as e:
        print(f"    Error: {e}")
        return False

def main():
    print("Plant Collection Database Matching")
    print("=" * 60)
    
    conn = sqlite3.connect(DB_PATH)
    print(f"Connected to database: {DB_PATH}\n")
    
    matched = []
    
    for plant_name, date_obtained, quantity in PLANT_COLLECTION:
        print(f"\nProcessing: {plant_name}")
        print(f"  Quantity: {quantity}")
        
        genus, species = extract_genus_species(plant_name)
        search_term = f"{genus} {species}".strip()
        
        print(f"  Searching for: {search_term}")
        
        results = search_database(conn, search_term)
        
        if results:
            print(f"  Found {len(results)} potential matches:")
            for i, (succ_id, gen, sp, sci_name, fam) in enumerate(results, 1):
                print(f"    {i}. [{succ_id}] {sci_name} ({fam})")
            
            best_match = results[0]
            succulent_id = best_match[0]
            scientific_name = best_match[3]
            
            print(f"  Auto-selected: {scientific_name}")
        else:
            print(f"  NO MATCHES FOUND - creating manual entry")
            succulent_id = create_manual_succulent_entry(conn, plant_name)
            print(f"  Created manual succulent_id: {succulent_id}")
        
        for instance in range(1, quantity + 1):
            parent_plant_id = generate_parent_plant_id(plant_name, instance)
            
            print(f"  Creating parent_plant_id: {parent_plant_id}")
            
            if insert_parent_plant(conn, parent_plant_id, succulent_id, 
                                  plant_name, date_obtained, 1):
                print(f"  Success! Added {parent_plant_id}")
                matched.append((plant_name, parent_plant_id, succulent_id))
            else:
                print(f"  Failed to add {parent_plant_id}")
    
    conn.close()
    
    print(f"\n{'='*60}")
    print(f"Matching Complete!")
    print(f"Successfully added: {len(matched)} parent plants")
    print(f"{'='*60}")

if __name__ == "__main__":
    main()