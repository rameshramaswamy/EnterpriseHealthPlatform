import asyncio
from backend.services.llm_agent.core.privacy import sanitizer
from backend.services.llm_agent.app.api import count_tokens

def run_test():
    print("--- Testing Phase 5 Final Optimizations ---")
    
    # 1. Test Privacy
    raw_input = "Call me at 555-0199 or email jane@test.com"
    clean, modified = sanitizer.scrub(raw_input)
    print(f"\n1️⃣ PII Scrubbing:")
    print(f"   Original: {raw_input}")
    print(f"   Cleaned:  {clean}")
    if "<PHONE>" in clean and "<EMAIL>" in clean:
        print("✅ PII Removed.")
    else:
        print("❌ PII Leak!")

    # 2. Test Token Counting
    print(f"\n2️⃣ FinOps Token Counting:")
    count = count_tokens(clean)
    print(f"   Tokens: {count}")
    if count > 0:
        print("✅ Tiktoken working.")

if __name__ == "__main__":
    run_test()