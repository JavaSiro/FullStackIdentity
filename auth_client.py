from ldap3 import Server, Connection, ALL

# --- CONFIGURATION ---
LDAP_SERVER = 'ldap://localhost:389'
# The "Service Account" used to search for users before they log in
SERVICE_DN = 'cn=admin,dc=example,dc=com'
SERVICE_PASS = 'adminpassword'
BASE_DN = 'dc=example,dc=com'

def authenticate_user(username, password_input):
    print(f"\n--- Attempting Login for: {username} ---")
    
    # 1. Connect as Service Account to find the user
    server = Server(LDAP_SERVER, get_info=ALL)
    service_conn = Connection(server, SERVICE_DN, SERVICE_PASS, auto_bind=True)
    
    # 2. Search for the user's DN (Distinguished Name)
    # We search for a person where 'uid' or 'cn' matches the username
    search_filter = f'(cn={username})'
    service_conn.search(BASE_DN, search_filter, attributes=['entryDN'])
    
    if len(service_conn.entries) == 0:
        print("❌ User not found in directory.")
        service_conn.unbind()
        return False
        
    user_dn = service_conn.entries[0].entry_dn
    print(f"   Found User DN: {user_dn}")
    
    # 3. Verify Password (The "Bind" test)
    # We try to create a NEW connection using the Found DN and the Input Password
    user_conn = Connection(server, user_dn, password_input)
    if not user_conn.bind():
        print("❌ Password incorrect.")
        return False
    
    print("✅ Password correct. Authentication successful.")

    # 4. Check Group Membership (Authorization)
    # We look for groups that have this user as a 'member'
    group_filter = f'(&(objectClass=groupOfNames)(member={user_dn}))'
    service_conn.search(BASE_DN, group_filter, attributes=['cn'])
    
    groups = [entry.cn.value for entry in service_conn.entries]
    print(f"   User belongs to groups: {groups}")
    
    if 'admins' in groups:
        print("   🌟 User is an ADMIN. Access Granted to Server Room.")
    else:
        print("   User is a Standard User. Access Granted to Lobby.")

    user_conn.unbind()
    service_conn.unbind()
    return True

if __name__ == '__main__':
    # Test 1: Successful Admin Login
    authenticate_user('alice', 'password123')

    # Test 2: Successful Regular Login
    authenticate_user('bob', 'password123')

    # Test 3: Wrong Password
    authenticate_user('alice', 'wrongpass')