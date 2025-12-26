# Complete Guide: Overpass API for Hospital Search

> **For MedMind AI - Medical Emergency Triage Application in India**

## Table of Contents
1. [Quick Start (Copy-Paste Ready)](#1-quick-start-copy-paste-ready)
2. [API Overview](#2-api-overview)
3. [Query Syntax Explained](#3-query-syntax-explained)
4. [Healthcare-Specific Tags](#4-healthcare-specific-tags-in-openstreetmap)
5. [Python Backend Implementation](#5-python-backend-implementation)
6. [JavaScript/React Frontend](#6-javascriptreact-frontend)
7. [Alternative Endpoints & Mirrors](#7-alternative-endpoints--mirrors)
8. [Best Practices](#8-best-practices)
9. [Gotchas & Limitations](#9-gotchas--limitations)

---

## 1. Quick Start (Copy-Paste Ready)

### Minimal Python Example

```python
import requests

def find_hospitals_nearby(lat: float, lon: float, radius_km: float = 5) -> list:
    """Find hospitals within radius_km of given coordinates."""
    
    radius_meters = radius_km * 1000
    
    query = f"""
    [out:json][timeout:25];
    (
      node["amenity"="hospital"](around:{radius_meters},{lat},{lon});
      way["amenity"="hospital"](around:{radius_meters},{lat},{lon});
      relation["amenity"="hospital"](around:{radius_meters},{lat},{lon});
    );
    out center;
    """
    
    response = requests.post(
        "https://overpass-api.de/api/interpreter",
        data={"data": query},
        timeout=30
    )
    response.raise_for_status()
    
    return response.json().get("elements", [])

# Example: Find hospitals near Mumbai
hospitals = find_hospitals_nearby(19.0760, 72.8777, radius_km=10)
print(f"Found {len(hospitals)} hospitals")
```

### Test the Query First (Overpass Turbo)

Visit [https://overpass-turbo.eu/](https://overpass-turbo.eu/) and paste:

```
[out:json][timeout:25];
(
  node["amenity"="hospital"](around:5000,19.0760,72.8777);
  way["amenity"="hospital"](around:5000,19.0760,72.8777);
  relation["amenity"="hospital"](around:5000,19.0760,72.8777);
);
out center;
```

Click "Run" to see hospitals near Mumbai on the map!

---

## 2. API Overview

### Key Points

| Feature | Details |
|---------|---------|
| **API Key Required?** | ❌ **NO** - Completely free, no registration |
| **Main Endpoint** | `https://overpass-api.de/api/interpreter` |
| **Request Method** | Both GET and POST (POST recommended for complex queries) |
| **Response Format** | JSON (default), XML, CSV |
| **Rate Limit** | ~10,000 queries/day, <1 GB data/day |
| **Default Timeout** | 180 seconds |

### API Endpoint

```
POST https://overpass-api.de/api/interpreter
Content-Type: application/x-www-form-urlencoded

Body: data=<your_overpass_query>
```

### Response Format Settings

```
[out:json]    → JSON output (recommended)
[out:xml]     → XML output
[out:csv(...)] → CSV output
[timeout:25]  → 25 second timeout
```

---

## 3. Query Syntax Explained

### Basic Structure

```
[out:json][timeout:25];    // Settings
(                          // Union block - combine results
  node[...](filter);       // Query nodes
  way[...](filter);        // Query ways (areas)
  relation[...](filter);   // Query relations
);
out center;                // Output with center coordinates
```

### The `around` Filter (Most Important for Your Use Case!)

The `around` filter searches within a radius from a point:

```
(around:<radius_in_meters>,<latitude>,<longitude>)
```

**Example:** Hospitals within 10km of Delhi:
```
node["amenity"="hospital"](around:10000,28.6139,77.2090);
```

### Common Filters

| Filter | Description | Example |
|--------|-------------|---------|
| `around:` | Radius from point (meters) | `(around:5000,lat,lon)` |
| `bbox` | Bounding box | `(south,west,north,east)` |
| `area` | Within named area | `(area.india)` |
| Tag filter | Match tag value | `["amenity"="hospital"]` |
| Tag exists | Has tag | `["emergency"]` |

### Output Modes

| Mode | Description |
|------|-------------|
| `out;` | Basic output (IDs, tags) |
| `out center;` | Include center coordinates for ways/relations |
| `out body;` | Include all node members |
| `out geom;` | Include full geometry |
| `out meta;` | Include metadata (user, timestamp) |

**For hospitals, use `out center;`** - this gives you the center point of hospital buildings/areas.

---

## 4. Healthcare-Specific Tags in OpenStreetMap

### Primary Hospital Tags

| Tag | Description | Usage |
|-----|-------------|-------|
| `amenity=hospital` | **Primary tag** - Inpatient hospital | Most common, use this! |
| `healthcare=hospital` | Duplicate of above | Also query this for completeness |
| `amenity=clinic` | Outpatient clinic | 10+ staff, no inpatient |
| `amenity=doctors` | Doctor's office | Small practice |

### Emergency Services Tags

| Tag | Description |
|-----|-------------|
| `emergency=yes` | Has emergency department |
| `emergency=no` | No emergency department |
| `emergency=emergency_ward_entrance` | Location of ER entrance |

### Additional Useful Tags

| Tag | Description |
|-----|-------------|
| `name=*` | Hospital name |
| `phone=*` | Contact phone |
| `contact:phone=*` | Alternative phone tag |
| `website=*` | Hospital website |
| `contact:website=*` | Alternative website tag |
| `addr:street=*` | Street address |
| `addr:city=*` | City |
| `addr:postcode=*` | PIN code |
| `opening_hours=24/7` | 24-hour service |
| `beds=*` | Number of beds |
| `healthcare:speciality=*` | Medical specialties |
| `operator=*` | Operating organization |
| `operator:type=government` | Government hospital |
| `operator:type=private` | Private hospital |

### Query for Emergency Hospitals Only

```
[out:json][timeout:25];
(
  node["amenity"="hospital"]["emergency"="yes"](around:10000,lat,lon);
  way["amenity"="hospital"]["emergency"="yes"](around:10000,lat,lon);
);
out center;
```

### Query for 24/7 Facilities

```
[out:json][timeout:25];
(
  node["amenity"="hospital"]["opening_hours"="24/7"](around:10000,lat,lon);
  way["amenity"="hospital"]["opening_hours"="24/7"](around:10000,lat,lon);
);
out center;
```

---

## 5. Python Backend Implementation

### Complete Production-Ready Service

```python
"""
Overpass API Hospital Search Service
For MedMind AI - Medical Emergency Triage Application
"""

import requests
import logging
from typing import Optional
from dataclasses import dataclass
from math import radians, cos, sin, asin, sqrt

logger = logging.getLogger(__name__)

# Overpass API Endpoints (with fallbacks)
OVERPASS_ENDPOINTS = [
    "https://overpass-api.de/api/interpreter",
    "https://overpass.kumi.systems/api/interpreter",  # Mirror
    "https://z.overpass-api.de/api/interpreter",      # Backup
]

@dataclass
class Hospital:
    """Parsed hospital data from Overpass API."""
    osm_id: int
    osm_type: str  # 'node', 'way', or 'relation'
    name: str
    lat: float
    lon: float
    phone: Optional[str] = None
    website: Optional[str] = None
    address: Optional[str] = None
    emergency: Optional[bool] = None
    beds: Optional[int] = None
    operator: Optional[str] = None
    distance_km: Optional[float] = None


def haversine_distance(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Calculate distance between two points in kilometers."""
    R = 6371  # Earth's radius in km
    
    lat1, lon1, lat2, lon2 = map(radians, [lat1, lon1, lat2, lon2])
    dlat = lat2 - lat1
    dlon = lon2 - lon1
    
    a = sin(dlat/2)**2 + cos(lat1) * cos(lat2) * sin(dlon/2)**2
    c = 2 * asin(sqrt(a))
    
    return R * c


def build_hospital_query(
    lat: float, 
    lon: float, 
    radius_km: float = 10,
    emergency_only: bool = False,
    include_clinics: bool = False
) -> str:
    """
    Build Overpass QL query for hospitals near coordinates.
    
    Args:
        lat: Latitude of search center
        lon: Longitude of search center
        radius_km: Search radius in kilometers
        emergency_only: Only return hospitals with emergency=yes
        include_clinics: Also include clinics in results
    
    Returns:
        Overpass QL query string
    """
    radius_meters = int(radius_km * 1000)
    
    # Build emergency filter if requested
    emergency_filter = '["emergency"="yes"]' if emergency_only else ""
    
    # Build query parts for hospitals
    hospital_queries = f"""
      node["amenity"="hospital"]{emergency_filter}(around:{radius_meters},{lat},{lon});
      way["amenity"="hospital"]{emergency_filter}(around:{radius_meters},{lat},{lon});
      relation["amenity"="hospital"]{emergency_filter}(around:{radius_meters},{lat},{lon});
      node["healthcare"="hospital"]{emergency_filter}(around:{radius_meters},{lat},{lon});
      way["healthcare"="hospital"]{emergency_filter}(around:{radius_meters},{lat},{lon});
    """
    
    # Optionally include clinics
    clinic_queries = ""
    if include_clinics:
        clinic_queries = f"""
      node["amenity"="clinic"](around:{radius_meters},{lat},{lon});
      way["amenity"="clinic"](around:{radius_meters},{lat},{lon});
        """
    
    query = f"""
    [out:json][timeout:25];
    (
      {hospital_queries}
      {clinic_queries}
    );
    out center;
    """
    
    return query


def parse_hospital_element(element: dict, user_lat: float, user_lon: float) -> Hospital:
    """
    Parse a single OSM element into a Hospital object.
    
    Args:
        element: Raw OSM element from Overpass API
        user_lat: User's latitude (for distance calculation)
        user_lon: User's longitude (for distance calculation)
    
    Returns:
        Hospital object with parsed data
    """
    tags = element.get("tags", {})
    
    # Get coordinates - for ways/relations, use center
    if element["type"] == "node":
        lat = element.get("lat")
        lon = element.get("lon")
    else:
        # Ways and relations have center coordinates when using "out center"
        center = element.get("center", {})
        lat = center.get("lat") or element.get("lat")
        lon = center.get("lon") or element.get("lon")
    
    # Parse address components
    address_parts = []
    if tags.get("addr:street"):
        addr_str = tags.get("addr:street")
        if tags.get("addr:housenumber"):
            addr_str = f"{tags.get('addr:housenumber')} {addr_str}"
        address_parts.append(addr_str)
    if tags.get("addr:city"):
        address_parts.append(tags.get("addr:city"))
    if tags.get("addr:postcode"):
        address_parts.append(tags.get("addr:postcode"))
    
    address = ", ".join(address_parts) if address_parts else None
    
    # Parse phone (try multiple tag variants)
    phone = (
        tags.get("phone") or 
        tags.get("contact:phone") or 
        tags.get("telephone") or
        None
    )
    
    # Parse website
    website = (
        tags.get("website") or 
        tags.get("contact:website") or 
        tags.get("url") or
        None
    )
    
    # Parse emergency status
    emergency_tag = tags.get("emergency", "").lower()
    if emergency_tag == "yes":
        emergency = True
    elif emergency_tag == "no":
        emergency = False
    else:
        emergency = None  # Unknown
    
    # Parse beds
    beds = None
    if tags.get("beds"):
        try:
            beds = int(tags.get("beds"))
        except ValueError:
            pass
    
    # Calculate distance from user
    distance_km = None
    if lat and lon:
        distance_km = round(haversine_distance(user_lat, user_lon, lat, lon), 2)
    
    return Hospital(
        osm_id=element.get("id"),
        osm_type=element.get("type"),
        name=tags.get("name", "Unknown Hospital"),
        lat=lat,
        lon=lon,
        phone=phone,
        website=website,
        address=address,
        emergency=emergency,
        beds=beds,
        operator=tags.get("operator"),
        distance_km=distance_km
    )


def search_hospitals(
    lat: float,
    lon: float,
    radius_km: float = 10,
    emergency_only: bool = False,
    include_clinics: bool = False,
    max_results: int = 20
) -> list[Hospital]:
    """
    Search for hospitals near given coordinates using Overpass API.
    
    Args:
        lat: Latitude of search center
        lon: Longitude of search center
        radius_km: Search radius in kilometers (default: 10)
        emergency_only: Only return hospitals with emergency departments
        include_clinics: Include clinics in results
        max_results: Maximum number of results to return
    
    Returns:
        List of Hospital objects, sorted by distance
    
    Raises:
        requests.RequestException: If API request fails
    """
    query = build_hospital_query(
        lat=lat,
        lon=lon,
        radius_km=radius_km,
        emergency_only=emergency_only,
        include_clinics=include_clinics
    )
    
    logger.info(f"Searching hospitals within {radius_km}km of ({lat}, {lon})")
    
    # Try endpoints in order until one succeeds
    last_error = None
    for endpoint in OVERPASS_ENDPOINTS:
        try:
            response = requests.post(
                endpoint,
                data={"data": query},
                headers={"Content-Type": "application/x-www-form-urlencoded"},
                timeout=30
            )
            response.raise_for_status()
            
            data = response.json()
            elements = data.get("elements", [])
            
            logger.info(f"Found {len(elements)} raw results from Overpass API")
            
            # Parse and deduplicate results
            hospitals = []
            seen_ids = set()
            
            for element in elements:
                osm_id = element.get("id")
                if osm_id in seen_ids:
                    continue
                seen_ids.add(osm_id)
                
                try:
                    hospital = parse_hospital_element(element, lat, lon)
                    if hospital.lat and hospital.lon:  # Only include if we have coordinates
                        hospitals.append(hospital)
                except Exception as e:
                    logger.warning(f"Failed to parse hospital element: {e}")
                    continue
            
            # Sort by distance
            hospitals.sort(key=lambda h: h.distance_km or float('inf'))
            
            # Limit results
            hospitals = hospitals[:max_results]
            
            logger.info(f"Returning {len(hospitals)} hospitals after filtering")
            return hospitals
            
        except requests.RequestException as e:
            logger.warning(f"Endpoint {endpoint} failed: {e}")
            last_error = e
            continue
    
    # All endpoints failed
    raise last_error or Exception("All Overpass API endpoints failed")


def format_hospital_for_response(hospital: Hospital) -> dict:
    """Format Hospital object for API response."""
    return {
        "osm_id": hospital.osm_id,
        "osm_type": hospital.osm_type,
        "name": hospital.name,
        "latitude": hospital.lat,
        "longitude": hospital.lon,
        "phone": hospital.phone,
        "website": hospital.website,
        "address": hospital.address,
        "has_emergency": hospital.emergency,
        "beds": hospital.beds,
        "operator": hospital.operator,
        "distance_km": hospital.distance_km,
        "google_maps_url": f"https://www.google.com/maps/dir/?api=1&destination={hospital.lat},{hospital.lon}" if hospital.lat and hospital.lon else None
    }


# ============================================
# FastAPI Integration Example
# ============================================

"""
from fastapi import APIRouter, HTTPException, Query

router = APIRouter()

@router.get("/api/hospitals/nearby")
async def get_nearby_hospitals(
    lat: float = Query(..., description="Latitude of search center"),
    lon: float = Query(..., description="Longitude of search center"),
    radius_km: float = Query(10, ge=1, le=50, description="Search radius in km"),
    emergency_only: bool = Query(False, description="Only return hospitals with ER"),
    include_clinics: bool = Query(False, description="Include clinics in results")
):
    try:
        hospitals = search_hospitals(
            lat=lat,
            lon=lon,
            radius_km=radius_km,
            emergency_only=emergency_only,
            include_clinics=include_clinics
        )
        
        return {
            "success": True,
            "count": len(hospitals),
            "search_center": {"lat": lat, "lon": lon},
            "radius_km": radius_km,
            "hospitals": [format_hospital_for_response(h) for h in hospitals]
        }
    
    except requests.RequestException as e:
        raise HTTPException(status_code=503, detail=f"Overpass API unavailable: {str(e)}")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
"""


# ============================================
# Example Usage
# ============================================

if __name__ == "__main__":
    # Test: Find hospitals near AIIMS Delhi
    test_lat = 28.5672  # AIIMS Delhi
    test_lon = 77.2100
    
    print(f"\n🏥 Searching for hospitals near ({test_lat}, {test_lon})...\n")
    
    try:
        hospitals = search_hospitals(
            lat=test_lat,
            lon=test_lon,
            radius_km=5,
            emergency_only=False,
            include_clinics=False,
            max_results=10
        )
        
        print(f"Found {len(hospitals)} hospitals:\n")
        
        for i, h in enumerate(hospitals, 1):
            print(f"{i}. {h.name}")
            print(f"   Distance: {h.distance_km} km")
            print(f"   Coordinates: ({h.lat}, {h.lon})")
            if h.phone:
                print(f"   Phone: {h.phone}")
            if h.emergency is not None:
                print(f"   Emergency: {'Yes' if h.emergency else 'No'}")
            if h.address:
                print(f"   Address: {h.address}")
            print()
            
    except Exception as e:
        print(f"Error: {e}")
```

---

## 6. JavaScript/React Frontend

### CORS Consideration

⚠️ **Important:** The main Overpass API (`overpass-api.de`) **does support CORS**, so you can call it directly from the browser. However, for production apps, it's recommended to:

1. Proxy through your backend (to add caching and rate limiting)
2. Use a mirror like `overpass.kumi.systems` as fallback

### React Hook for Hospital Search

```javascript
// hooks/useHospitalSearch.js

import { useState, useCallback } from 'react';

const OVERPASS_ENDPOINTS = [
  'https://overpass-api.de/api/interpreter',
  'https://overpass.kumi.systems/api/interpreter',
];

/**
 * Build Overpass query for hospitals
 */
const buildQuery = (lat, lon, radiusKm = 10, emergencyOnly = false) => {
  const radiusMeters = radiusKm * 1000;
  const emergencyFilter = emergencyOnly ? '["emergency"="yes"]' : '';
  
  return `
    [out:json][timeout:25];
    (
      node["amenity"="hospital"]${emergencyFilter}(around:${radiusMeters},${lat},${lon});
      way["amenity"="hospital"]${emergencyFilter}(around:${radiusMeters},${lat},${lon});
      relation["amenity"="hospital"]${emergencyFilter}(around:${radiusMeters},${lat},${lon});
    );
    out center;
  `;
};

/**
 * Calculate distance between two points (Haversine formula)
 */
const calculateDistance = (lat1, lon1, lat2, lon2) => {
  const R = 6371; // Earth's radius in km
  const dLat = (lat2 - lat1) * Math.PI / 180;
  const dLon = (lon2 - lon1) * Math.PI / 180;
  const a = 
    Math.sin(dLat/2) * Math.sin(dLat/2) +
    Math.cos(lat1 * Math.PI / 180) * Math.cos(lat2 * Math.PI / 180) * 
    Math.sin(dLon/2) * Math.sin(dLon/2);
  const c = 2 * Math.atan2(Math.sqrt(a), Math.sqrt(1-a));
  return (R * c).toFixed(2);
};

/**
 * Parse OSM element to hospital object
 */
const parseHospital = (element, userLat, userLon) => {
  const tags = element.tags || {};
  
  // Get coordinates
  let lat, lon;
  if (element.type === 'node') {
    lat = element.lat;
    lon = element.lon;
  } else {
    // Ways and relations use center
    lat = element.center?.lat || element.lat;
    lon = element.center?.lon || element.lon;
  }
  
  return {
    osmId: element.id,
    osmType: element.type,
    name: tags.name || 'Unknown Hospital',
    lat,
    lon,
    phone: tags.phone || tags['contact:phone'] || null,
    website: tags.website || tags['contact:website'] || null,
    address: [
      tags['addr:street'],
      tags['addr:city'],
      tags['addr:postcode']
    ].filter(Boolean).join(', ') || null,
    hasEmergency: tags.emergency === 'yes' ? true : 
                  tags.emergency === 'no' ? false : null,
    beds: tags.beds ? parseInt(tags.beds) : null,
    operator: tags.operator || null,
    distanceKm: lat && lon ? calculateDistance(userLat, userLon, lat, lon) : null,
    googleMapsUrl: lat && lon ? 
      `https://www.google.com/maps/dir/?api=1&destination=${lat},${lon}` : null
  };
};

/**
 * Custom hook for hospital search
 */
export const useHospitalSearch = () => {
  const [hospitals, setHospitals] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  const searchHospitals = useCallback(async ({
    lat,
    lon,
    radiusKm = 10,
    emergencyOnly = false,
    maxResults = 20
  }) => {
    setLoading(true);
    setError(null);
    
    const query = buildQuery(lat, lon, radiusKm, emergencyOnly);
    
    // Try endpoints in order
    for (const endpoint of OVERPASS_ENDPOINTS) {
      try {
        const response = await fetch(endpoint, {
          method: 'POST',
          headers: {
            'Content-Type': 'application/x-www-form-urlencoded',
          },
          body: `data=${encodeURIComponent(query)}`,
        });
        
        if (!response.ok) {
          throw new Error(`HTTP ${response.status}`);
        }
        
        const data = await response.json();
        const elements = data.elements || [];
        
        // Parse, dedupe, and sort by distance
        const seen = new Set();
        const parsed = elements
          .filter(el => {
            if (seen.has(el.id)) return false;
            seen.add(el.id);
            return true;
          })
          .map(el => parseHospital(el, lat, lon))
          .filter(h => h.lat && h.lon)
          .sort((a, b) => (a.distanceKm || Infinity) - (b.distanceKm || Infinity))
          .slice(0, maxResults);
        
        setHospitals(parsed);
        setLoading(false);
        return parsed;
        
      } catch (err) {
        console.warn(`Endpoint ${endpoint} failed:`, err);
        continue;
      }
    }
    
    // All endpoints failed
    setError('Failed to fetch hospitals. Please try again.');
    setLoading(false);
    return [];
    
  }, []);

  return {
    hospitals,
    loading,
    error,
    searchHospitals,
  };
};

export default useHospitalSearch;
```

### React Component Example

```jsx
// components/NearbyHospitals.jsx

import React, { useEffect } from 'react';
import { useHospitalSearch } from '../hooks/useHospitalSearch';

const NearbyHospitals = ({ userLocation, emergencyLevel }) => {
  const { hospitals, loading, error, searchHospitals } = useHospitalSearch();
  
  useEffect(() => {
    if (userLocation?.lat && userLocation?.lon) {
      searchHospitals({
        lat: userLocation.lat,
        lon: userLocation.lon,
        radiusKm: emergencyLevel === 'critical' ? 20 : 10,
        emergencyOnly: emergencyLevel === 'critical',
        maxResults: 10
      });
    }
  }, [userLocation, emergencyLevel, searchHospitals]);
  
  if (loading) {
    return <div className="loading">🔍 Searching for nearby hospitals...</div>;
  }
  
  if (error) {
    return <div className="error">❌ {error}</div>;
  }
  
  if (hospitals.length === 0) {
    return <div className="empty">No hospitals found nearby.</div>;
  }
  
  return (
    <div className="hospital-list">
      <h3>🏥 Nearby Hospitals ({hospitals.length})</h3>
      
      {hospitals.map((hospital, index) => (
        <div key={hospital.osmId} className="hospital-card">
          <div className="hospital-rank">#{index + 1}</div>
          
          <div className="hospital-info">
            <h4>{hospital.name}</h4>
            
            <p className="distance">
              📍 {hospital.distanceKm} km away
            </p>
            
            {hospital.hasEmergency !== null && (
              <p className={hospital.hasEmergency ? 'has-emergency' : 'no-emergency'}>
                {hospital.hasEmergency ? '🚨 Emergency Available' : '⚠️ No Emergency Dept'}
              </p>
            )}
            
            {hospital.phone && (
              <p>
                📞 <a href={`tel:${hospital.phone}`}>{hospital.phone}</a>
              </p>
            )}
            
            {hospital.address && (
              <p>📫 {hospital.address}</p>
            )}
            
            <div className="actions">
              <a 
                href={hospital.googleMapsUrl} 
                target="_blank" 
                rel="noopener noreferrer"
                className="btn-directions"
              >
                🗺️ Get Directions
              </a>
            </div>
          </div>
        </div>
      ))}
    </div>
  );
};

export default NearbyHospitals;
```

---

## 7. Alternative Endpoints & Mirrors

| Endpoint | Location | Notes |
|----------|----------|-------|
| `https://overpass-api.de/api/interpreter` | **Main** (Germany) | Primary, most reliable |
| `https://z.overpass-api.de/api/interpreter` | Germany | Backup/mirror |
| `https://lz4.overpass-api.de/api/interpreter` | Germany | Another mirror |
| `https://overpass.kumi.systems/api/interpreter` | Private.coffee | Third-party mirror, commercial use OK |

### Endpoint Selection Strategy

```python
OVERPASS_ENDPOINTS = [
    "https://overpass-api.de/api/interpreter",      # Primary
    "https://z.overpass-api.de/api/interpreter",    # Backup
    "https://overpass.kumi.systems/api/interpreter", # Third-party mirror
]

def query_with_fallback(query: str) -> dict:
    """Try endpoints in order until one succeeds."""
    for endpoint in OVERPASS_ENDPOINTS:
        try:
            response = requests.post(endpoint, data={"data": query}, timeout=30)
            response.raise_for_status()
            return response.json()
        except requests.RequestException:
            continue
    raise Exception("All endpoints failed")
```

---

## 8. Best Practices

### ✅ DO:

1. **Set reasonable timeouts**
   ```
   [out:json][timeout:25];  // 25 seconds is enough for most queries
   ```

2. **Use `out center`** for ways/relations to get coordinates
   ```
   out center;  // NOT just "out;"
   ```

3. **Limit search radius** - Keep under 50km for good performance

4. **Cache results** - Implement caching (5-15 minutes is reasonable)
   ```python
   from functools import lru_cache
   from datetime import datetime, timedelta
   
   # Simple in-memory cache
   @lru_cache(maxsize=100)
   def cached_hospital_search(lat_rounded, lon_rounded, radius_km):
       # Round to 2 decimal places (~1km precision) for cache key
       return search_hospitals(lat_rounded, lon_rounded, radius_km)
   ```

5. **Handle both `node` and `way` types** - Many hospitals are mapped as areas

6. **Use POST for complex queries** - Avoids URL length limits

7. **Respect rate limits**
   - < 10,000 queries/day
   - < 1 GB data/day
   - Add delays between requests if doing batch processing

### ❌ DON'T:

1. **Don't query huge areas** - Country-wide queries will timeout or fail

2. **Don't poll frequently** - OSM data doesn't change that often

3. **Don't ignore errors** - Always handle timeouts and server errors

4. **Don't forget coordinates for ways** - Without `out center`, you won't get coordinates for area-mapped hospitals

---

## 9. Gotchas & Limitations

### Known Issues

1. **Data Quality Varies**
   - Not all hospitals have complete tags (phone, emergency status, etc.)
   - Name might be in local language (Hindi, Tamil, etc. in India)
   - Some hospitals are missing from OSM entirely

2. **No Real-Time Data**
   - OSM doesn't track if hospital is currently open
   - No bed availability information
   - No wait time information

3. **Coordinates for Areas**
   - Ways and relations need `out center` to get coordinates
   - Without it, you only get member node IDs

4. **Rate Limiting**
   - Heavy usage can result in 429 errors
   - After a heavy query, there's a cooldown period

5. **Database Lag**
   - New hospitals take a few minutes to appear
   - Check `/api/status` for current data freshness

### Handling Missing Data

```python
def get_hospital_display_info(hospital: Hospital) -> dict:
    """Generate display-ready info with fallbacks."""
    
    # Generate display name
    display_name = hospital.name
    if display_name == "Unknown Hospital":
        display_name = f"Hospital near {hospital.address or 'this location'}"
    
    # Generate contact info
    contact_info = []
    if hospital.phone:
        contact_info.append(f"📞 {hospital.phone}")
    
    # Emergency status with appropriate messaging
    if hospital.emergency is True:
        emergency_status = "🚨 Emergency Department Available"
    elif hospital.emergency is False:
        emergency_status = "⚠️ No Emergency Department (call to confirm)"
    else:
        emergency_status = "ℹ️ Emergency status unknown (call to confirm)"
    
    return {
        "display_name": display_name,
        "emergency_status": emergency_status,
        "contact_info": contact_info or ["📞 Contact information not available"],
        "directions_url": f"https://www.google.com/maps/dir/?api=1&destination={hospital.lat},{hospital.lon}"
    }
```

---

## 10. Sample Queries for Different Scenarios

### Basic: Hospitals within 10km

```
[out:json][timeout:25];
(
  node["amenity"="hospital"](around:10000,28.6139,77.2090);
  way["amenity"="hospital"](around:10000,28.6139,77.2090);
);
out center;
```

### Emergency Hospitals Only

```
[out:json][timeout:25];
(
  node["amenity"="hospital"]["emergency"="yes"](around:15000,28.6139,77.2090);
  way["amenity"="hospital"]["emergency"="yes"](around:15000,28.6139,77.2090);
);
out center;
```

### Government Hospitals

```
[out:json][timeout:25];
(
  node["amenity"="hospital"]["operator:type"="government"](around:20000,28.6139,77.2090);
  way["amenity"="hospital"]["operator:type"="government"](around:20000,28.6139,77.2090);
);
out center;
```

### Hospitals + Clinics (for minor cases)

```
[out:json][timeout:25];
(
  node["amenity"="hospital"](around:5000,28.6139,77.2090);
  way["amenity"="hospital"](around:5000,28.6139,77.2090);
  node["amenity"="clinic"](around:5000,28.6139,77.2090);
  way["amenity"="clinic"](around:5000,28.6139,77.2090);
);
out center;
```

### Hospitals in a Specific City (Using Area)

```
[out:json][timeout:30];
area["name"="Mumbai"]->.searchArea;
(
  node["amenity"="hospital"](area.searchArea);
  way["amenity"="hospital"](area.searchArea);
);
out center;
```

---

## Quick Reference Card

```
┌─────────────────────────────────────────────────────────────┐
│                  OVERPASS API QUICK REFERENCE               │
├─────────────────────────────────────────────────────────────┤
│ Endpoint: https://overpass-api.de/api/interpreter          │
│ Method:   POST                                               │
│ Body:     data=<query>                                       │
│ Rate:     ~10,000 queries/day, <1GB data/day                │
├─────────────────────────────────────────────────────────────┤
│ BASIC QUERY TEMPLATE:                                        │
│                                                              │
│   [out:json][timeout:25];                                    │
│   (                                                          │
│     node["amenity"="hospital"](around:RADIUS,LAT,LON);      │
│     way["amenity"="hospital"](around:RADIUS,LAT,LON);       │
│   );                                                         │
│   out center;                                                │
├─────────────────────────────────────────────────────────────┤
│ KEY TAGS:                                                    │
│   amenity=hospital     → Primary hospital tag                │
│   emergency=yes        → Has emergency department            │
│   opening_hours=24/7   → Open 24 hours                       │
│   operator:type=       → government / private                │
├─────────────────────────────────────────────────────────────┤
│ OUTPUT MODES:                                                │
│   out;        → Basic (IDs + tags)                           │
│   out center; → Include center coordinates (USE THIS!)       │
│   out geom;   → Include full geometry                        │
└─────────────────────────────────────────────────────────────┘
```

---

## Need Help?

- **Test queries:** https://overpass-turbo.eu/
- **Full documentation:** https://wiki.openstreetmap.org/wiki/Overpass_API
- **Query examples:** https://wiki.openstreetmap.org/wiki/Overpass_API/Overpass_API_by_Example
- **Language guide:** https://wiki.openstreetmap.org/wiki/Overpass_API/Language_Guide

---

*Guide created for MedMind AI medical triage application. Last updated: December 2024*
