# Secrets Management Scripts

Helper scripts for managing secrets in the eBay Listing Manager application.

## Prerequisites

Install required dependencies:
```bash
pip install cryptography
```

For GCP:
```bash
pip install google-cloud-secret-manager
gcloud auth login
```

For AWS:
```bash
pip install boto3
aws configure
```

## Scripts

### setup-secrets.py

Initialize secrets structure for an environment.

**Usage:**
```bash
# Setup GCP secrets structure
python setup-secrets.py --provider gcp --environment production

# Setup AWS secrets structure
python setup-secrets.py --provider aws --environment staging

# Generate encryption key during setup
python setup-secrets.py --provider gcp --environment production --create-encryption-key
```

**What it does:**
- Displays secret naming structure for the environment
- Generates encryption key if requested
- Provides commands to create secrets and grant access

### rotate-encryption-key.py

Rotate the encryption master key used for encrypting eBay refresh tokens.

**Usage:**
```bash
# Rotate GCP encryption key
python rotate-encryption-key.py --provider gcp --environment production

# Rotate AWS encryption key
python rotate-encryption-key.py --provider aws --environment production
```

**What it does:**
- Generates a new encryption key
- Provides step-by-step instructions for rotation
- Includes commands for storing new key and re-encrypting tokens

**Rotation Schedule:** Annually or on security incident

### rotate-service-account-key.py

Rotate Google Service Account keys used for Sheets API access.

**Usage:**
```bash
# Rotate service account key (stored in GCP)
python rotate-service-account-key.py --provider gcp --environment production

# Rotate service account key (stored in AWS)
python rotate-service-account-key.py --provider aws --environment production
```

**What it does:**
- Provides step-by-step instructions for creating new key
- Includes commands for storing and verifying new key
- Guides through deletion of old key

**Rotation Schedule:** Every 90 days

## Security Best Practices

1. **Run scripts from secure environment**
   - Use a secure workstation with encrypted disk
   - Ensure no screen sharing or recording during rotation

2. **Verify permissions**
   - Ensure you have necessary IAM permissions
   - Use least-privilege service accounts

3. **Test in staging first**
   - Always test rotation procedures in staging
   - Verify application works before rotating production

4. **Keep backups**
   - Export secrets to encrypted backup before rotation
   - Store backups in secure location separate from secrets manager

5. **Document rotation**
   - Record rotation date and who performed it
   - Update rotation schedule tracking

6. **Monitor after rotation**
   - Watch application logs for errors
   - Verify all services can access secrets
   - Test critical functionality

## Troubleshooting

### Permission Denied

**Error:** "Permission denied when accessing secret"

**Solution:**
- Verify your user/service account has required IAM roles
- For GCP: `roles/secretmanager.admin` or `roles/secretmanager.secretAccessor`
- For AWS: `secretsmanager:GetSecretValue` and `secretsmanager:PutSecretValue`

### Secret Not Found

**Error:** "Secret not found"

**Solution:**
- Verify secret name matches naming convention exactly
- Check you're using correct environment name
- Ensure secret was created in correct project/account

### Encryption Key Mismatch

**Error:** "Failed to decrypt token"

**Solution:**
- Verify you're using correct encryption key version
- Check if key was recently rotated
- Ensure all tokens were re-encrypted with new key

## Additional Resources

- [Secrets Management Documentation](../docs/secrets-management.md)
- [Google Cloud Secret Manager](https://cloud.google.com/secret-manager/docs)
- [AWS Secrets Manager](https://docs.aws.amazon.com/secretsmanager/)
