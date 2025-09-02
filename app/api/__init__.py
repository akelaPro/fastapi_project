from app.api.users import router as users_router
from app.api.stats import router as stats_router
from app.api.items import router as items_router
from app.api.orders import router as orders_router
from app.api.auth import router as auth_router
__all__ = [
    'users_router',
    'items_router', 
    'stats_router',
    'orders_router',
    'auth_router'
]