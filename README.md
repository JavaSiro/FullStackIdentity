# Full Stack Identity: LDAP & Python Authentication System

## 📌 Project Overview
This project is a bare-metal simulation of an Enterprise Identity Management (IdM) system. It simulates a corporate environment "from scratch" using **Docker** for infrastructure, **OpenLDAP** for the directory database, and **Flask (Python)** for the client application.

It demonstrates the full Authentication (AuthN) and Authorization (AuthZ) lifecycle:
1.  **Infrastructure:** Containerized OpenLDAP server running on `localhost:389`.
2.  **Provisioning:** Automated Python script to populate users and groups.
3.  **Authentication:** A Service Bind -> User Search -> User Bind workflow.
4.  **Authorization:** Role-Based Access Control (RBAC) protecting specific web routes.

## 🏗 Architecture
The system follows a standard Client-Server topology using the LDAP wire protocol.

```text
[ Browser ]  <-->  [ Flask App (Python) ]  <-->  [ OpenLDAP (Docker) ]
(Frontend)         (Auth Logic)                  (Database: 389)
   |                    |                             |
   |                    |                             ^
   v                    v                             |
User sees           Validates Credentials      Stores Users (Alice/Bob)
Login Form          & Issues Session Cookie    & Groups (Admins)