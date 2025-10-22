#!/usr/bin/env python3
"""
Setup script for initializing secrets management structure.

Usage:
    python setup-secrets.py --provider gcp --environment production
    python setup-secrets.py --provider aws --environment staging --create-encryption-key
"""

import argparse
import json
import sys
from cryptography.fernet import Fernet


def generate_encryption_key():
    """Generate a new Fernet encryption key."""
    key = Fernet.generate_key()
    return key.decode()


def create_gcp_secrets(environment: str, create_key: bool = False):
    """Create secrets structure in Google Cloud Secret Manager."""
    print(f"Setting up GCP secrets for environment: {environment}")
    
    if create_key:
        key = generate_encryption_key()
        print(f"\nGenerated encryption key: {key}")
        print(f"\nTo create the secret, run:")
        print(f'echo -n "{key}" | gcloud secrets create {environment}/encryption/master-key/main --data-file=-')
    
    print(f"\nSecret naming structure for {environment}:")
    print(f"  - {environment}/ebay-auth/refresh-token/{{account-id}}")
    print(f"  - {environment}/google-sheets/service-account-key/main")
    print(f"  - {environment}/email/sendgrid-api-key/main")
    print(f"  - {environment}/ebay-api/credentials/main")
    print(f"  - {environment}/encryption/master-key/main")
    
    print("\nTo grant access to service accounts:")
    print(f'gcloud secrets add-iam-policy-binding {environment}/ebay-auth/refresh-token/ACCOUNT_ID \\')
    print('  --member="serviceAccount:auth-proxy@PROJECT.iam.gserviceaccount.com" \\')
    print('  --role="roles/secretmanager.secretAccessor"')


def create_aws_secrets(environment: str, create_key: bool = False):
    """Create secrets structure in AWS Secrets Manager."""
    print(f"Setting up AWS secrets for environment: {environment}")
    
    if create_key:
        key = generate_encryption_key()
        print(f"\nGenerated encryption key: {key}")
        print(f"\nTo create the secret, run:")
        print(f'aws secretsmanager create-secret \\')
        print(f'  --name {environment}/encryption/master-key/main \\')
        print(f'  --secret-string "{key}"')
    
    print(f"\nSecret naming structure for {environment}:")
    print(f"  - {environment}/ebay-auth/refresh-token/{{account-id}}")
    print(f"  - {environment}/google-sheets/service-account-key/main")
    print(f"  - {environment}/email/sendgrid-api-key/main")
    print(f"  - {environment}/ebay-api/credentials/main")
    print(f"  - {environment}/encryption/master-key/main")
    
    print("\nTo grant access to IAM roles:")
    print(f'aws secretsmanager put-resource-policy \\')
    print(f'  --secret-id {environment}/ebay-auth/refresh-token/ACCOUNT_ID \\')
    print('  --resource-policy file://policy.json')


def main():
    parser = argparse.ArgumentParser(
        description='Setup secrets management structure'
    )
    parser.add_argument(
        '--provider',
        choices=['gcp', 'aws'],
        required=True,
        help='Secrets manager provider (gcp or aws)'
    )
    parser.add_argument(
        '--environment',
        choices=['development', 'staging', 'production'],
        required=True,
        help='Environment to setup'
    )
    parser.add_argument(
        '--create-encryption-key',
        action='store_true',
        help='Generate a new encryption key'
    )
    
    args = parser.parse_args()
    
    if args.provider == 'gcp':
        create_gcp_secrets(args.environment, args.create_encryption_key)
    elif args.provider == 'aws':
        create_aws_secrets(args.environment, args.create_encryption_key)


if __name__ == '__main__':
    main()
