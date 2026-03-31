import subprocess

# ✅ Use raw strings (r"") to avoid escape issues like \g, \b, etc.
server1 = subprocess.Popen(["python", r"D:\glosory_project_zip\python_projects_grocery_webapp-main\backend\ram.py"])
server2 = subprocess.Popen(["python", r"D:\glosory_project_zip\python_projects_grocery_webapp-main\backend\server.py"])

try:
    print("Both Flask servers are running!")
    server1.wait()
    server2.wait()
except KeyboardInterrupt:
    print("Stopping servers...")
    server1.terminate()
    server2.terminate()
