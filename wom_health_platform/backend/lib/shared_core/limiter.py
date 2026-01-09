from slowapi import Limiter
from slowapi.util import get_remote_address

# In production, connect this to Redis. For now, Memory is fine for single-pod.
# key_func=get_remote_address means we limit by IP.
limiter = Limiter(key_func=get_remote_address)