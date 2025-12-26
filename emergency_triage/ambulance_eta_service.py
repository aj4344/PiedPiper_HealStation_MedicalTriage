"""
Ambulance ETA Service
=====================
Calculate realistic ambulance arrival times based on:
- Distance calculation (Haversine formula)
- Traffic conditions (time-based estimation)
- Ambulance speed factors (sirens, priority lanes)
- City-specific adjustments for India

Mock data is used for ambulance stations and tracking.
Can be upgraded to real APIs (Google Maps, HERE, etc.) in production.
"""

import math
import random
from datetime import datetime, timedelta
from typing import Optional, List, Dict, Any, Tuple
from .models import (
    AmbulanceETARequest, AmbulanceETAResponse, 
    AmbulanceDispatchRequest, AmbulanceDispatchResponse,
    AmbulanceStatus, TrafficCondition
)


class AmbulanceETAService:
    """
    Service for calculating ambulance ETA with realistic estimates.
    
    Uses mock data for ambulance stations and applies real-world
    factors like traffic, time of day, and ambulance speed advantages.
    """
    
    # Average ambulance speeds (km/h) by traffic condition
    AMBULANCE_SPEEDS = {
        TrafficCondition.CLEAR: 60,      # Late night, early morning
        TrafficCondition.LIGHT: 45,      # Normal non-peak hours
        TrafficCondition.MODERATE: 35,   # Regular traffic
        TrafficCondition.HEAVY: 25,      # Peak hours
        TrafficCondition.SEVERE: 15,     # Major jams
        TrafficCondition.UNKNOWN: 30,    # Conservative estimate
    }
    
    # Ambulance advantage factor (30% faster than regular traffic due to sirens)
    AMBULANCE_SPEED_FACTOR = 1.3
    
    # Dispatch buffer time (minutes) for crew preparation
    DISPATCH_BUFFER_MIN = 2
    DISPATCH_BUFFER_MAX = 4
    
    # Mock ambulance stations (major Indian cities)
    MOCK_AMBULANCE_STATIONS = {
        "mumbai": [
            {"id": "amb_mum_001", "name": "108 Ambulance - Parel", "lat": 19.0028, "lon": 72.8426, "type": "ALS"},
            {"id": "amb_mum_002", "name": "108 Ambulance - Andheri", "lat": 19.1136, "lon": 72.8697, "type": "BLS"},
            {"id": "amb_mum_003", "name": "108 Ambulance - Borivali", "lat": 19.2307, "lon": 72.8567, "type": "BLS"},
            {"id": "amb_mum_004", "name": "Lilavati Hospital Ambulance", "lat": 19.0509, "lon": 72.8294, "type": "ALS"},
        ],
        "delhi": [
            {"id": "amb_del_001", "name": "CATS Ambulance - AIIMS", "lat": 28.5672, "lon": 77.2100, "type": "ALS"},
            {"id": "amb_del_002", "name": "CATS Ambulance - Rohini", "lat": 28.7495, "lon": 77.0568, "type": "BLS"},
            {"id": "amb_del_003", "name": "108 Ambulance - Dwarka", "lat": 28.5921, "lon": 77.0460, "type": "BLS"},
            {"id": "amb_del_004", "name": "Safdarjung Hospital Ambulance", "lat": 28.5679, "lon": 77.2090, "type": "ALS"},
        ],
        "bangalore": [
            {"id": "amb_blr_001", "name": "108 Ambulance - Koramangala", "lat": 12.9352, "lon": 77.6245, "type": "ALS"},
            {"id": "amb_blr_002", "name": "108 Ambulance - Whitefield", "lat": 12.9698, "lon": 77.7500, "type": "BLS"},
            {"id": "amb_blr_003", "name": "Victoria Hospital Ambulance", "lat": 12.9569, "lon": 77.5771, "type": "ALS"},
        ],
        "hyderabad": [
            {"id": "amb_hyd_001", "name": "108 Ambulance - Secunderabad", "lat": 17.4399, "lon": 78.4983, "type": "BLS"},
            {"id": "amb_hyd_002", "name": "108 Ambulance - Gachibowli", "lat": 17.4400, "lon": 78.3489, "type": "ALS"},
        ],
        "chennai": [
            {"id": "amb_chn_001", "name": "108 Ambulance - Adyar", "lat": 13.0012, "lon": 80.2565, "type": "BLS"},
            {"id": "amb_chn_002", "name": "RGGH Ambulance", "lat": 13.0878, "lon": 80.2785, "type": "ALS"},
        ],
        "kolkata": [
            {"id": "amb_kol_001", "name": "108 Ambulance - Salt Lake", "lat": 22.5726, "lon": 88.4159, "type": "BLS"},
            {"id": "amb_kol_002", "name": "SSKM Hospital Ambulance", "lat": 22.5355, "lon": 88.3442, "type": "ALS"},
        ],
        "pune": [
            {"id": "amb_pun_001", "name": "108 Ambulance - Shivajinagar", "lat": 18.5314, "lon": 73.8446, "type": "BLS"},
            {"id": "amb_pun_002", "name": "Sassoon Hospital Ambulance", "lat": 18.5286, "lon": 73.8715, "type": "ALS"},
        ],
        "default": [
            {"id": "amb_def_001", "name": "108 Ambulance Service", "lat": 0, "lon": 0, "type": "BLS"},
        ]
    }
    
    # Mock ambulance driver names
    MOCK_DRIVERS = [
        "Ramesh Kumar", "Sunil Singh", "Vijay Sharma", "Anil Patel", 
        "Rajesh Yadav", "Amit Verma", "Sanjay Gupta", "Manoj Tiwari"
    ]
    
    # First aid tips based on emergency type
    FIRST_AID_TIPS = {
        "cardiac": [
            "Keep the patient calm and seated comfortably",
            "Loosen any tight clothing around chest",
            "If patient has prescribed nitroglycerin, help them take it",
            "Be ready to perform CPR if patient becomes unresponsive",
            "Do not give water or food to the patient"
        ],
        "stroke": [
            "Note the time when symptoms started - critical for treatment",
            "Keep patient lying down with head slightly elevated",
            "Do not give any food, water, or medication",
            "Keep the patient calm and reassured",
            "Be ready to describe symptoms to paramedics"
        ],
        "trauma": [
            "Do not move the patient unless absolutely necessary",
            "Apply pressure to stop any bleeding with clean cloth",
            "Keep the patient warm with blankets",
            "Do not remove any objects embedded in wounds",
            "Monitor breathing and consciousness"
        ],
        "respiratory": [
            "Help patient sit upright to ease breathing",
            "Loosen tight clothing around neck and chest",
            "If patient uses inhaler, help them use it",
            "Keep environment calm and reduce anxiety",
            "Open windows for fresh air if safe"
        ],
        "general": [
            "Keep the patient calm and comfortable",
            "Monitor their breathing and consciousness",
            "Clear the pathway for ambulance entry",
            "Gather patient's ID and medical records",
            "Keep phone line free for ambulance updates"
        ]
    }
    
    def __init__(self):
        """Initialize the ambulance ETA service"""
        self.active_dispatches: Dict[str, Dict[str, Any]] = {}
    
    @staticmethod
    def haversine_distance(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
        """
        Calculate the distance between two points on Earth using Haversine formula.
        
        Returns distance in kilometers.
        """
        R = 6371  # Earth's radius in kilometers
        
        lat1_rad = math.radians(lat1)
        lat2_rad = math.radians(lat2)
        delta_lat = math.radians(lat2 - lat1)
        delta_lon = math.radians(lon2 - lon1)
        
        a = (math.sin(delta_lat / 2) ** 2 + 
             math.cos(lat1_rad) * math.cos(lat2_rad) * 
             math.sin(delta_lon / 2) ** 2)
        c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
        
        return R * c
    
    def get_traffic_condition(self, hour: Optional[int] = None) -> TrafficCondition:
        """
        Estimate traffic condition based on time of day (India patterns).
        
        Peak hours in India: 8-11 AM, 5-9 PM
        """
        if hour is None:
            hour = datetime.now().hour
        
        # Late night / Early morning (11 PM - 6 AM) - Clear roads
        if hour >= 23 or hour < 6:
            return TrafficCondition.CLEAR
        
        # Early morning (6-8 AM) - Light traffic
        if 6 <= hour < 8:
            return TrafficCondition.LIGHT
        
        # Morning peak (8-11 AM) - Heavy traffic
        if 8 <= hour < 11:
            return TrafficCondition.HEAVY
        
        # Mid-day (11 AM - 5 PM) - Moderate traffic
        if 11 <= hour < 17:
            return TrafficCondition.MODERATE
        
        # Evening peak (5-9 PM) - Heavy to Severe
        if 17 <= hour < 21:
            # Randomize between heavy and severe during peak
            return random.choice([TrafficCondition.HEAVY, TrafficCondition.SEVERE])
        
        # Late evening (9-11 PM) - Light traffic
        return TrafficCondition.LIGHT
    
    def get_nearest_ambulance_station(
        self, 
        user_lat: float, 
        user_lon: float
    ) -> Dict[str, Any]:
        """
        Find the nearest ambulance station to the user's location.
        Uses mock data for demonstration.
        """
        # Determine city based on coordinates (rough estimation)
        city = self._estimate_city(user_lat, user_lon)
        stations = self.MOCK_AMBULANCE_STATIONS.get(city, self.MOCK_AMBULANCE_STATIONS["default"])
        
        # For default stations, set coordinates near user
        if city == "default":
            stations = [{
                **stations[0],
                "lat": user_lat + random.uniform(-0.02, 0.02),  # ~2km variation
                "lon": user_lon + random.uniform(-0.02, 0.02)
            }]
        
        # Find nearest station
        nearest = None
        min_distance = float('inf')
        
        for station in stations:
            distance = self.haversine_distance(
                user_lat, user_lon, 
                station["lat"], station["lon"]
            )
            if distance < min_distance:
                min_distance = distance
                nearest = {**station, "distance_km": distance}
        
        return nearest
    
    def _estimate_city(self, lat: float, lon: float) -> str:
        """Estimate which city the coordinates belong to (rough)"""
        # Mumbai: ~19.0, 72.8
        if 18.8 <= lat <= 19.4 and 72.7 <= lon <= 73.1:
            return "mumbai"
        # Delhi: ~28.6, 77.2
        if 28.4 <= lat <= 28.9 and 76.8 <= lon <= 77.4:
            return "delhi"
        # Bangalore: ~12.9, 77.6
        if 12.7 <= lat <= 13.2 and 77.4 <= lon <= 77.9:
            return "bangalore"
        # Hyderabad: ~17.4, 78.4
        if 17.2 <= lat <= 17.6 and 78.2 <= lon <= 78.6:
            return "hyderabad"
        # Chennai: ~13.0, 80.2
        if 12.8 <= lat <= 13.3 and 80.0 <= lon <= 80.4:
            return "chennai"
        # Kolkata: ~22.5, 88.4
        if 22.3 <= lat <= 22.8 and 88.2 <= lon <= 88.6:
            return "kolkata"
        # Pune: ~18.5, 73.8
        if 18.3 <= lat <= 18.7 and 73.6 <= lon <= 74.0:
            return "pune"
        
        return "default"
    
    def calculate_eta(
        self, 
        request: AmbulanceETARequest
    ) -> AmbulanceETAResponse:
        """
        Calculate ambulance ETA based on distance and traffic conditions.
        
        Formula:
        1. Get nearest ambulance station
        2. Calculate distance
        3. Get traffic condition
        4. Calculate travel time with ambulance speed advantage
        5. Add dispatch buffer
        6. Generate ETA range (±20%)
        """
        # Get nearest ambulance station
        nearest_station = self.get_nearest_ambulance_station(
            request.user_latitude, 
            request.user_longitude
        )
        
        distance_km = nearest_station["distance_km"]
        
        # Get current traffic condition
        traffic = self.get_traffic_condition()
        
        # Get base speed for current traffic
        base_speed = self.AMBULANCE_SPEEDS[traffic]
        
        # Apply ambulance speed advantage (sirens, priority)
        ambulance_speed = base_speed * self.AMBULANCE_SPEED_FACTOR
        
        # Calculate travel time in minutes
        if ambulance_speed > 0:
            travel_time_minutes = (distance_km / ambulance_speed) * 60
        else:
            travel_time_minutes = 30  # Fallback
        
        # Add dispatch buffer
        dispatch_buffer = random.uniform(self.DISPATCH_BUFFER_MIN, self.DISPATCH_BUFFER_MAX)
        total_time = travel_time_minutes + dispatch_buffer
        
        # Calculate traffic delay (compared to clear roads)
        clear_time = (distance_km / (self.AMBULANCE_SPEEDS[TrafficCondition.CLEAR] * self.AMBULANCE_SPEED_FACTOR)) * 60
        traffic_delay = max(0, int(total_time - clear_time - dispatch_buffer))
        
        # Generate ETA range (±20%)
        eta_min = max(1, int(total_time * 0.8))
        eta_max = int(total_time * 1.2)
        
        # Determine confidence based on traffic condition
        if traffic in [TrafficCondition.CLEAR, TrafficCondition.LIGHT]:
            confidence = "high"
            confidence_reason = "Light traffic - ETA is reliable"
        elif traffic == TrafficCondition.MODERATE:
            confidence = "medium"
            confidence_reason = "Moderate traffic - ETA may vary slightly"
        else:
            confidence = "low"
            confidence_reason = "Heavy traffic - ETA may vary significantly"
        
        # Get first aid tips based on emergency type
        emergency_type = request.emergency_type or "general"
        first_aid_tips = self.FIRST_AID_TIPS.get(
            emergency_type, 
            self.FIRST_AID_TIPS["general"]
        )
        
        # Generate mock ambulance details
        mock_driver = random.choice(self.MOCK_DRIVERS)
        mock_phone = f"+91 108 (Driver: {mock_driver.split()[0]})"
        
        return AmbulanceETAResponse(
            eta_min_minutes=eta_min,
            eta_max_minutes=eta_max,
            eta_display=f"{eta_min}-{eta_max} mins",
            distance_km=round(distance_km, 1),
            distance_display=f"{distance_km:.1f} km",
            traffic_condition=traffic,
            traffic_delay_minutes=traffic_delay,
            status=AmbulanceStatus.DISPATCHED,
            ambulance_id=nearest_station["id"],
            ambulance_type=nearest_station["type"],
            ambulance_phone=mock_phone,
            driver_name=mock_driver,
            source_name=nearest_station["name"],
            source_latitude=nearest_station["lat"],
            source_longitude=nearest_station["lon"],
            confidence=confidence,
            confidence_reason=confidence_reason,
            first_aid_tips=first_aid_tips,
            emergency_number="108",
            backup_message="If condition worsens, call 108 directly"
        )
    
    def dispatch_ambulance(
        self, 
        request: AmbulanceDispatchRequest
    ) -> AmbulanceDispatchResponse:
        """
        Dispatch an ambulance and return tracking information.
        
        In production, this would integrate with actual ambulance dispatch systems.
        Currently uses mock data for demonstration.
        """
        # Generate dispatch ID
        dispatch_id = f"DISP_{datetime.now().strftime('%Y%m%d%H%M%S')}_{random.randint(1000, 9999)}"
        
        # Calculate ETA
        eta_request = AmbulanceETARequest(
            user_latitude=request.user_latitude,
            user_longitude=request.user_longitude,
            triage_level=request.triage_level,
            emergency_type=request.emergency_type
        )
        eta = self.calculate_eta(eta_request)
        
        # Store dispatch information
        self.active_dispatches[dispatch_id] = {
            "request": request,
            "eta": eta,
            "status": AmbulanceStatus.DISPATCHED,
            "dispatched_at": datetime.now()
        }
        
        # Generate response messages
        message_en = f"Ambulance dispatched! Arriving in approximately {eta.eta_display}. Stay calm and keep phone line free."
        message_hi = f"एम्बुलेंस भेजी गई! लगभग {eta.eta_display} में पहुंचेगी। शांत रहें और फोन लाइन खाली रखें।"
        message_mr = f"रुग्णवाहिका पाठवली! अंदाजे {eta.eta_display} मध्ये पोहोचेल. शांत राहा आणि फोन लाइन मोकळी ठेवा."
        
        # Actions based on language
        actions = self._get_waiting_actions(request.language)
        
        return AmbulanceDispatchResponse(
            success=True,
            dispatch_id=dispatch_id,
            ambulance_id=eta.ambulance_id,
            eta=eta,
            message=message_en,
            message_hindi=message_hi,
            message_marathi=message_mr,
            tracking_url=f"/api/ambulance/track/{dispatch_id}",
            actions=actions
        )
    
    def _get_waiting_actions(self, language: str) -> List[str]:
        """Get waiting instructions in specified language"""
        actions = {
            "en": [
                "Stay calm and keep the phone line free",
                "Keep the patient comfortable and still",
                "Clear the pathway for ambulance entry",
                "Gather patient's ID and medical records",
                "Note any medications patient is taking"
            ],
            "hi": [
                "शांत रहें और फोन लाइन खाली रखें",
                "मरीज को आराम से और स्थिर रखें",
                "एम्बुलेंस के प्रवेश के लिए रास्ता साफ करें",
                "मरीज की आईडी और मेडिकल रिकॉर्ड इकट्ठा करें",
                "मरीज जो दवाइयां ले रहा है उन्हें नोट करें"
            ],
            "mr": [
                "शांत राहा आणि फोन लाइन मोकळी ठेवा",
                "रुग्णाला आरामदायक आणि स्थिर ठेवा",
                "रुग्णवाहिकेच्या प्रवेशासाठी मार्ग मोकळा करा",
                "रुग्णाची ओळखपत्र आणि वैद्यकीय नोंदी गोळा करा",
                "रुग्ण कोणती औषधे घेत आहे ते लक्षात ठेवा"
            ]
        }
        return actions.get(language, actions["en"])
    
    def get_dispatch_status(self, dispatch_id: str) -> Optional[Dict[str, Any]]:
        """Get status of an active dispatch"""
        if dispatch_id not in self.active_dispatches:
            return None
        
        dispatch = self.active_dispatches[dispatch_id]
        
        # Simulate progress (in real app, this would come from GPS tracking)
        elapsed = (datetime.now() - dispatch["dispatched_at"]).total_seconds() / 60
        original_eta = dispatch["eta"].eta_max_minutes
        
        if elapsed >= original_eta:
            status = AmbulanceStatus.ARRIVED
            remaining_eta = 0
        elif elapsed >= original_eta - 2:
            status = AmbulanceStatus.ARRIVING
            remaining_eta = max(1, int(original_eta - elapsed))
        else:
            status = AmbulanceStatus.EN_ROUTE
            remaining_eta = max(1, int(original_eta - elapsed))
        
        return {
            "dispatch_id": dispatch_id,
            "status": status,
            "remaining_eta_minutes": remaining_eta,
            "elapsed_minutes": int(elapsed),
            "ambulance_id": dispatch["eta"].ambulance_id,
            "driver_name": dispatch["eta"].driver_name,
            "ambulance_type": dispatch["eta"].ambulance_type
        }


# Create singleton instance
ambulance_service = AmbulanceETAService()
