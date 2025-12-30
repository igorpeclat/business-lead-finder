#!/usr/bin/env python3
"""
Business Lead Finder - Lisbon/Loures Region
Finds businesses with good reviews (4.0+) but NO website.
Perfect for web development/marketing lead generation.

Requirements:
    pip install googlemaps python-dotenv tabulate

Setup:
    1. Get a Google Maps API key from https://console.cloud.google.com
    2. Enable "Places API" and "Places API (New)" in your project
    3. Create a .env file with: GOOGLE_MAPS_API_KEY=your_key_here
       OR set the environment variable directly
"""

import os
import json
from dataclasses import dataclass
from typing import Optional
import requests
from dotenv import load_dotenv

load_dotenv()

# Configuration
API_KEY = os.getenv("GOOGLE_MAPS_API_KEY")
MIN_RATING = 4.0
MIN_REVIEWS = 5
MAX_RESULTS = 10

# Lisbon/Loures area coordinates
LOCATIONS = [
    {"name": "Lisbon Centro", "lat": 38.7223, "lng": -9.1393, "radius": 3000},
    {"name": "Loures", "lat": 38.8308, "lng": -9.1684, "radius": 4000},
    {"name": "Sacavém", "lat": 38.7917, "lng": -9.1089, "radius": 2500},
    {"name": "Odivelas", "lat": 38.7934, "lng": -9.1848, "radius": 3000},
]

# Business types to search (Google Places API types)
BUSINESS_TYPES = [
    "restaurant",
    "cafe",
    "bakery",
    "bar",
    "beauty_salon",
    "hair_care",
    "gym",
    "dentist",
    "veterinary_care",
    "car_repair",
    "electrician",
    "plumber",
    "florist",
    "jewelry_store",
    "clothing_store",
    "shoe_store",
    "furniture_store",
    "home_goods_store",
    "pet_store",
    "book_store",
]


@dataclass
class Business:
    name: str
    address: str
    rating: float
    review_count: int
    types: list
    phone: Optional[str]
    google_maps_url: str
    place_id: str
    location_area: str

    def __str__(self):
        return f"{self.name} | ⭐{self.rating} ({self.review_count} reviews) | {self.address}"


def search_nearby_places(lat: float, lng: float, radius: int, included_types: list) -> list:
    """Search for places using Google Places API (New)"""
    url = "https://places.googleapis.com/v1/places:searchNearby"
    
    headers = {
        "Content-Type": "application/json",
        "X-Goog-Api-Key": API_KEY,
        "X-Goog-FieldMask": "places.id,places.displayName,places.formattedAddress,places.rating,places.userRatingCount,places.types,places.nationalPhoneNumber,places.websiteUri,places.googleMapsUri"
    }
    
    payload = {
        "maxResultCount": 20,
        "locationRestriction": {
            "circle": {
                "center": {"latitude": lat, "longitude": lng},
                "radius": radius
            }
        },
        "includedTypes": included_types,
        "languageCode": "pt"
    }
    
    try:
        response = requests.post(url, headers=headers, json=payload, timeout=30)
        response.raise_for_status()
        return response.json().get("places", [])
    except requests.exceptions.RequestException as e:
        print(f"  ⚠️  API Error: {e}")
        return []


def filter_no_website_good_reviews(places: list, location_name: str) -> list[Business]:
    """Filter places that have good reviews but NO website"""
    businesses = []
    
    for place in places:
        # Skip if has website
        if "websiteUri" in place:
            continue
        
        rating = place.get("rating", 0)
        review_count = place.get("userRatingCount", 0)
        
        # Filter by minimum rating and review count
        if rating >= MIN_RATING and review_count >= MIN_REVIEWS:
            business = Business(
                name=place.get("displayName", {}).get("text", "Unknown"),
                address=place.get("formattedAddress", "N/A"),
                rating=rating,
                review_count=review_count,
                types=place.get("types", []),
                phone=place.get("nationalPhoneNumber"),
                google_maps_url=place.get("googleMapsUri", ""),
                place_id=place.get("id", ""),
                location_area=location_name
            )
            businesses.append(business)
    
    return businesses


