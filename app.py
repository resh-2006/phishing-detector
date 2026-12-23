from flask import Flask, render_template, request, redirect, session
import joblib, re
from datetime import datetime

app = Flask(__name__)
app.secret_key = 'secret123'
model = joblib.load('model.pkl')
history_list = []
users = {'admin': 'admin123'}

# MODULE 7 - Blacklist
BLACKLIST = ['free-money.com', 'fake-login.com', 'paypal-verify.xyz', 'bit.ly/scam', 'malicious.com']

def get_features(url):
    return [[len(url),
        1 if re.match(r'https?://\d+\.\d+\.\d+\.\d+', url) else 0,
        1 if '@' in url else 0,
        url.count('.'),
        1 if url.startswith('https') else 0]]

def full_scan(url):
    risk = 0
    details = []
    # MODULE 2 - Validation
    if not url.startswith('http'):
        return 100, ["Invalid URL format"]
    # MODULE 3 - Redirection
    if url.count('//') > 1 or '//' in url[8:]:
        risk += 25
        details.append("⚠️ Redirection detected (// in URL)")
    else:
        details.append("✅ No Redirection")
    # MODULE 6 - SSL
    if url.startswith('https'):
        details.append("✅ SSL / HTTPS - Secure")
    else:
        risk += 20
        details.append("❌ No SSL - HTTP only")
    # MODULE 7 - Blacklist
    is_blacklisted = any(b in url for b in BLACKLIST)
    if is_blacklisted:
        risk += 40
        details.append("🚫 BLACKLISTED - Known Malicious Domain!")
    else:
        details.append("✅ Not in Blacklist")
    # MODULE 8 - Rule Based
    if '@' in url:
        risk += 15
        details.append("⚠️ Rule: @ symbol found - Phishing trick")
    if len(url) > 75:
        risk += 10
        details.append("⚠️ Rule: URL too long")
    if 'login' in url.lower() or 'verify' in url.lower() or 'secure' in url.lower():
        risk += 10
        details.append("⚠️ Rule: Suspicious keyword login/verify")
    # MODULE 5 - Domain Age guess
    domain = url.replace('https://','').replace('http://','').split('/')[0]
    if len(domain) < 8:
        risk += 10
        details.append("⚠️ Domain very short - New / Fake possible")
    # MODULE 4 + ML Model
    try:
        pred = model.predict([get_features(url)])[0]
        if pred == 1:
            risk += 30
            details.append("🤖 ML Model: MALICIOUS")
        else:
            details.append("🤖 ML Model: SAFE")
    except:
        pass
    if risk > 100: risk = 100
    return risk, details

@app.route('/register', methods=['GET','POST'])
def register():
    if request.method == 'POST':
        u = request.form['username']; p = request.form['password']
        users[u] = p
        return redirect('/login')
    return render_template('register.html')

@app.route('/login', methods=['GET','POST'])
def login():
    if request.method == 'POST':
        u = request.form['username']; p = request.form['password']
        if u in users and users[u] == p:
            session['user'] = u
            return redirect('/')
        else:
            return "Wrong Username / Password!"
    return render_template('login.html')

@app.route('/', methods=['GET', 'POST'])
def home():
    if 'user' not in session:
        return redirect('/login')
    result = None; url=""; risk=0; details=[]
    if request.method == 'POST':
        url = request.form['url']
        risk, details = full_scan(url)
        # MODULE 9 - Risk Score
        if risk >= 50:
            result = "⚠️ MALICIOUS - Dangerous!"
        elif risk >= 25:
            result = "🟡 SUSPICIOUS - Be Careful!"
        else:
            result = "✅ SAFE - This Website is Safe"
        history_list.append({'url':url,'result':result,'time':datetime.now().strftime("%d-%m-%Y %H:%M"),'risk':risk,'details':details})
    return render_template('index.html', result=result, url=url, risk=risk, details=details)

@app.route('/dashboard')
def dashboard():
    if 'user' not in session: return redirect('/login')
    total=len(history_list); safe=sum(1 for h in history_list if 'SAFE' in h['result']); mal=sum(1 for h in history_list if 'MALICIOUS' in h['result'])
    return render_template('dashboard.html', total=total, safe=safe, malicious=mal, history=history_list)

@app.route('/history')
def history():
    if 'user' not in session: return redirect('/login')
    return render_template('history.html', history=history_list)

@app.route('/report')
def report():
    if 'user' not in session: return redirect('/login')
    return render_template('report.html', history=history_list, total=len(history_list))

@app.route('/logout')
def logout():
    session.clear(); return redirect('/login')

if __name__ == '__main__':
    app.run(debug=True)