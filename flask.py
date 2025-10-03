from flask import Flask, render_template, request
import itertools, re

app = Flask(__name__)

# --- Logic Functions (from your chatbot code) ---
def evaluate_expression(expression, assignment):
    expr = expression.replace('->', 'implies').replace('<->', 'iff')
    expr = expr.replace('^', 'and').replace('&', 'and')
    expr = expr.replace('v', 'or').replace('~', 'not ').replace('!', 'not ')

    def implies(a, b): return (not a) or b
    def iff(a, b): return (a and b) or (not a and not b)

    for prop, value in assignment.items():
        expr = re.sub(r'\b' + prop + r'\b', str(value), expr)

    return eval(expr, {'implies': implies, 'iff': iff}, {})

def get_propositions(expression):
    return sorted(list(set(re.findall(r'[A-Z]', expression))))

def check_validity(expression):
    props = get_propositions(expression)
    if not props:
        return "Error: No propositional symbols found."

    all_assignments = list(itertools.product([True, False], repeat=len(props)))

    for assignment_tuple in all_assignments:
        assignment = dict(zip(props, assignment_tuple))
        result = evaluate_expression(expression, assignment)
        if not result:
            return False, assignment

    return True, None

# --- Routes ---
@app.route("/", methods=["GET", "POST"])
def index():
    result = None
    expression = ""
    if request.method == "POST":
        expression = request.form.get("expression")
        check = check_validity(expression)
        if isinstance(check, tuple):
            valid, counter = check
            if valid:
                result = f"✅ '{expression}' is a TAUTOLOGY"
            else:
                result = f"❌ '{expression}' is NOT a tautology. Counterexample: {counter}"
        else:
            result = f"⚠️ {check}"
    return render_template("index.html", result=result, expression=expression)

if __name__ == "__main__":
    app.run(debug=True)
