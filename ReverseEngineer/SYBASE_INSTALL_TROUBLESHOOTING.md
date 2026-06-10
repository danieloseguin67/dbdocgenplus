# SAP ASE (Sybase) Installation Troubleshooting Guide

**Environment:** Windows 11, SAP ASE 16.1  
**Install Path:** `C:\SAP`  
**Server Name:** `DEVAI`  
**Port:** `5002`  
**SA Account:** `sa`

---

## 1. Verify Sybase Services Are Running

```powershell
Get-Service | Where-Object { $_.Name -like "SYB*" } | Select-Object Name, DisplayName, Status
```

Expected services after a successful install:
| Service Name | Display Name | Expected Status |
|---|---|---|
| `SYBSQL_DEVAI` | SAP SQLServer _ DEVAI | Running |
| `SYBXPS_DEVAI_XP` | SAP XPServer _ DEVAI_XP | Running |

---

## 2. Common Service Startup Errors

### Error 1069 — Logon Failure

The service account password is incorrect or the account lacks "Log on as a service" right.

**Fix — update the service account password:**
```powershell
sc.exe config SYBSQL_HOST obj= ".\admin" password= "YourPassword"
net start SYBSQL_HOST
```

**Fix — switch to LocalSystem (simplest):**
```powershell
sc.exe config SYBSQL_HOST obj= "LocalSystem"
net start SYBSQL_HOST
```

---

### Error 2 — Cannot Find File

The service `ImagePath` in the registry points to the wrong install folder (e.g. `C:\SAP2` instead of `C:\SAP`).

**Check current path:**
```cmd
reg query "HKLM\SYSTEM\CurrentControlSet\Services\SYBSQL_HOST" /v ImagePath
```

**Fix — update the path:**
```cmd
reg add "HKLM\SYSTEM\CurrentControlSet\Services\SYBSQL_HOST" /v ImagePath /t REG_EXPAND_SZ /d "C:\SAP\ASE-16_1\bin\sqlsrvr.exe -sHOST -C" /f
net start SYBSQL_HOST
```

---

### Error 1067 — Process Terminated Unexpectedly

The binary runs but Sybase crashes. Check the error log:
```powershell
Get-Content "C:\SAP\ASE-16_1\install\errorlog" -Tail 40
```

**Common causes:**
- Missing `HOST.cfg` configuration file → server was never configured (see Section 3)
- `master.dat` already exists from a previous install attempt → delete it (see Section 4)
- License file missing → runs on 90-day grace period (acceptable for dev/test)

---

## 3. Server Was Never Configured (Empty Install Directory)

If `C:\SAP\ASE-16_1\install\` is empty and `HOST.cfg` does not exist, the binary was installed but the server was never initialized.

**Run the Server Config tool:**

Start Menu → **SAP → Adaptive Server Enterprise → Server Config**

### Steps in syconfig:

1. **Delete the old broken Windows service first** (if it exists):
   ```cmd
   sc.exe delete SYBSQL_HOST
   ```

2. In syconfig, click **"Create a New SAP ASE Server"**

3. Set:
   - **SAP ASE Name:** `DEVAI`
   - **Error Log Path:** `C:\SAP\ASE-16_1\install\errorlog`
   - **Configuration File Path:** `C:\SAP\DEVAI.cfg`

4. Click **"Network Addresses..."** and set:
   - **Connection Info:** `DEVAI,5002`
   > Note: Port `5000` is reserved by Windows/Hyper-V — use `5002` instead.

5. Click **"Configure Default XP Server..."** and set:
   - **Connection Info:** `DEVAI,5003`

6. **Application Type:** `MIXED`

7. **Server Page Size:** `2k` (default)

8. When asked to optimize — click **No** (can be done later)

9. When asked about overwriting `master.dat` — click **Yes**

---

## 4. "Task Failed: Create the Master Device"

The `master.dat` file already exists from a previous failed attempt.

**Fix:**
```powershell
Remove-Item "C:\SAP\data\master.dat" -Force
```

Then retry the syconfig wizard.

---

## 5. Port 5000 Already in Use

Windows/Hyper-V reserves port 5000. Check:
```cmd
netstat -ano | findstr ":5000"
```

If PID 4 (System) is listening on 5000, use port `5002` for the ASE server instead.  
Update `C:\SAP\ini\sql.ini` accordingly:

```ini
[DEVAI]
master=NLWNSCK,DEVAI,5002
query=NLWNSCK,DEVAI,5002

