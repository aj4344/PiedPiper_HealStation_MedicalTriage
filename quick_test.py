import asyncio
from enhanced_doctor_service import EnhancedDoctorSearchService

async def quick_test():
    service = EnhancedDoctorSearchService()
    prominent = service._get_prominent_doctors('pune', 'nephrologist', 18.5204, 73.8567)
    print(f'Found {len(prominent)} prominent doctors')
    for doc in prominent:
        print(f'  - {doc["name"]}: {doc["distance"]}')

if __name__ == "__main__":
    asyncio.run(quick_test())
