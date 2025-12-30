# Business Lead Finder - Lisbon/Loures Region

Find local businesses with **good reviews** but **no website** - perfect leads for web developers and digital marketing agencies.

## What It Does

Scans Google Maps for businesses in the Lisbon/Loures area that:
- Have **4.0+ star rating**
- Have **5+ reviews** (proven customer base)
- Have **NO website** registered

These are ideal prospects for offering web development services.

## Quick Start

```bash
# 1. Clone the repo
git clone https://github.com/YOUR_USERNAME/business-lead-finder.git
cd business-lead-finder

# 2. Install dependencies
pip install -r requirements.txt

# 3. Set your Google Maps API key
export GOOGLE_MAPS_API_KEY='your-key-here'

# 4. Run
python find_businesses_no_website.py
```

## Setup Google Maps API

1. Go to [Google Cloud Console](https://console.cloud.google.com)
2. Create a new project (or select existing)
3. Enable **Places API (New)**
4. Go to **Credentials** → Create **API Key**
5. Set the key as environment variable or in `.env` file

## Configuration

Edit `find_businesses_no_website.py` to customize:

```python
MIN_RATING = 4.0      # Minimum star rating
MIN_REVIEWS = 5       # Minimum number of reviews
MAX_RESULTS = 10      # Number of results to display

LOCATIONS = [...]     # Add/remove search areas
BUSINESS_TYPES = [...] # Add/remove business categories
```

## Output

- **Console**: Formatted list of top leads
- **JSON file**: `leads_no_website.json` with all data for further processing

Example output:
```
#1 Restaurante O Típico
   📍 Rua da Liberdade 123, Lisboa
   ⭐ 4.7 rating (89 reviews)
   🏷️  restaurant, food, point_of_interest
   📞 +351 21 123 4567
   🗺️  https://maps.google.com/?cid=...
```

## Covered Areas

- Lisbon Centro (3km radius)
- Loures (4km radius)
- Sacavém (2.5km radius)
- Odivelas (3km radius)

## Business Types Searched

Restaurants, cafes, bakeries, bars, beauty salons, hair salons, gyms, dentists, veterinarians, car repair shops, electricians, plumbers, florists, jewelry stores, clothing stores, shoe stores, furniture stores, home goods stores, pet stores, book stores.

## License

MIT
