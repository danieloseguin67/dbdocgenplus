# Dataverse Connection Setup Guide

This guide explains how to connect the Database Documentation Generator to Microsoft Dataverse (Dynamics 365).

## Prerequisites

### 1. Install Required Python Packages

```bash
pip install msal requests
```

Or install all requirements:

```bash
pip install -r requirements.txt
```

### 2. Azure AD App Registration

To connect to Dataverse, you need to register an application in Azure Active Directory:

1. **Go to Azure Portal**: https://portal.azure.com
2. **Navigate to Azure Active Directory** → **App registrations**
3. **Click "New registration"**
   - Name: `Dataverse Documentation Generator` (or any name)
   - Supported account types: Select appropriate option (usually "Accounts in this organizational directory only")
   - Redirect URI: Leave blank for now
   - Click **Register**

4. **Note the Application (client) ID and Directory (tenant) ID** from the Overview page

5. **Create a Client Secret**:
   - Go to **Certificates & secrets**
   - Click **New client secret**
   - Description: `DocGen Secret`
   - Expires: Choose an appropriate duration
   - Click **Add**
   - **IMPORTANT**: Copy the secret **Value** immediately (you won't be able to see it again)

6. **Configure API Permissions**:
   - Go to **API permissions**
   - Click **Add a permission**
   - Select **Dynamics CRM**
   - Select **Application permissions** (for service-to-service authentication)
   - Check **user_impersonation**
   - Click **Add permissions**
   - Click **Grant admin consent** (requires admin privileges)

### 3. Configure Dataverse Application User

1. **Go to Power Platform Admin Center**: https://admin.powerplatform.microsoft.com
2. **Select your environment**
3. **Settings** → **Users + permissions** → **Application users**
4. **Click "New app user"**
   - App: Select the app you registered in Azure AD
   - Business unit: Select appropriate business unit
   - Security roles: Assign appropriate roles (e.g., System Administrator or System Customizer for full access)
5. **Click "Create"**

## Using Dataverse Connection in DbDocGen

### 1. Launch the Application

```bash
python dbdocgen.py
```

### 2. Select Database Type

- Select **Dataverse** from the database type options

### 3. Enter Connection Details

When you select Dataverse, the form will show Dataverse-specific fields:

- **Environment URL**: Your Dataverse environment URL
  - Format: `https://yourorg.crm.dynamics.com`
  - Example: `https://contoso.crm.dynamics.com`
  - Find this in Power Platform Admin Center → Environment → Environment URL

- **Client ID**: The Application (client) ID from Azure AD app registration
  - Example: `12345678-1234-1234-1234-123456789abc`

- **Client Secret**: The secret value you created in Azure AD
  - Example: `abc123~DEF456.ghi789_JKL012`

- **Tenant ID**: The Directory (tenant) ID from Azure AD
  - Example: `87654321-4321-4321-4321-cba987654321`

### 4. Test Connection

Click **Test Connection** to verify your credentials and connection settings.

### 5. Generate Documentation

1. Choose documentation options (tables, views, relationships, etc.)
2. Select output folder
3. Choose export formats (HTML, PDF)
4. Click **Generate Documentation**

## What Gets Documented

The Dataverse connector will extract and document:

- **Entities (Tables)**: Both custom and customizable system entities
  - Entity logical name and display name
  - Entity description
  - Primary ID and Name attributes

- **Attributes (Columns)**: All readable attributes for each entity
  - Attribute logical name
  - Data type
  - Display name and description
  - Required/optional status
  - Primary key indicators

- **Relationships**: Many-to-One relationships (foreign keys)
  - Relationship schema name
  - Referenced entity and attribute
  - Referencing attribute

- **Metadata**: Entity set names, customization status, etc.

## Performance Notes

- The connector limits extraction to **50 entities** by default to avoid long processing times
- Each entity's relationships are limited to **20** to maintain reasonable documentation size
- For very large Dataverse environments, consider:
  - Connecting during off-peak hours
  - Reviewing the generated documentation incrementally
  - Modifying the limits in `db_parser.py` if needed

## Troubleshooting

### Authentication Failed

**Error**: `Dataverse authentication failed: AADSTS*****`

**Solutions**:
1. Verify Client ID, Client Secret, and Tenant ID are correct
2. Ensure the client secret hasn't expired
3. Check that API permissions are granted and admin consent is given
4. Verify the app user is created in the Dataverse environment

### Permission Denied

**Error**: `403 Forbidden` or `Access Denied`

**Solutions**:
1. Verify the application user has appropriate security roles
2. Check that the app user is associated with the correct business unit
3. Ensure the security role has privileges to read entity metadata

### Environment URL Not Found

**Error**: `Connection failed` or `Invalid URL`

**Solutions**:
1. Verify the environment URL is correct (check Power Platform Admin Center)
2. Ensure the URL includes `https://` prefix
3. Check that the environment is active and accessible
4. Verify your network allows access to the Dataverse endpoint

### Missing Dependencies

**Error**: `ImportError: No module named 'msal'`

**Solutions**:
1. Install required packages: `pip install msal requests`
2. Or install all requirements: `pip install -r requirements.txt`

## Security Best Practices

1. **Protect Client Secrets**: Never commit client secrets to source control
2. **Use Short-Lived Secrets**: Set client secret expiration to a reasonable duration
3. **Least Privilege**: Grant only necessary permissions to the application user
4. **Regular Rotation**: Rotate client secrets periodically
5. **Audit Logs**: Monitor Azure AD and Dataverse audit logs for application usage

## Alternative: Interactive Authentication

For development or personal use, you may want to implement interactive authentication instead of client credentials. This would require:
- Using `PublicClientApplication` instead of `ConfidentialClientApplication`
- Implementing device code flow or interactive browser flow
- Not requiring app user creation in Dataverse

Contact your administrator if you need help setting up interactive authentication.

## Additional Resources

- [Microsoft Dataverse Web API Reference](https://learn.microsoft.com/en-us/power-apps/developer/data-platform/webapi/overview)
- [Azure AD App Registration Guide](https://learn.microsoft.com/en-us/azure/active-directory/develop/quickstart-register-app)
- [MSAL Python Documentation](https://msal-python.readthedocs.io/)
- [Dataverse Security Concepts](https://learn.microsoft.com/en-us/power-platform/admin/security-roles-privileges)

## Support

If you encounter issues:
1. Check the console output for detailed error messages
2. Review Azure AD sign-in logs
3. Verify Dataverse audit logs
4. Consult the troubleshooting section above
5. Contact your Power Platform administrator for environment-specific issues
