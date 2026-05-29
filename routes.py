from flask import Blueprint, render_template, request, jsonify, session, redirect, url_for, flash
import os
import subprocess
import sys
from functools import wraps
from core.ai_analyzer import analyze_code_architect
from core.utils import detect_language
from database import save_review, get_reviews, get_review_by_id, create_user, authenticate_user

main_bp = Blueprint('main', __name__)

def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            return redirect(url_for('main.signin'))
        return f(*args, **kwargs)
    return decorated_function

@main_bp.route("/")
def home():
    if 'user_id' in session:
        return redirect(url_for('main.workspace'))
    return render_template("home.html")

@main_bp.route("/signup", methods=["GET", "POST"])
def signup():
    if request.method == "POST":
        username = request.form.get("username")
        password = request.form.get("password")
        email = request.form.get("email")
        contact_number = request.form.get("contact_number")
        
        # We assume the user checked the 'robot' checkbox if they got this far
        if create_user(username, password, email, contact_number):
            return redirect(url_for('main.signin'))
        else:
            return render_template("signup.html", error="Username already exists")
    return render_template("signup.html")

@main_bp.route("/signin", methods=["GET", "POST"])
def signin():
    if request.method == "POST":
        username = request.form.get("username")
        password = request.form.get("password")
        user_id = authenticate_user(username, password)
        if user_id:
            session['user_id'] = user_id
            session['username'] = username
            return redirect(url_for('main.workspace'))
        else:
            return render_template("signin.html", error="Invalid credentials")
    return render_template("signin.html")

@main_bp.route("/logout")
def logout():
    session.clear()
    return render_template("home.html")

@main_bp.route("/workspace", methods=["GET", "POST"])
@login_required
def workspace():
    if request.method == "POST":
        code = request.form.get("code") or ""
        file = request.files.get("file")
        if file and file.filename: 
            code = file.read().decode("utf-8", errors="ignore")
        
        lang = detect_language(code, file.filename if file else "")
        
        data = analyze_code_architect(code, lang)
        
        # Ensure that if the AI returned literal '\n' strings instead of actual line breaks, we format them correctly.
        if 'clean_code' in data and isinstance(data['clean_code'], str):
            data['clean_code'] = data['clean_code'].replace('\\n', '\n')
            
        rid = save_review(session['user_id'], code, lang, data['overall_score'], data)
        session['review_id'] = rid
        return redirect(url_for('main.result'))
    
    return render_template("index.html")

@main_bp.route("/result")
@login_required
def result():
    rid = session.get('review_id')
    if not rid: 
        return redirect(url_for('main.workspace'))
    bundle = get_review_by_id(rid, session['user_id'])
    if not bundle:
        return redirect(url_for('main.workspace'))
    return render_template("result.html", 
                         data=bundle['data'], 
                         language=bundle['language'], 
                         original_code=bundle['code'])

@main_bp.route("/history")
@login_required
def history():
    return render_template("history.html", reviews=get_reviews(session['user_id']))

@main_bp.route("/clear_history", methods=["POST"])
@login_required
def clear_history():
    from database import clear_user_history
    clear_user_history(session['user_id'])
    return redirect(url_for('main.history'))

@main_bp.route("/run", methods=["POST"])
@login_required
def run_code():
    req = request.json
    code = req.get("code", "")
    lang = req.get("language", "python").lower()
    
    if lang == "html": 
        return jsonify({"output": code, "is_html": True})
    try:
        if lang == "python":
            res = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, timeout=5)
            return jsonify({"output": res.stdout, "error": res.stderr})
        elif lang == "sql":
            import sqlite3
            conn = sqlite3.connect(':memory:')
            cur = conn.cursor()
            try:
                # Execute the script
                cur.executescript(code)
                conn.commit()
                output = "SQL execution successful."
                
                # If there's a SELECT, try to show the latest result
                queries = [q.strip() for q in code.split(';') if q.strip()]
                if queries and queries[-1].lower().startswith("select"):
                    cur.execute(queries[-1])
                    rows = cur.fetchall()
                    if rows:
                        output += "\n\nResults:\n" + "\n".join(str(row) for row in rows)
                    else:
                        output += "\n\n(Empty set)"
                
                conn.close()
                return jsonify({"output": output, "error": ""})
            except Exception as e:
                return jsonify({"output": "", "error": f"SQL Error: {str(e)}"})
        elif lang == "java":
            import re, tempfile, shutil
            # Extract the public class name to name the file correctly
            match = re.search(r'public\s+class\s+(\w+)', code)
            classname = match.group(1) if match else "Main"
            
            temp_dir = tempfile.mkdtemp()
            java_file = os.path.join(temp_dir, f"{classname}.java")
            try:
                with open(java_file, 'w') as f: f.write(code)
                
                # 1. Compile the Java file
                comp = subprocess.run(['javac', java_file], capture_output=True, text=True, timeout=10)
                if comp.returncode != 0:
                    return jsonify({"output": comp.stdout, "error": comp.stderr})
                
                # 2. Run the compiled class
                run = subprocess.run(['java', '-cp', temp_dir, classname], capture_output=True, text=True, timeout=10)
                return jsonify({"output": run.stdout, "error": run.stderr})
            except Exception as e: return jsonify({"output": "", "error": f"Java Runtime Error: {str(e)}"})
            finally: shutil.rmtree(temp_dir, ignore_errors=True)
        elif lang == "js":
            try:
                res = subprocess.run(['node', '-e', code], capture_output=True, text=True, timeout=5)
                return jsonify({"output": res.stdout, "error": res.stderr})
            except Exception as e: return jsonify({"output": "", "error": f"Node.js Execution failed: {str(e)}"})
        return jsonify({"output": f"Execution for {lang} not supported in web environment.", "error": ""})
    except Exception as e: 
        return jsonify({"output": "", "error": str(e)})
