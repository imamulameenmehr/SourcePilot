# Secrets Management Structure

This document outlines the secrets management strategy for the eBay Listing Manager application.

## Overview

The application uses cloud-based secrets management services to securely store sensitive credentials:
- **Google Cloud Secret Manager** (recommended for GCP deployments)
- **AWS Secrets Manager** (recommended for AWS deployments)

## Secret Naming Conventions

### Environment-Based Naming

Secrets follow this naming pattern:
```
{environment}/{service}/{secret-type}/{identifier}
```

Examples:
- `production/ebay-auth/refresh-token/account-abc123`
- `staging/ebay-auth/refresh-token/account-xyz789`
- `production/google-sheets/service-account-key/main`
- `production/email/sendgrid-api-key/main`

### Environments

- `development` - Local development environment
- `staging` - Testing/staging environment
- `production` - Production environment

## Secret Types

### 1. eBay OAuth Tokens

**Secret Name Pattern:** `{env}/ebay-auth/refresh-token/{account-id}`

**Content Structure (JSON):**
```json
{
  "account_id": "uuid-v4",
  "account_name": "My Store 1",
  "refresh_token": "encrypted-base64-token",
  "access_token": "short-lived-token",
  "expires_at": "2025-10-30T12:00:00Z",
  "scopes": [
    "https://api.ebay.com/oauth/api_scope",
    "https://api.ebay.com/oauth/api_scope/sell.inventory",
    "https://api.ebay.com/oauth/api_scope/sell.fulfillment"
  ],
  "created_at": "2025-10-01T10:00:00Z"
}
```

**Encryption:**
- Refresh tokens are encrypted using AES-256 before storage
- Encryption key is derived from master key + account_id
- Access tokens are short-lived (2 hours) and stored unencrypted

### 2. Google Service Account Keys

**Secret Name Pattern:** `{env}/google-sheets/service-account-key/main`

**Content:** Raw JSON service account key file from Google Cloud Console

**Permissions Required:**
- `https://www.googleapis.com/auth/spreadsheets` (read/write access to sheets)

### 3. Email Service Credentials

**Secret Name Pattern:** `{env}/email/{service}-api-key/main`

**For SendGrid:**
```json
{
  "api_key": "SG.xxxxxxxxxxxxx",
  "from_email": "bot@example.com",
  "from_name": "eBay Listing Manager Bot"
}
```

**For Gmail:**
```json
{
  "email": "your-email@gmail.com",
  "app_password": "xxxx xxxx xxxx xxxx"
}
```

### 4. eBay API Credentials

**Secret Name Pattern:** `{env}/ebay-api/credentials/main`

**Content Structure (JSON):**
```json
{
  "app_id": "your-ebay-app-id",
  "cert_id": "your-ebay-cert-id",
  "dev_id": "your-ebay-dev-id",
  "environment": "production"
}
```

### 5. Encryption Master Key

**Secret Name Pattern:** `{env}/encryption/master-key/main`

**Content:** Base64-encoded 32-byte Fernet key

**Generation:**
```python
from cryptography.fernet import Fernet
key = Fernet.generate_key()
print(key.decode())
```

## Access Control

### Google Cloud Secret Manager

**Service Account Permissions:**
- Auth Proxy: `roles/secretmanager.secretAccessor` for eBay tokens and encryption key
- Sourcing Bot: `roles/secretmanager.secretAccessor` for Google Sheets and email credentials

**IAM Policy Example:**
```yaml
bindings:
  - role: roles/secretmanager.secretAccessor
    members:
      - serviceAccount:auth-proxy@project.iam.gserviceaccount.com
    condition:
      expression: "resource.name.startsWith('projects/PROJECT_ID/secrets/production/ebay-auth/')"
```

### AWS Secrets Manager

**IAM Policy Example:**
```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Action": [
        "secretsmanager:GetSecretValue",
        "secretsmanager:DescribeSecret"
      ],
      "Resource": "arn:aws:secretsmanager:REGION:ACCOUNT:secret:production/ebay-auth/*"
    }
  ]
}
```

## Secret Rotation

### eBay Refresh Tokens

**Rotation Schedule:** Every 18 months (eBay tokens expire after 18 months of inactivity)

**Rotation Process:**
1. User re-authenticates via OAuth flow
2. New refresh token is obtained
3. Old token is encrypted and stored with timestamp
4. New token replaces old token in secrets manager
5. Old token is kept for 30 days as backup, then deleted

**Automated Rotation Script:** `scripts/rotate-ebay-tokens.py`

### Google Service Account Keys

**Rotation Schedule:** Every 90 days (recommended security practice)

**Rotation Process:**
1. Create new service account key in Google Cloud Console
2. Store new key in secrets manager with version suffix
3. Update application configuration to use new key
4. Verify new key works correctly
5. Delete old key from Google Cloud Console
6. Remove old key from secrets manager after 7 days

**Automated Rotation Script:** `scripts/rotate-service-account-key.py`

### Email API Keys

**Rotation Schedule:** Every 6 months or on security incident

**Rotation Process:**
1. Generate new API key in email service dashboard
2. Store new key in secrets manager
3. Update application configuration
4. Verify email sending works
5. Revoke old API key

### Encryption Master Key

**Rotation Schedule:** Annually or on security incident

