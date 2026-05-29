import io
import base64
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

def detect_language(code, filename=""):
    code_lower = code.lower()
    if filename.endswith(".html") or "<!DOCTYPE html>" in code or "<html" in code: return "HTML"
    if filename.endswith(".css"): return "CSS"
    if filename.endswith(".py") or "def " in code or "import " in code: return "Python"
    if filename.endswith((".js", ".ts")) or "console.log" in code or "function " in code: return "JavaScript"
    if filename.endswith(".java") or "public class " in code: return "Java"
    if filename.endswith(".sql") or any(x in code.upper() for x in ["SELECT ", "CREATE TABLE "]): return "SQL"
    return "Unknown"

def generate_scientific_chart(scores=None):
    if not scores:
        scores = {"quality": 5, "performance": 5, "security": 5}
    
    try:
        plt.figure(figsize=(7, 4))
        plt.style.use('dark_background')
        
        # Ensure categories are clean
        categories = [str(c).capitalize() for c in scores.keys()]
        values = [float(v) for v in scores.values()]
        
        colors = ['#6366f1', '#c084fc', '#10b981']
        bars = plt.barh(categories, values, color=colors[:len(categories)])
        
        plt.xlim(0, 10)
        plt.title("Scientific Code Analysis", color='#818cf8', fontsize=14, pad=15)
        
        for bar in bars:
            width = bar.get_width()
            plt.text(width + 0.2, bar.get_y() + bar.get_height()/2, f"{width}/10", 
                     va='center', color='white', fontweight='bold')
        
        plt.tight_layout()
        buf = io.BytesIO()
        plt.savefig(buf, format='png', transparent=True, dpi=100)
        buf.seek(0)
        img_str = base64.b64encode(buf.read()).decode('utf-8')
        plt.close()
        return img_str
    except Exception as e:
        print(f"CHART ERROR: {e}")
        return None
