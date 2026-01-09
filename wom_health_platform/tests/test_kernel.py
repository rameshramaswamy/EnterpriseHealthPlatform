import sys
from backend.lib.shared_core.audit import get_logger, user_id_ctx, request_id_ctx
from backend.lib.shared_core.security import create_access_token, verify_token
from backend.lib.shared_core.config import settings

# 1. Setup Context
user_id_ctx.set("user_123_uuid")
request_id_ctx.set("req_abc_999")

logger = get_logger("test_bed")

def run_test():
    print("--- 1. Testing Audit Logger (Check JSON output) ---")
    # Should print JSON with user_id="user_123_uuid" and masked email
    logger.info("User login attempt", extra={"payload": {"email": "jane@example.com", "status": "ok"}})

    print("\n--- 2. Testing Security (JWT) ---")
    token = create_access_token({"sub": "user_123_uuid", "role": "patient"})
    print(f"Generated Token: {token[:20]}...")
    
    decoded = verify_token(token)
    print(f"Decoded User: {decoded['sub']}")
    assert decoded['sub'] == "user_123_uuid"
    print("✅ Security Check Passed")

    print("\n--- 3. Testing Configuration ---")
    print(f"App Name: {settings.APP_NAME}")
    print("✅ Config Check Passed")

if __name__ == "__main__":
    run_test()