def get_place_details(place_id: str) -> dict:
    """Get detailed info for a specific place (for additional verification)"""
    url = f"https://places.googleapis.com/v1/places/{place_id}"
    
    headers = {
        "X-Goog-Api-Key": API_KEY,
        "X-Goog-FieldMask": "id,displayName,formattedAddress,rating,userRatingCount,websiteUri,nationalPhoneNumber,internationalPhoneNumber,googleMapsUri,types,reviews"
    }
    
    try:
        response = requests.get(url, headers=headers, timeout=30)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        print(f"  ⚠️  Details Error: {e}")
        return {}


def main():
    if not API_KEY:
        print("❌ ERROR: GOOGLE_MAPS_API_KEY not found!")
        print("\nSetup instructions:")
        print("1. Go to https://console.cloud.google.com")
        print("2. Create a project and enable 'Places API (New)'")
        print("3. Create an API key in 'Credentials'")
        print("4. Set it as environment variable or in .env file:")
        print("   export GOOGLE_MAPS_API_KEY='your-api-key-here'")
        return

    print("=" * 70)
    print("🔍 BUSINESS LEAD FINDER - Lisbon/Loures Region")
    print("   Finding businesses with GOOD REVIEWS but NO WEBSITE")
    print("=" * 70)
    print(f"\n📋 Criteria: Rating ≥ {MIN_RATING} ⭐ | Reviews ≥ {MIN_REVIEWS}")
    print(f"📍 Searching in: {', '.join(loc['name'] for loc in LOCATIONS)}")
    print("-" * 70)

    all_businesses: list[Business] = []
    seen_ids = set()

    for location in LOCATIONS:
        print(f"\n🔎 Searching in {location['name']}...")
        
        # Search in batches of business types (API limits types per request)
        for i in range(0, len(BUSINESS_TYPES), 5):
            type_batch = BUSINESS_TYPES[i:i+5]
            places = search_nearby_places(
                lat=location["lat"],
                lng=location["lng"],
                radius=location["radius"],
                included_types=type_batch
            )
            
            businesses = filter_no_website_good_reviews(places, location["name"])
            
            for biz in businesses:
                if biz.place_id not in seen_ids:
                    seen_ids.add(biz.place_id)
                    all_businesses.append(biz)
                    print(f"   ✅ Found: {biz.name} ({biz.rating}⭐, {biz.review_count} reviews)")

    # Sort by rating and review count
    all_businesses.sort(key=lambda x: (x.rating, x.review_count), reverse=True)

    print("\n" + "=" * 70)
    print(f"📊 RESULTS: Top {min(MAX_RESULTS, len(all_businesses))} Businesses Without Websites")
    print("=" * 70)

    if not all_businesses:
        print("\n⚠️  No businesses found matching criteria.")
        print("   This could mean:")
        print("   - API key issues (check your quota/billing)")
        print("   - Most businesses in this area have websites")
        print("   - Try adjusting MIN_RATING or MIN_REVIEWS thresholds")
        return

    # Display top results
    for i, biz in enumerate(all_businesses[:MAX_RESULTS], 1):
        print(f"\n{'─' * 60}")
        print(f"#{i} {biz.name}")
        print(f"   📍 {biz.address}")
        print(f"   ⭐ {biz.rating} rating ({biz.review_count} reviews)")
        print(f"   🏷️  {', '.join(biz.types[:3])}")
        if biz.phone:
            print(f"   📞 {biz.phone}")
        print(f"   🗺️  {biz.google_maps_url}")
        print(f"   📌 Area: {biz.location_area}")

    # Save to JSON for later use
    output_file = "leads_no_website.json"
    output_data = [
        {
            "name": b.name,
            "address": b.address,
            "rating": b.rating,
            "reviews": b.review_count,
            "phone": b.phone,
            "types": b.types,
            "google_maps": b.google_maps_url,
            "area": b.location_area
        }
        for b in all_businesses[:MAX_RESULTS]
    ]
    
    with open(output_file, "w", encoding="utf-8") as f:
        json.dump(output_data, f, ensure_ascii=False, indent=2)
    
    print(f"\n{'─' * 60}")
    print(f"💾 Results saved to: {output_file}")
    print(f"📈 Total found: {len(all_businesses)} businesses without websites")
    print("=" * 70)


if __name__ == "__main__":
    main()
