# DbDocGen — High-Level Purpose & Value Proposition

## What Is DbDocGen?

**DbDocGen** (Database Documentation Generator) is a professional reverse-engineering tool that connects to a live database, extracts the full schema, and produces ready-to-use technical documentation in Markdown, HTML, and PDF formats — in minutes, without writing a single query by hand.

It supports:

| Platform | Notes |
|---|---|
| **Microsoft SQL Server** | Windows & SQL authentication |
| **PostgreSQL** | Full schema support |
| **Oracle** | Enterprise metadata, TNS support |
| **IBM Informix** | Full schema extraction |
| **Microsoft Dataverse / Dynamics 365** | OAuth2 via Azure AD |

---

## The Problem It Solves

Most teams that maintain applications backed by a relational database or Dataverse environment share the same pain:

> *"We know what the application does, but nobody fully knows what the database looks like anymore."*

Over months and years of development, databases accumulate tables, views, columns, constraints, and relationships that are rarely documented — or were documented once and never updated. The result is a growing list of problems that slow teams down and increase risk.

---

## Why Customers Need This Tool

### 1. No Up-to-Date Data Dictionary
Column names change, tables are added, relationships evolve. Hand-maintained spreadsheets fall out of sync immediately. DbDocGen generates a **complete, accurate data dictionary** directly from the live schema every time it runs — always current, zero manual effort.

### 2. New Developers Take Too Long to Onboard
Without a map of the data model, new team members spend weeks asking questions or reading old code to understand what tables exist, what they contain, and how they relate. DbDocGen produces an **ER diagram and structured table-by-table reference** that answers those questions in one document.

### 3. Support & Maintenance Is Risky Without Schema Knowledge
When a bug report references an unexpected field value or a migration introduces a breaking change, the team needs to understand data relationships fast. DbDocGen's **relationship mapping and foreign key documentation** make impact analysis fast and reliable.

### 4. Audits & Compliance Require Formal Documentation
Regulatory or internal audits (SOX, HIPAA, ISO, etc.) often require formal evidence of what data the system stores and how it is structured. DbDocGen can produce **PDF documentation suitable for audit packages** on demand, without a manual documentation sprint.

### 5. Dataverse / Dynamics 365 Customizations Are Hard to Track
Organizations that customize Dataverse environments (custom entities, fields, relationships) have no built-in tool to export their full data model as readable documentation. DbDocGen connects via the **Dataverse Web API using OAuth2** and documents every entity, attribute, and relationship — including custom ones — in the same professional format as any SQL database.

### 6. Developer Productivity — Ready-to-Use SQL Templates
Every table section includes copy-paste `SELECT`, `INSERT`, `UPDATE`, and `DELETE` templates built from the actual column names. Developers stop rewriting boilerplate and can **focus on business logic**.

### 7. Schema Diagrams for Stakeholder Communication
Business analysts, architects, and project managers need to understand the data model without reading SQL. DbDocGen generates **Mermaid ER diagrams** embedded in the documentation and exportable as `.mmd` files for use in GitHub, GitLab, or diagram editors.

---

## Who Benefits

| Role | How DbDocGen Helps |
|---|---|
| **Application Developer** | Understand the schema quickly; get copy-paste SQL templates |
| **DBA / Data Engineer** | Automate documentation for deployments and migrations |
| **Business Analyst** | Read ER diagrams and field descriptions without needing database access |
| **Project Manager** | Share professional documentation with clients and stakeholders |
| **Auditor / Compliance Officer** | Receive formal PDF documentation of the data model on demand |
| **New Team Member** | Onboard faster with a complete reference document |

---

## Key Output Artifacts

- **Data Dictionary** — Every table, view, column, data type, constraint, and description
- **ER Diagram** — Visual entity-relationship diagram (Mermaid, embedded or exported as `.mmd`)
- **Sample SQL Queries** — `SELECT`, `INSERT`, `UPDATE`, `DELETE` per table, ready to use
- **Multiple Formats** — Markdown (version-control friendly), HTML (shareable), PDF (audit-ready)

---

## The Business Case in One Sentence

> DbDocGen eliminates the documentation gap that exists in virtually every team maintaining a database-backed application — turning an undocumented or out-of-date schema into professional, accurate, shareable documentation in minutes.
