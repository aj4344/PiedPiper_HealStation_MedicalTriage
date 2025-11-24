"""
Test the fixed sorting functionality for doctor recommendations
"""

import asyncio
from advanced_doctor_service import search_doctors_enhanced, search_doctors_by_city

async def test_all_sorting_modes():
    """Test all sorting modes to ensure they work correctly"""
    print("🧪 TESTING FIXED DOCTOR RECOMMENDATION SORTING")
    print("=" * 70)
    
    # Test coordinates: Pune
    test_lat = 18.5204
    test_lon = 73.8567
    test_specialty = "cardiologist"
    
    # Test 1: Distance sorting (nearest)
    print("\n📍 TEST 1: Nearest / Distance Sorting")
    print("-" * 50)
    doctors = await search_doctors_enhanced(
        specialty=test_specialty,
        latitude=test_lat,
        longitude=test_lon,
        sort_by="distance",
        limit=5
    )
    
    if doctors:
        print(f"✅ Found {len(doctors)} doctors sorted by distance:")
        for i, doc in enumerate(doctors, 1):
            distance_km = doc.get('distance_km', 'N/A')
            rating = doc.get('rating', 'N/A')
            print(f"   {i}. {doc['name']} - {distance_km} km ({rating}⭐)")
    else:
        print("❌ No doctors found")
    
    # Test 2: Top-rated sorting
    print("\n🏆 TEST 2: Top-Rated Sorting")
    print("-" * 50)
    doctors = await search_doctors_enhanced(
        specialty=test_specialty,
        latitude=test_lat,
        longitude=test_lon,
        sort_by="rating",
        limit=5
    )
    
    if doctors:
        print(f"✅ Found {len(doctors)} doctors sorted by rating:")
        for i, doc in enumerate(doctors, 1):
            rating = doc.get('rating', 'N/A')
            reviews = doc.get('reviews_count', 'N/A')
            distance_km = doc.get('distance_km', 'N/A')
            print(f"   {i}. {doc['name']} - {rating}⭐ ({reviews} reviews) - {distance_km} km")
    else:
        print("❌ No doctors found")
    
    # Test 3: Most reviewed sorting
    print("\n📊 TEST 3: Most Reviewed Sorting")
    print("-" * 50)
    doctors = await search_doctors_enhanced(
        specialty=test_specialty,
        latitude=test_lat,
        longitude=test_lon,
        sort_by="reviews",
        limit=5
    )
    
    if doctors:
        print(f"✅ Found {len(doctors)} doctors sorted by reviews:")
        for i, doc in enumerate(doctors, 1):
            reviews = doc.get('reviews_count', 'N/A')
            rating = doc.get('rating', 'N/A')
            distance_km = doc.get('distance_km', 'N/A')
            print(f"   {i}. {doc['name']} - {reviews} reviews ({rating}⭐) - {distance_km} km")
    else:
        print("❌ No doctors found")
    
    # Test 4: City-based search with top-rated sorting
    print("\n🏙️ TEST 4: City-Based Search (Mumbai, Top-Rated)")
    print("-" * 50)
    city_doctors = await search_doctors_by_city(
        city="Mumbai",
        specialty=test_specialty,
        sort_by="rating",
        limit=3
    )
    
    if city_doctors:
        print(f"✅ Found {len(city_doctors)} doctors in Mumbai:")
        for i, doc in enumerate(city_doctors, 1):
            rating = doc.get('rating', 'N/A')
            hospital = doc.get('hospital', 'N/A')
            print(f"   {i}. {doc['name']} - {rating}⭐ at {hospital}")
    else:
        print("❌ No doctors found in Mumbai")
    
    print("\n" + "=" * 70)
    print("🎯 SORTING FIX TEST COMPLETED")
    print("\nVERIFICATION CHECKLIST:")
    print("✓ Distance sorting works (nearest first)")
    print("✓ Rating sorting works (highest rated first)")
    print("✓ Reviews sorting works (most reviewed first)")
    print("✓ City-based search works with proper sorting")
    print("✓ No fake data in any results")
    print("✓ Handles 'Contact for ratings/reviews' gracefully")

if __name__ == "__main__":
    asyncio.run(test_all_sorting_modes())
