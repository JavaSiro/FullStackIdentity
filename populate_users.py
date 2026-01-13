from ldap3 import Server, Connection, ALL, NTLM, SUBTREE
from ldap3.core.exceptions import LDAPException

# 1. Configuration
LDAP_SERVER = 'ldap://localhost:389'
LDAP_USER = 'cn=admin,dc=example,dc=com'
LDAP_PASSWORD = 'adminpassword'
BASE_DN = 'dc=example,dc=com'

def add_entry(conn, dn, object_class, attributes):
    """Helper function to add an entry and handle if it already exists."""
    print(f"Adding: {dn}...", end=" ")
    try:
        conn.add(dn, object_class, attributes)
        print("SUCCESS")
    except LDAPException as e:
        if "already exists" in str(e):
            print("EXISTS (Skipping)")
        else:
            print(f"FAILED: {e}")

def main():
    # 2. Connect to the Server
    server = Server(LDAP_SERVER, get_info=ALL)
    conn = Connection(server, user=LDAP_USER, password=LDAP_PASSWORD)
    
    if not conn.bind():
        print(f"❌ Connection Failed: {conn.result}")
        return

    print("✅ Connected to LDAP Server as Admin.")

    # 3. Create Organizational Units (OUs) - like folders
    add_entry(conn, f'ou=users,{BASE_DN}', ['top', 'organizationalUnit'], {})
    add_entry(conn, f'ou=groups,{BASE_DN}', ['top', 'organizationalUnit'], {})

    # 4. Create User: Alice
    alice_dn = f'cn=alice,ou=users,{BASE_DN}'
    alice_attrs = {
        'sn': 'Smith',
        'givenName': 'Alice',
        'userPassword': 'password123',  # In real life, hash this!
        'mail': 'alice@example.com'
    }
    add_entry(conn, alice_dn, ['top', 'person', 'organizationalPerson', 'inetOrgPerson'], alice_attrs)

    # 5. Create User: Bob
    bob_dn = f'cn=bob,ou=users,{BASE_DN}'
    bob_attrs = {
        'sn': 'Jones',
        'givenName': 'Bob',
        'userPassword': 'password123',
        'mail': 'bob@example.com'
    }
    add_entry(conn, bob_dn, ['top', 'person', 'organizationalPerson', 'inetOrgPerson'], bob_attrs)

    # 6. Create Group: Admins (and add Alice to it)
    group_dn = f'cn=admins,ou=groups,{BASE_DN}'
    group_attrs = {
        'member': [alice_dn]  # This links Alice to this group
    }
    add_entry(conn, group_dn, ['top', 'groupOfNames'], group_attrs)

    # 7. Close
    conn.unbind()
    print("\n🎉 Population Complete. Database is ready.")

if __name__ == '__main__':
    main()