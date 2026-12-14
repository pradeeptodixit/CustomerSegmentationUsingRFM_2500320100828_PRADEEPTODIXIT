# Oracle compatibility pack

The implemented project database is SQLite, and the supplied database/tests are SQLite-specific. This folder provides Oracle-compatible DDL, query/view examples and a loading outline to address the project-list request for Oracle scripts. **These scripts are templates and have not been executed or validated on Oracle Database.**

Before an Oracle run, provision staging tables, confirm source-to-stage column mappings, create SQL*Loader control files or external tables, load dimensions before facts, and run reconciliation/constraint checks. Oracle differences include `VARCHAR2` instead of SQLite `TEXT`, `NUMBER` instead of SQLite integer/real types, `DATE`/`TIMESTAMP`, `NVL` instead of `IFNULL`, and `TRUNC(date,'MM')` for month truncation. `LAG` and analytic ranking functions are supported.
