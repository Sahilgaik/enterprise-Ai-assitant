"""
Utility: List available Qwen models on AWS Bedrock in your region.
Run this first to find the correct model ID for your .env file.

Usage: python list_models.py
"""
import boto3
import sys
from config import AWS_REGION, AWS_ACCESS_KEY_ID, AWS_SECRET_ACCESS_KEY


def main():
    print(f"\n🔍 Listing Qwen models in region: {AWS_REGION}\n")
    print("=" * 80)

    try:
        client = boto3.client(
            "bedrock",
            region_name=AWS_REGION,
            aws_access_key_id=AWS_ACCESS_KEY_ID,
            aws_secret_access_key=AWS_SECRET_ACCESS_KEY,
        )

        # Try listing by provider "Qwen"
        for provider in ["Qwen", "qwen"]:
            try:
                response = client.list_foundation_models(byProvider=provider)
                models = response.get("modelSummaries", [])
                if models:
                    print(f"\nFound {len(models)} model(s) under provider '{provider}':\n")
                    for m in models:
                        print(f"  Model ID    : {m['modelId']}")
                        print(f"  Name        : {m.get('modelName', 'N/A')}")
                        print(f"  Input       : {m.get('inputModalities', [])}")
                        print(f"  Output      : {m.get('outputModalities', [])}")
                        print(f"  Streaming   : {m.get('responseStreamingSupported', False)}")
                        status = m.get('modelLifecycle', {}).get('status', 'N/A')
                        print(f"  Status      : {status}")
                        print()
            except Exception:
                pass

        # Also list ALL models and filter for qwen
        print("\n─── All models containing 'qwen' (case-insensitive) ───\n")
        response = client.list_foundation_models()
        qwen_models = [
            m for m in response.get("modelSummaries", [])
            if "qwen" in m["modelId"].lower()
            or "qwen" in m.get("modelName", "").lower()
        ]

        if qwen_models:
            for m in qwen_models:
                print(f"  ✅ {m['modelId']}")
        else:
            print("  ❌ No Qwen models found in this region.")
            print("     Try a different region or check model access in the AWS Console.")

    except Exception as e:
        print(f"  ❌ Error: {e}")
        print("\n  Make sure your AWS credentials are configured.")
        sys.exit(1)

    print("\n" + "=" * 80)
    print("Copy the model ID you want and set it in your .env file:")
    print("  BEDROCK_MODEL_ID=<model-id-here>")
    print()


if __name__ == "__main__":
    main()
