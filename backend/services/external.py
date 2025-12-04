import httpx

class ExternalDataService:
    @staticmethod
    async def get_weather_data(lat: float = 28.61, lon: float = 77.20):
        # Default to New Delhi coordinates
        url = f"https://api.open-meteo.com/v1/forecast?latitude={lat}&longitude={lon}&current_weather=true"
        async with httpx.AsyncClient() as client:
            try:
                response = await client.get(url)
                response.raise_for_status()
                return response.json()
            except Exception as e:
                print(f"Error fetching weather data: {e}")
                return None

    @staticmethod
    async def get_aqi_data(city: str = "Delhi"):
        # Simulating IQAir/WAQI response as they require API Keys
        # In production, use: https://api.waqi.info/feed/{city}/?token=YOUR_TOKEN
        
        # Mock logic based on city name hash to give somewhat consistent "random" data
        base_aqi = hash(city) % 100 + 50 
        return {
            "city": city,
            "aqi": base_aqi,
            "pm25": base_aqi * 0.6,
            "co2_estimate": base_aqi * 1.2, # Rough correlation
            "status": "Unhealthy" if base_aqi > 100 else "Moderate"
        }