[DEVAI_XP]
master=NLWNSCK,DEVAI,5003
query=NLWNSCK,DEVAI,5003
```

---

## 6. "Server Name Already Exists" in syconfig

The server name is registered in `C:\SAP\ini\sql.ini` or an old Windows service exists.

**Check sql.ini:**
```cmd
notepad C:\SAP\ini\sql.ini
```
Remove the conflicting `[SERVERNAME]` block, save, then retry.

**Check for leftover Windows service:**
```cmd
sc.exe delete SYBSQL_HOST
```

---

## 7. Connecting to DEVAI

Use the **Interactive SQL GUI** (DBISQL) — `isql.exe` is 32-bit and will not run on 64-bit Windows.

Start Menu → **SAP → Connectivity → Interactive SQL**

Connection settings:
- **Server:** `DEVAI`
- **Port:** `5002`
- **User:** `sa`
- **Password:** *(set during syconfig, or blank if not prompted)*

> Note: The `sa` password is blank if the installer did not prompt for one.  
> If syconfig was run manually, the password is whatever was set in "Configure Service Account".

---

## 8. Default sa Password

- If the installer **did not prompt** for a password → `sa` password is **blank**
- If the installer **prompted** → use the password you entered
- To reset: start ASE in single-user mode and use `sp_password`

---

## 9. License Warning

SAP ASE runs on a **90-day grace period** if no license file is found:

```
SySAM: WARNING: ASE will shutdown on [date], unless a suitable ASE_CORE license is obtained.
```

For development/testing this is acceptable. To obtain a free developer license, register at:  
https://www.sap.com/developer/trials.html

License file location: `C:\SAP\SYSAM-2_0\licenses\`

---

## 10. Creating the mybookstore Demo Database

### Script location:
```
C:\local\projects\powerbuilder\AppDbDocGen\DbDocGen\setup_mybookstore.sql
```

### Run via DBISQL:
1. Open DBISQL and connect to DEVAI
2. **File → Open** → select `setup_mybookstore.sql`
3. Press **F5** to execute

### Tables created:
| Table | Description |
|---|---|
| `dbo.users` | 5 customers |
| `dbo.books` | 8 books across 4 categories |
| `dbo.orders` | 8 orders |
| `dbo.order_items` | 12 order line items |
| `dbo.payments` | 7 payment records |

### Sybase ASE SQL syntax notes:
- `DEFAULT` must come **before** `NOT NULL` in column definitions
- `rows` is a **reserved keyword** — use `row_count` as alias instead
- DBISQL uses `;` as statement terminator, **not** `go`
- Use `NLWNSCK` as the network protocol name in `sql.ini`

### Verify data loaded:
```sql
select 'users'       as tbl, count(*) as row_count from dbo.users;
select 'books'       as tbl, count(*) as row_count from dbo.books;
select 'orders'      as tbl, count(*) as row_count from dbo.orders;
select 'order_items' as tbl, count(*) as row_count from dbo.order_items;
select 'payments'    as tbl, count(*) as row_count from dbo.payments;
```

---

## 11. Connecting from dbdocgen.py

Use these settings in the DbDocGen application:
- **Database Type:** Sybase ASE
- **Server:** `DEVAI`
- **Port:** `5002`
- **Database:** `mybookstore`
- **Username:** `sa`
- **Password:** *(blank or as set during install)*
