import os
import uuid
from flask import Flask, render_template, request
from main import reset_states, validate_regex, add_concat, infix_to_postfix, thompson, nfa_to_dfa, minimize_dfa, draw_nfa, draw_dfa

app = Flask(__name__, static_folder="static", template_folder="templates")
OUTPUT_DIR = os.path.join(app.static_folder, "outputs")
os.makedirs(OUTPUT_DIR, exist_ok=True)


def make_output_path(prefix):
    key = uuid.uuid4().hex
    return os.path.join(OUTPUT_DIR, f"{prefix}-{key}")


@app.route("/", methods=["GET", "POST"])
def index():
    result = None
    error = None
    form = {
        "regex": "",
        "choice": "4"
    }

    if request.method == "POST":
        form["regex"] = request.form.get("regex", "").strip()
        form["choice"] = request.form.get("choice", "4")

        reset_states()
        valid, message = validate_regex(form["regex"])

        if not valid:
            error = message
        else:
            shown = []
            regex_with_concat = add_concat(form["regex"])
            postfix = infix_to_postfix(regex_with_concat)
            nfa = thompson(postfix)

            if form["choice"] in ["1", "4"]:
                nfa_path = make_output_path("nfa")
                draw_nfa(nfa, nfa_path)
                shown.append({"label": "NFA", "filename": os.path.basename(nfa_path) + ".png"})

            if form["choice"] in ["2", "4"]:
                dfa_trans, accept_states = nfa_to_dfa(nfa)
                dfa_path = make_output_path("dfa")
                draw_dfa(dfa_trans, accept_states, dfa_path)
                shown.append({"label": "DFA", "filename": os.path.basename(dfa_path) + ".png"})

            if form["choice"] in ["3", "4"]:
                dfa_trans, accept_states = nfa_to_dfa(nfa)
                min_trans, min_accept = minimize_dfa(dfa_trans, accept_states)
                min_path = make_output_path("minimized-dfa")
                draw_dfa(min_trans, min_accept, min_path)
                shown.append({"label": "Minimized DFA", "filename": os.path.basename(min_path) + ".png"})

            result = {
                "regex": form["regex"],
                "concat": regex_with_concat,
                "postfix": postfix,
                "images": shown,
                "choice": form["choice"]
            }

    return render_template("index.html", form=form, error=error, result=result)


if __name__ == "__main__":
    app.run(debug=True)
