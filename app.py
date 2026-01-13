from flask import Flask, render_template, request, flash, redirect, url_for, session
from ldap3 import Server, Connection, ALL

app = Flask(__name__)
app.secret_key = 'supersecretkey'  # Used to sign the Session Cookie

# --- CONFIGURATION ---
LDAP_SERVER = 'ldap://localhost:389'
SERVICE_DN = 'cn=admin,dc=example,dc=com'
SERVICE_PASS = 'adminpassword'
BASE_DN = 'dc=example,dc=com'

@app.route('/', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password_input = request.form['password']

        try:
            # 1. Connect & Search
            server = Server(LDAP_SERVER, get_info=ALL)
            service_conn = Connection(server, SERVICE_DN, SERVICE_PASS, auto_bind=True)
            
            service_conn.search(BASE_DN, f'(cn={username})', attributes=['entryDN'])
            
            if len(service_conn.entries) == 0:
                flash('❌ User not found.', 'error')
                return redirect(url_for('login'))

            user_dn = service_conn.entries[0].entry_dn

            # 2. Verify Password
            user_conn = Connection(server, user_dn, password_input)
            if not user_conn.bind():
                flash('❌ Invalid Password.', 'error')
                return redirect(url_for('login'))

            # 3. Check Groups
            group_filter = f'(&(objectClass=groupOfNames)(member={user_dn}))'
            service_conn.search(BASE_DN, group_filter, attributes=['cn'])
            groups = [entry.cn.value for entry in service_conn.entries]
            
            # 4. Create Session (The "Cookie")
            session['logged_in'] = True
            session['username'] = username
            
            if 'admins' in groups:
                session['role'] = 'Admin'
            else:
                session['role'] = 'User'

            user_conn.unbind()
            service_conn.unbind()
            
            # Redirect to the dashboard instead of just flashing a message
            return redirect(url_for('dashboard'))

        except Exception as e:
            flash(f'System Error: {str(e)}', 'error')
            return redirect(url_for('login'))

    return render_template('login.html')

@app.route('/dashboard')
def dashboard():
    # Protect this route: If user has no cookie, kick them out
    if not session.get('logged_in'):
        return redirect(url_for('login'))
    
    return render_template('dashboard.html', username=session['username'], role=session['role'])

@app.route('/logout')
def logout():
    session.clear()  # Delete the cookie
    flash('You have been logged out.', 'success')
    return redirect(url_for('login'))
from ldap3 import MODIFY_REPLACE

@app.route('/change_password', methods=['POST'])
def change_password():
    if not session.get('logged_in'):
        return redirect(url_for('login'))
    
    current_user_dn = None
    new_password = request.form['new_password']
    
    # We need to find the user's DN again (or store it in session, but searching is safer)
    try:
        # 1. Admin binds to find the user's DN
        server = Server(LDAP_SERVER, get_info=ALL)
        admin_conn = Connection(server, SERVICE_DN, SERVICE_PASS, auto_bind=True)
        admin_conn.search(BASE_DN, f'(cn={session["username"]})', attributes=['entryDN'])
        current_user_dn = admin_conn.entries[0].entry_dn
        
        # 2. Bind AS THE USER to ensure they have permission to change their own password
        # (Alternatively, Admin can force reset, but self-service is better)
        # For simplicity in this demo, we will use the ADMIN connection to reset it 
        # (simulating an "IT Admin Reset" or a highly privileged app).
        
        admin_conn.extend.standard.modify_password(current_user_dn, None, new_password)
        flash('✅ Password Successfully Changed!', 'success')
        admin_conn.unbind()
        
    except Exception as e:
        flash(f'❌ Error changing password: {str(e)}', 'error')

    return redirect(url_for('dashboard'))
if __name__ == '__main__':
    print("🚀 Starting Web Server with Sessions...")
    app.run(debug=True, port=5000)