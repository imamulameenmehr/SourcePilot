#!/usr/bin/env python3
"""
Script to rotate the encryption master key and re-encrypt all tokens.

Usage:
    python rotate-encryption-key.py --environment production --provider gcp
"""

import argparse
import json
import sys
from cryptography.fernet import Fernet


def generate_new_key():
    """Generate a new Fernet encryption key."""
    return Fernet.generate_key().decode()


def rotate_key_gcp(environment: str):
    """Rotate encryption key in Google Cloud Secret Manager."""
    print(f"Rotating encryption key for environment: {environment}")
    print("\nSteps to complete rotation:")
    print("\n1. Generate new key:")
    new_key = generate_new_key()
    print(f"   New key: {new_key}")
    
    print("\n2. Store new key in Secret Manager:")
    print(f'   echo -n "{new_key}" | gcloud secrets versions add {environment}/encryption/master-key/main --data-file=-')
    
    print("\n3. Re-encrypt all refresh tokens:")
    print("   - Retrieve all tokens from secrets")
    print("   - Decrypt with old key")
    print("   - Encrypt with new key")
    print("   - Update secrets with new encrypted values")
    
    print("\n4. Update application configuration:")
    print("   - Deploy new key to Auth Proxy")
    print("   - Restart Auth Proxy service")
    
    print("\n5. Verify token decryption:")
    print("   - Test token refresh endpoint")
    print("   - Verify all accounts can authenticate")
    
    print("\n6. Disable old key version:")
    print(f"   gcloud secrets versions disable VERSION --secret={environment}/encryption/master-key/main")
    
    print("\nWARNING: This is a manual process. Ensure you have backups before proceeding.")


def rotate_key_aws(environment: str):
    """Rotate encryption key in AWS Secrets Manager."""
    print(f"Rotating encryption key for environment: {environment}")
    print("\nSteps to complete rotation:")
    print("\n1. Generate new key:")
    new_key = generate_new_key()
    print(f"   New key: {new_key}")
    
    print("\n2. Store new key in Secrets Manager:")
    print(f'   aws secretsmanager put-secret-value \\')
    print(f'     --secret-id {environment}/encryption/master-key/main \\')
    print(f'     --secret-string "{new_key}"')
    
    print("\n3. Re-encrypt all refresh tokens:")
    print("   - Retrieve all tokens from secrets")
    print("   - Decrypt with old key")
    print("   - Encrypt with new key")
    print("   - Update secrets with new encrypted values")
    
    print("\n4. Update application configuration:")
    print("   - Deploy new key to Auth Proxy")
    print("   - Restart Auth Proxy service")
    
    print("\n5. Verify token decryption:")
    print("   - Test token refresh endpoint")
    print("   - Verify all accounts can authenticate")
    
    print("\nWARNING: This is a manual process. Ensure you have backups before proceeding.")


def main():
    parser = argparse.ArgumentParser(
        description='Rotate encryption master key'
    )
    parser.add_argument(
        '--provider',
        choices=['gcp', 'aws'],
        required=True,
        help='Secrets manager provider'
    )
    parser.add_argument(
        '--environment',
        choices=['development', 'staging', 'production'],
        required=True,
        help='Environment to rotate key for'
    )
    
    args = parser.parse_args()
    
    if args.provider == 'gcp':
        rotate_key_gcp(args.environment)
    elif args.provider == 'aws':
        rotate_key_aws(args.environment)


if __name__ == '__main__':
    main()
