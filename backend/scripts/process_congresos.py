import os
import json
import gspread
import pandas as pd
from datetime import datetime
from pathlib import Path

from clasificador_congresos import clasificar_tematicas
from taxonomia_ulima import TAXONOMIA

# Path to your service account key file
script_dir = os.path.dirname(os.path.abspath(__file__))
json_key_path = os.path.join(script_dir, '..', 'key', 'google_key.json')

# URL of the Google Sheet
SHEET_URL = 'https://docs.google.com/spreadsheets/d/16EQjwWFqkAoW4Y7moGEsEljkskgtSMhS-1TrFtaAU48/edit?pli=1&gid=2063995054#gid=2063995054'


def parse_date(date_val):
    """Parse various date formats to ISO format."""
    if pd.isna(date_val) or date_val is None or date_val == '':
        return None

    if isinstance(date_val, datetime):
        return date_val.strftime('%Y-%m-%d')

    date_str = str(date_val).strip()

    if '/' in date_str:
        try:
            parts = date_str.split('/')
            if len(parts) == 3:
                day, month, year = parts
                # Some sheets might have MM/DD/YYYY or DD/MM/YYYY. Assuming DD/MM/YYYY.
                return f"{year}-{month.zfill(2)}-{day.zfill(2)}"
        except:
            pass

    if '-' in date_str and len(date_str) >= 10:
        return date_str[:10]

    return date_str

def get_deadline_status(deadline_str):
    """Calculate deadline urgency status"""
    if not deadline_str:
        return 'unknown'
    
    try:
        if isinstance(deadline_str, datetime):
            deadline_date = deadline_str
        else:
            deadline_date = datetime.fromisoformat(deadline_str)
        
        today = datetime.now()
        days_until = (deadline_date - today).days
        
        if days_until < 0:
            return 'passed'
        elif days_until <= 30:
            return 'urgent'
        elif days_until <= 90:
            return 'upcoming'
        else:
            return 'future'
    except:
        return 'unknown'

def get_named(row, col_name):
    """Helper to get a value safely from a pandas series (row)"""
    if col_name in row.index:
        val = row[col_name]
        return None if pd.isna(val) else val
    return None

def process_google_sheet_to_json(output_path):
    """Main processing function using Google Sheets API via gspread"""
    
    print(f"Authenticating and accessing Google Sheet...")
    if not os.path.exists(json_key_path):
        raise FileNotFoundError(f"Google key file not found at {json_key_path}")
        
    gc = gspread.service_account(filename=json_key_path)
    
    try:
        spreadsheet = gc.open_by_url(SHEET_URL)
        worksheet = spreadsheet.worksheet('Registro de congresos_validación de integridad')
        data = worksheet.get_all_values()
        
        if not data:
            raise ValueError("Worksheet is empty")
            
        df = pd.DataFrame(data[1:], columns=data[0])
        df.columns = df.columns.str.strip()
        print(f"Data loaded successfully. Found {len(df)} rows.")
        
    except Exception as e:
        print(f"Error reading Google Sheet: {e}")
        return

    congresses = []
    countries = set()
    modalities = {}
    sin_clasificar = {}

    for idx, row in df.iterrows():
        evento = get_named(row, 'Evento')
        nombre = get_named(row, 'Nombre Completo')

        if not evento and not nombre:
            continue

        fecha_inicio = parse_date(get_named(row, 'Fecha inicio'))
        fecha_fin    = parse_date(get_named(row, 'Fecha fin'))
        deadline     = parse_date(get_named(row, 'Deadline'))

        ciudad    = str(get_named(row, 'Ciudad') or '')
        pais      = str(get_named(row, 'Pais') or '')
        modalidad = str(get_named(row, 'Modalidad') or '').strip()
        if modalidad.lower() in ('hibrido', 'híbrido'):
            modalidad = 'Híbrido'

        if pais: countries.add(pais)
        if modalidad: modalities[modalidad] = modalities.get(modalidad, 0) + 1

        tematica_text = get_named(row, 'Tematica')
        if not tematica_text:
             tematica_text = get_named(row, 'Temática')

        lineas, sublineas, temas_sueltos = clasificar_tematicas(tematica_text)
        if temas_sueltos or not lineas:
            sin_clasificar[str(evento or nombre).strip()] = (lineas, temas_sueltos)

        # Integrity Parameters
        integridad = {
            'organizadores': str(get_named(row, 'Organizadores | Patrocinadores') or ''),
            'comite_cientifico': str(get_named(row, 'Comité científico') or ''),
            'programa_temas': str(get_named(row, 'Programa | Temas') or ''),
            'revision_pares': str(get_named(row, 'Revisión por pares') or ''),
            'indexacion_bd': str(get_named(row, 'Indexación en BD') or ''),
            'conflicto_intereses': str(get_named(row, 'Conflicto de intereses') or ''),
            'observaciones': str(get_named(row, 'Observaciones') or ''),
            'conclusiones': str(get_named(row, 'Conclusiones') or '')
        }

        congress = {
            'id': idx + 1,
            'evento': str(evento or ''),
            'nombreCompleto': str(nombre or ''),
            'disciplina': str(get_named(row, 'Disciplina') or ''),
            'linea': lineas,
            'sublinea': sublineas,
            'fechaInicio': fecha_inicio,
            'fechaFin': fecha_fin,
            'lugar': str(get_named(row, 'Lugar') or ''),
            'ciudad': ciudad,
            'pais': pais,
            'modalidad': modalidad,
            'deadline': deadline,
            'deadlineStatus': get_deadline_status(deadline),
            'publicacion': str(get_named(row, 'Publicación') or ''),
            'enlace': str(get_named(row, 'Enlace') or ''),
            'integridad': integridad
        }

        congresses.append(congress)

    
    print(f"Processed {len(congresses)} congresses")
    
    # Create output structure
    output_data = {
        'metadata': {
            'totalCongresses': len(congresses),
            'lastUpdated': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'version': '2.2'
        },
        'taxonomy': TAXONOMIA,
        'congresses': congresses
    }
    
    output_file = Path(output_path)
    output_file.parent.mkdir(parents=True, exist_ok=True)
    
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(output_data, f, ensure_ascii=False, indent=2)
    
    print(f"Successfully created: {output_path}")
    print(f"Statistics:")
    print(f"   - Total congresses: {len(congresses)}")
    print(f"   - Countries: {len(countries)}")
    print(f"   - Modalities: {modalities}")

    # Las temáticas que el vocabulario no reconoce no cuentan: si una debería contar, se agrega a
    # DESCRIPTORES en clasificador_congresos.py
    print(f"\nCongresos sin línea: {[e for e, (lineas, _) in sin_clasificar.items() if not lineas] or 'ninguno'}")
    print(f"Temáticas sin clasificar: {sum(len(t) for _, t in sin_clasificar.values())}")
    for evento, (_, temas) in sin_clasificar.items():
        if temas:
            print(f"   - {evento}: {'; '.join(temas)}")

    return output_data

if __name__ == '__main__':
    script_dir = os.path.dirname(os.path.abspath(__file__))
    root_dir = os.path.join(script_dir, '..', '..')
    json_file = os.path.join(root_dir, 'frontend', 'public', 'congresses.json')
    
    try:
        process_google_sheet_to_json(json_file)
        print("\nData processing complete!")
    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()