**Rotation Process:**
1. Generate new master key
2. Re-encrypt all refresh tokens with new key
3. Store new key in secrets manager
4. Update application configuration
5. Verify token decryption works
6. Delete old key after verification

**Automated Rotation Script:** `scripts/rotate-encryption-key.py`

## Backup and Recovery

### Backup Strategy

**Google Cloud Secret Manager:**
- Automatic versioning enabled for all secrets
- Retain last 10 versions
- Export critical secrets to encrypted backup storage weekly

**AWS Secrets Manager:**
- Automatic versioning enabled
- Retain previous versions for 30 days
- Cross-region replication for production secrets

### Recovery Procedures

**Lost eBay Token:**
1. User must re-authenticate via OAuth flow
2. New token is generated and stored
3. No data loss - listings remain intact

**Lost Service Account Key:**
1. Create new service account key in Google Cloud Console
2. Update secrets manager
3. Restart affected services

**Lost Encryption Key:**
1. All encrypted refresh tokens become unrecoverable
2. Users must re-authenticate all accounts
3. Prevention: Keep encrypted backup of master key in separate secure location

## Monitoring and Alerts

### Secret Access Monitoring

**Metrics to Track:**
- Number of secret access requests per service
- Failed secret access attempts
- Secret rotation completion status
- Secret age (time since last rotation)

**Alerts:**
- Alert when secret is >80% of rotation schedule
- Alert on failed secret access (potential security issue)
- Alert when secret rotation fails

### Implementation

**Google Cloud:**
- Use Cloud Monitoring for secret access logs
- Set up log-based metrics and alerts
- Export logs to BigQuery for analysis

**AWS:**
- Use CloudWatch for secret access logs
- Set up CloudWatch alarms for failed access
- Use CloudTrail for audit logging

## Security Best Practices

1. **Never commit secrets to version control**
   - Use `.env.example` templates without actual values
   - Add `.env` to `.gitignore`

2. **Use environment-specific secrets**
   - Separate secrets for dev, staging, production
   - Never use production secrets in development

3. **Principle of least privilege**
   - Grant minimum required permissions to each service
   - Use service-specific service accounts

4. **Encrypt sensitive data at rest**
   - Use AES-256 encryption for refresh tokens
   - Store encryption keys separately from encrypted data

5. **Audit secret access**
   - Enable logging for all secret access
   - Review logs regularly for suspicious activity

6. **Rotate secrets regularly**
   - Follow rotation schedules defined above
   - Automate rotation where possible

7. **Test secret rotation**
   - Test rotation procedures in staging first
   - Have rollback plan ready

## Setup Instructions

### Google Cloud Secret Manager

1. Enable Secret Manager API:
```bash
gcloud services enable secretmanager.googleapis.com
```

2. Create secrets:
```bash
# Create encryption master key
python scripts/setup-secrets.py --provider gcp --environment production

# Or manually:
echo -n "your-base64-key" | gcloud secrets create production/encryption/master-key/main --data-file=-
```

3. Grant access to service accounts:
```bash
gcloud secrets add-iam-policy-binding production/ebay-auth/refresh-token/account-123 \
  --member="serviceAccount:auth-proxy@project.iam.gserviceaccount.com" \
  --role="roles/secretmanager.secretAccessor"
```

### AWS Secrets Manager

1. Create secrets:
```bash
# Create encryption master key
python scripts/setup-secrets.py --provider aws --environment production

# Or manually:
aws secretsmanager create-secret \
  --name production/encryption/master-key/main \
  --secret-string "your-base64-key"
```

2. Grant access to IAM roles:
```bash
aws secretsmanager put-resource-policy \
  --secret-id production/ebay-auth/refresh-token/account-123 \
  --resource-policy file://policy.json
```

## Helper Scripts

### Setup Script

**Location:** `scripts/setup-secrets.py`

**Usage:**
```bash
# Initialize secrets structure for an environment
python scripts/setup-secrets.py --provider gcp --environment production

# Create encryption key
python scripts/setup-secrets.py --provider gcp --environment production --create-encryption-key
```

### Rotation Scripts

**Location:** `scripts/rotate-*.py`

**Usage:**
```bash
# Rotate encryption key
python scripts/rotate-encryption-key.py --environment production

# Rotate service account key
python scripts/rotate-service-account-key.py --environment production
```

### Backup Script

**Location:** `scripts/backup-secrets.py`

**Usage:**
```bash
# Backup all secrets to encrypted file
python scripts/backup-secrets.py --environment production --output backup.enc
```

## Troubleshooting

### Common Issues

**Issue:** "Permission denied" when accessing secret
- **Solution:** Verify service account has `secretmanager.secretAccessor` role

**Issue:** "Secret not found"
- **Solution:** Check secret name matches naming convention exactly

**Issue:** "Decryption failed"
- **Solution:** Verify encryption key is correct and hasn't been rotated

**Issue:** "Token expired"
- **Solution:** Trigger token refresh via `/token/refresh` endpoint

## References

- [Google Cloud Secret Manager Documentation](https://cloud.google.com/secret-manager/docs)
- [AWS Secrets Manager Documentation](https://docs.aws.amazon.com/secretsmanager/)
- [eBay OAuth Documentation](https://developer.ebay.com/api-docs/static/oauth-tokens.html)
- [Cryptography Best Practices](https://cryptography.io/en/latest/)
