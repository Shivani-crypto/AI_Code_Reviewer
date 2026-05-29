import numpy as np
from sklearn.ensemble import RandomForestRegressor

def calculate_objective_metrics(code):
    """Calculates reality-based metrics using static analysis."""
    lines = code.split('\n')
    line_count = len(lines)
    comment_count = len([l for l in lines if l.strip().startswith(('#', '//', '/*'))])
    
    # Heuristics for Reality
    complexity = code.count('if ') + code.count('for ') + code.count('while ') + code.count('catch ')
    security_risks = sum(code.count(x) for x in ['eval(', 'exec(', 'shell=True', 'subprocess.', 'chmod'])
    
    # Normalize to 0-10
    doc_score = min(10, (comment_count / max(1, line_count)) * 50) # 20% comments = 10/10
    perf_score = max(0, 10 - (complexity / max(1, line_count / 10))) # High complexity per line = low score
    sec_score = max(0, 10 - (security_risks * 2))
    
    return {
        "quality": round(min(10, (doc_score + perf_score) / 2), 1),
        "performance": round(perf_score, 1),
        "security": round(sec_score, 1)
    }

def ml_predict_reliability(scores, objective_data):
    # Expanded training data for better 'Reality' variance
    X = np.array([
        [10,10,10, 0], [8,9,8, 2], [5,5,5, 5], [2,2,2, 10],
        [9,9,8, 1], [7,6,7, 4], [4,4,3, 7], [1,1,1, 15]
    ])
    y = np.array([99.5, 87.2, 52.4, 18.1, 91.0, 75.3, 38.9, 4.2])
    
    model = RandomForestRegressor(n_estimators=100, random_state=42).fit(X, y)
    
    # Combined AI + Objective features
    features = np.array([[
        scores['quality'], 
        scores['performance'], 
        scores['security'],
        objective_data['security_risks'] # Use raw risk count as a weight
    ]])
    
    prediction = model.predict(features)[0]
    return round(float(prediction), 1)
