#!/usr/bin/env python3
"""
Script to rotate Google Service Account keys.

Usage:
    python rotate-service-account-key.py --environment production --provider gcp
"""

import argparse
import json
from datetime import datetime


def rotate_service_account_key_gcp(environment: str):
    """Rotate Google Service Account key."""
    print(f"Rotating Google Service Account key for environment: {environment}")
    print("\nSteps to complete rotation:")
    
    print("\n1. Create new service account key:")
    print("   - Go to Google Cloud Console > IAM & Admin > Service Accounts")
    print("   - Select the service account")
    print("   - Click 'Keys' tab > 'Add Key' > 'Create new key'")
    print("   - Choose JSON format and download")
    
    print("\n2. Store new key in Secret Manager:")
    print(f"   gcloud secrets versions add {environment}/google-sheets/service-account-key/main --data-file=new-key.json")
    
    print("\n3. Update application configuration:")
    print("   - Update GOOGLE_SERVICE_ACCOUNT_FILE path in sourcing-bot")
    print("   - Restart sourcing-bot service")
    
    print("\n4. Verify new key works:")
    print("   - Test Google Sheets API access")
    print("   - Verify bot can read/write to sheets")
    
    print("\n5. Delete old key from Google Cloud Console:")
    print("   - Go to Service Account > Keys tab")
    print("   - Find old key and click 'Delete'")
    
    print("\n6. Remove old key version from Secret Manager (after 7 days):")
    print(f"   gcloud secrets versions destroy OLD_VERSION --secret={environment}/google-sheets/service-account-key/main")
    
    print("\nRecommended: Rotate every 90 days")


def rotate_service_account_key_aws(environment: str):
    """Rotate service account key stored in AWS."""
    print(f"Rotating Google Service Account key for environment: {environment}")
    print("\nSteps to complete rotation:")
    
    print("\n1. Create new service account key:")
    print("   - Go to Google Cloud Console > IAM & Admin > Service Accounts")
    print("   - Select the service account")
    print("   - Click 'Keys' tab > 'Add Key' > 'Create new key'")
    print("   - Choose JSON format and download")
    
    print("\n2. Store new key in AWS Secrets Manager:")
    print(f"   aws secretsmanager put-secret-value \\")
    print(f"     --secret-id {environment}/google-sheets/service-account-key/main \\")
    print(f"     --secret-string file://new-key.json")
    
    print("\n3. Update application configuration:")
    print("   - Update GOOGLE_SERVICE_ACCOUNT_FILE path in sourcing-bot")
    print("   - Restart sourcing-bot service")
    
    print("\n4. Verify new key works:")
    print("   - Test Google Sheets API access")
    print("   - Verify bot can read/write to sheets")
    
    print("\n5. Delete old key from Google Cloud Console:")
    print("   - Go to Service Account > Keys tab")
    print("   - Find old key and click 'Delete'")
    
    print("\nRecommended: Rotate every 90 days")


def main():
    parser = argparse.ArgumentParser(
        description='Rotate Google Service Account key'
    )
    parser.add_argument(
        '--provider',
        choices=['gcp', 'aws'],
        required=True,
        help='Secrets manager provider where key is stored'
    )
    parser.add_argument(
        '--environment',
        choices=['development', 'staging', 'production'],
        required=True,
        help='Environment to rotate key for'
    )
    
    args = parser.parse_args()
    
    if args.provider == 'gcp':
        rotate_service_account_key_gcp(args.environment)
    elif args.provider == 'aws':
        rotate_service_account_key_aws(args.environment)


if __name__ == '__main__':
    main()
