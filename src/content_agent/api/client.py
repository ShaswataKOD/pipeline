import httpx
from content_agent.config.settings import settings


class BaseApi:
    
    def __init__(self):
        self.client = httpx.AsyncClient( base_url= settings.BASE_URL, headers={
            "X-API-KEY": settings.PITCH_API_KEY
        } )
    
    
    async def close(self):
        await self.client.aclose()
    

api = BaseApi() 
# we will have the client httpx, closing and fetching ops