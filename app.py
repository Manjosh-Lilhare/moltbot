from flask import Flask,render_template_string,request
import datetime

app = Flask(__name__)

HTML = """
<!DOCTYPE html>
<html>
<head>
<title>MoltBot Core</title>
<style>
body{background:#020617;color:#22c55e;font-family:monospace;text-align:center;padding:40px}
button,input{padding:10px;margin:10px;border-radius:8px;border:none}
button{background:#22c55e;color:black;font-weight:bold;cursor:pointer}
.box{border:1px solid #22c55e;padding:20px;border-radius:12px;display:inline-block}
</style>
</head>
<body>
<h1>🧠 MoltBot Control Core</h1>
<div class="box">
<p>Server Time: {{time}}</p>

<form method="post">
<input name="cmd" placeholder="Enter command"/>
<br>
<button type="submit">Execute</button>
</form>

<p>{{result}}</p>
</div>
</body>
</html>
"""

def run_command(cmd):
    if cmd=="ping":
        return "MoltBot Alive ✅"
    elif cmd=="time":
        return str(datetime.datetime.now())
    elif cmd=="status":
        return "All systems running 🚀"
    else:
        return "Unknown command"

@app.route("/",methods=["GET","POST"])
def home():
    result=""
    if request.method=="POST":
        cmd=request.form.get("cmd")
        result=run_command(cmd)
    return render_template_string(HTML,time=datetime.datetime.now(),result=result)

app.run(host="0.0.0.0",port=5000)

