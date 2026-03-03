from slowapi import Limiter
from slowapi.util import get_remote_address

# Limit global default, misalnya 100 request / menit per IP
limiter = Limiter(key_func=get_remote_address, default_limits=["100/minute"])
