from flask import Flask, render_template, request, jsonify, send_file, session, url_for, redirect
from models import db, CDR_TT, CDR_Operator, CDR_Diff, User
import os
import pandas as pd
from io import BytesIO
from fpdf import FPDF
from fpdf.enums import XPos, YPos
from datetime import datetime
from collections import Counter
from dotenv import load_dotenv

import os

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

app = Flask(
    __name__,
    template_folder=os.path.join(BASE_DIR, 'templates'),
    static_folder=os.path.join(BASE_DIR, 'static')
)
load_dotenv()
def transform_cdr_format(df_raw):
    # Renommer les colonnes
    df = df_raw.rename(columns={
        "SERVED_MSISDN": "caller_number",
        "OTHER_MSISDN": "called_number",
        "EVENT_START_TIME": "start_time",
        "EVENT_END_TIME": "end_time",
        "ORIGINAL_DUR": "pulse_count",
        "IN_TG_ID_KEY": "trunk_group_in",
        "OUT_TG_ID_KEY": "trunk_group_out"
    })

    # Extraire les dates et heures séparément
    df["date_answer"] = pd.to_datetime(df["start_time"]).dt.strftime('%Y%m%d')
    df["time_answer"] = pd.to_datetime(df["start_time"]).dt.strftime('%H:%M:%S')
    df["date_end"] = pd.to_datetime(df["end_time"]).dt.strftime('%Y%m%d')
    df["time_end"] = pd.to_datetime(df["end_time"]).dt.strftime('%H:%M:%S')

    # Ajouter les colonnes manquantes avec valeurs vides ou par défaut
    df["local_switch_name"] = ""
    df["calling_number_prefix"] = ""
    df["centrex_group_number"] = ""
    df["caller_ctx_number"] = ""
    df["called_ctx_number"] = ""
    df["connected_number"] = ""

    # Réorganiser les colonnes 
    return df[[
        'local_switch_name', 'caller_number', 'called_number', 'calling_number_prefix',
        'date_answer', 'time_answer', 'date_end', 'time_end',
        'centrex_group_number', 'caller_ctx_number', 'called_ctx_number',
        'trunk_group_in', 'trunk_group_out', 'pulse_count', 'connected_number'
    ]]
# Config base de données
app.config['SQLALCHEMY_DATABASE_URI'] = os.getenv('SQLALCHEMY_DATABASE_URI')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db.init_app(app)

app.secret_key = os.getenv('SECRET_KEY')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        user = User.query.filter_by(username=username).first()
        if user and user.password_hash == password:
            session['username'] = username
            return redirect(url_for('index'))
        else:
            return render_template('login.html', error="Nom d'utilisateur ou mot de passe incorrect.")
    return render_template('login.html')

with app.app_context():
    db.create_all()

pdf_buffer = BytesIO()

@app.route('/')
def index():
    if 'username' not in session:
        return redirect(url_for('login'))
    return render_template('index.html', username=session['username'])

@app.route('/upload', methods=['POST'])


def upload():
    global pdf_buffer
    try:
        with db.session.begin():
            db.session.query(CDR_TT).delete()
            db.session.query(CDR_Operator).delete()
    except Exception as e:
        db.session.rollback()
        return f"Erreur lors de la suppression des anciennes données : {str(e)}", 500

    start_date_input = request.form.get('start_date')
    end_date_input = request.form.get('end_date')

    try:
        start_date = datetime.strptime(start_date_input, "%Y-%m-%d").strftime("%Y%m%d")
        end_date = datetime.strptime(end_date_input, "%Y-%m-%d").strftime("%Y%m%d")
    except Exception as e:
        return f"Erreur de format de date : {str(e)}", 400

    cdr_tt_file = request.files['cdr_tt']
    cdr_operator_file = request.files['cdr_operator']

    if not cdr_tt_file or not cdr_operator_file:
        return "Les deux fichiers sont requis", 400
    # Vérifie les extensions de fichier
    if not (cdr_tt_file.filename.endswith(('.xls', '.xlsx')) and cdr_operator_file.filename.endswith(('.xls', '.xlsx'))):
        return "Il faut que les fichiers soient au format Excel (.xls ou .xlsx)", 400
    
    try:
        df_tt = pd.read_excel(cdr_tt_file)
        df_op = pd.read_excel(cdr_operator_file)
        # Transformation si besoin
        if "SERVED_MSISDN" in df_tt.columns:
            df_tt = transform_cdr_format(df_tt)
        if "SERVED_MSISDN" in df_op.columns:
            df_op = transform_cdr_format(df_op)

        for _, row in df_tt.iterrows():
            record = CDR_TT(
                local_switch_name=row['local_switch_name'],
                caller_number=row['caller_number'],
                called_number=row['called_number'],
                calling_number_prefix=row['calling_number_prefix'],
                date_answer=row['date_answer'],
                time_answer=row['time_answer'],
                date_end=row['date_end'],
                time_end=row['time_end'],
                centrex_group_number=row['centrex_group_number'],
                caller_ctx_number=row['caller_ctx_number'],
                called_ctx_number=row['called_ctx_number'],
                trunk_group_in=row['trunk_group_in'],
                trunk_group_out=row['trunk_group_out'],
                pulse_count=row['pulse_count'],
                connected_number=row['connected_number']
            )

            db.session.add(record)

        for _, row in df_op.iterrows():
            record = CDR_Operator(
            local_switch_name=row['local_switch_name'],
            caller_number=row['caller_number'],
            called_number=row['called_number'],
            calling_number_prefix=row['calling_number_prefix'],
            date_answer=row['date_answer'],
            time_answer=row['time_answer'],
            date_end=row['date_end'],
            time_end=row['time_end'],
            centrex_group_number=row['centrex_group_number'],
            caller_ctx_number=row['caller_ctx_number'],
            called_ctx_number=row['called_ctx_number'],
            trunk_group_in=row['trunk_group_in'],
            trunk_group_out=row['trunk_group_out'],
            pulse_count=row['pulse_count'],
            connected_number=row['connected_number']
        )

            db.session.add(record)

        db.session.commit()

        result = compare_cdrs(start_date, end_date)

        pdf = FPDF()
        pdf.add_page()
        pdf.image(os.path.join(BASE_DIR, 'static', 'images', 'logo.png'), x=10, y=8, w=30)
        pdf.set_font("helvetica", style="B", size=14)
        pdf.set_text_color(0, 102, 204)
        pdf.cell(0, 10, text="Tunisie Télécom - Rapport de Réconciliation CDR", ln=True, align='C')
        pdf.ln(10)
        pdf.set_text_color(0, 0, 0)
        pdf.set_font("Helvetica", size=10)
        pdf.cell(0, 10, f"Date de génération du rapport: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}", ln=True)
        pdf.set_draw_color(0, 102, 204)
        pdf.set_fill_color(230, 240, 255)
        pdf.set_font("helvetica", style="B", size=12)
        pdf.cell(0, 10, "Résumé des résultats", new_x=XPos.LMARGIN, new_y=YPos.NEXT, fill=True)
        pdf.set_font("helvetica", size=10)
        pdf.set_text_color(0, 0, 0)

        for key, value in result.items():
            if key != "cdrs_differents" and key!="cdrs_seuls_tt" and key!="cdrs_seuls_op":
                pdf.cell(0, 8, f"{key.replace('_', ' ').capitalize()} : {value}", new_x=XPos.LMARGIN, new_y=YPos.NEXT)

        pdf.ln(5)
        pdf.set_font("helvetica", style="B", size=12)
        pdf.set_fill_color(255, 230, 230)
        pdf.cell(0, 10, "Détails des différences détectées", new_x=XPos.LMARGIN, new_y=YPos.NEXT, fill=True)
        pdf.set_font("helvetica", size=10)

        diffs = CDR_Diff.query.all()
        previous_key = None

        for diff in diffs:
            key = f"{diff.caller_number}->{diff.called_number} ({diff.date_answer} {diff.time_answer})"
            if key != previous_key:
                pdf.set_font("helvetica", style="B", size=10)
                pdf.cell(0, 8, f"CDR: {key}", new_x=XPos.LMARGIN, new_y=YPos.NEXT)
                previous_key = key

            tt_val = str(diff.valeur_tt)[:80] + ("..." if len(str(diff.valeur_tt)) > 80 else "")
            op_val = str(diff.valeur_op)[:80] + ("..." if len(str(diff.valeur_op)) > 80 else "")

            pdf.set_font("helvetica", size=10)
            pdf.multi_cell(0, 6, f"- {diff.champ}:\n   TT: {tt_val}\n   OP: {op_val}")
            pdf.ln(2)
        # Section : CDR de TT seulement
        pdf.set_font("helvetica", style="B", size=12)
        pdf.set_fill_color(230, 255, 230)
        pdf.cell(0, 10, "CDR de TT seulement", new_x=XPos.LMARGIN, new_y=YPos.NEXT, fill=True)
        pdf.set_font("helvetica", size=10)

        for cdr in result.get("cdrs_seuls_tt", []):
            pdf.multi_cell(0, 8, 
                f"- caller_number: {cdr['caller_number']}\n"
                f"  called_number: {cdr['called_number']}\n"
                f"  date_answer: {cdr['date_answer']}\n"
                f"  time_answer: {cdr['time_answer']}\n"
                f"  local_switch_name: {cdr.get('local_switch_name', 'N/A')}\n"
                f"  calling_number_prefix: {cdr.get('calling_number_prefix', 'N/A')}\n"
                f"  date_end: {cdr.get('date_end', 'N/A')}\n"
                f"  time_end: {cdr.get('time_end', 'N/A')}\n"
                f"  centrex_group_number: {cdr.get('centrex_group_number', 'N/A')}\n"
                f"  caller_ctx_number: {cdr.get('caller_ctx_number', 'N/A')}\n"
                f"  called_ctx_number: {cdr.get('called_ctx_number', 'N/A')}\n"
                f"  trunk_group_in: {cdr.get('trunk_group_in', 'N/A')}\n"
                f"  trunk_group_out: {cdr.get('trunk_group_out', 'N/A')}\n"
                f"  pulse_count: {cdr.get('pulse_count', 'N/A')}\n"
                f"  connected_number: {cdr.get('connected_number', 'N/A')}"
            )
            pdf.ln(3)

        pdf.ln(5)

        # Section : CDR de l'opérateur seulement
        pdf.set_font("helvetica", style="B", size=12)
        pdf.set_fill_color(255, 255, 200)
        pdf.cell(0, 10, "CDR de l'opérateur seulement", new_x=XPos.LMARGIN, new_y=YPos.NEXT, fill=True)
        pdf.set_font("helvetica", size=10)

        for cdr in result.get("cdrs_seuls_op", []):
            pdf.multi_cell(0, 8, 
                f"- caller_number: {cdr['caller_number']}\n"
                f"  called_number: {cdr['called_number']}\n"
                f"  date_answer: {cdr['date_answer']}\n"
                f"  time_answer: {cdr['time_answer']}\n"
                f"  local_switch_name: {cdr.get('local_switch_name', 'N/A')}\n"
                f"  calling_number_prefix: {cdr.get('calling_number_prefix', 'N/A')}\n"
                f"  date_end: {cdr.get('date_end', 'N/A')}\n"
                f"  time_end: {cdr.get('time_end', 'N/A')}\n"
                f"  centrex_group_number: {cdr.get('centrex_group_number', 'N/A')}\n"
                f"  caller_ctx_number: {cdr.get('caller_ctx_number', 'N/A')}\n"
                f"  called_ctx_number: {cdr.get('called_ctx_number', 'N/A')}\n"
                f"  trunk_group_in: {cdr.get('trunk_group_in', 'N/A')}\n"
                f"  trunk_group_out: {cdr.get('trunk_group_out', 'N/A')}\n"
                f"  pulse_count: {cdr.get('pulse_count', 'N/A')}\n"
                f"  connected_number: {cdr.get('connected_number', 'N/A')}"
            )
            pdf.ln(3)

            

        username = session.get('username', 'Utilisateur inconnu')
        pdf.ln(10)
        pdf.set_font("helvetica", style="I", size=10)
        pdf.cell(0, 10, text=f"Responsable : {username}", align='R', new_x=XPos.LMARGIN, new_y=YPos.NEXT)

        pdf_buffer = BytesIO()
        pdf.output(pdf_buffer)
        pdf_buffer.seek(0)
        field_difference_counts = Counter()
        diffs = CDR_Diff.query.all()
        for diff in diffs:
            field_difference_counts[diff.champ] += 1
        return jsonify({
            "message": "Fichiers insérés et comparés",
            "data": result,
            "pdf_url": "/download_report",
            "field_difference_counts": dict(field_difference_counts)
        })

    except Exception as e:
        return f"Erreur lors de l’insertion/comparaison : {str(e)}", 500

@app.route('/compare')
def compare_cdrs(start_date=None, end_date=None):
    db.session.query(CDR_Diff).delete()
    db.session.commit()
    cdrs_tt = CDR_TT.query.filter(
        CDR_TT.date_answer >= str(start_date),
        CDR_TT.date_answer <= str(end_date)
    ).all()

    cdrs_op = CDR_Operator.query.filter(
        CDR_Operator.date_answer >= str(start_date),
        CDR_Operator.date_answer <= str(end_date)
    ).all()

    op_dict = {
        (cdr.caller_number, cdr.called_number, cdr.date_answer, cdr.time_answer): cdr for cdr in cdrs_op
    }

    communs, differents, seuls_tt = [], [], []

    for cdr_tt in cdrs_tt:
        key = (cdr_tt.caller_number, cdr_tt.called_number, cdr_tt.date_answer, cdr_tt.time_answer)
        cdr_op = op_dict.get(key)

        if cdr_op is None:
            seuls_tt.append(cdr_tt)
        else:
            diffs = {}
            for attr in ['local_switch_name', 'caller_number', 'called_number', 'calling_number_prefix',
                         'date_answer', 'time_answer', 'date_end', 'time_end',
                         'centrex_group_number', 'caller_ctx_number', 'called_ctx_number',
                         'trunk_group_in', 'trunk_group_out', 'pulse_count', 'connected_number']:
                val_tt = getattr(cdr_tt, attr)
                val_op = getattr(cdr_op, attr)
                if val_tt != val_op:
                    diffs[attr] = (val_tt, val_op)

            if diffs:
                differents.append({
                    "caller_number": cdr_tt.caller_number,
                    "called_number": cdr_tt.called_number,
                    "date_answer": cdr_tt.date_answer,
                    "time_answer": cdr_tt.time_answer,
                    "differences": diffs
                })
                for champ, valeurs in diffs.items():
                    db.session.add(CDR_Diff(
                        caller_number=cdr_tt.caller_number,
                        called_number=cdr_tt.called_number,
                        date_answer=cdr_tt.date_answer,
                        time_answer=cdr_tt.time_answer,
                        champ=champ,
                        valeur_tt=valeurs[0],
                        valeur_op=valeurs[1]
                    ))
            else:
                communs.append(cdr_tt)

            del op_dict[key]

    seuls_op = list(op_dict.values())
    db.session.commit()
    # Convertir les objets SQLAlchemy en dictionnaires simples
    cdrs_seuls_tt_dicts = [
        {
            "caller_number": cdr.caller_number,
            "called_number": cdr.called_number,
            "date_answer": cdr.date_answer,
            "time_answer": cdr.time_answer,
            "local_switch_name":cdr.local_switch_name,
            "calling_number_prefix":cdr.calling_number_prefix,
            "date_end":cdr.date_end,
            "time_end":cdr.time_end,
            "centrex_group_number":cdr.centrex_group_number,
            "caller_ctx_number":cdr.caller_ctx_number,
            "called_ctx_number":cdr.called_ctx_number,
            "trunk_group_in":cdr.trunk_group_in,
            "trunk_group_out":cdr.trunk_group_out,
            "pulse_count":cdr.pulse_count,
            "connected_number":cdr.connected_number
        }
        for cdr in seuls_tt
    ]

    cdrs_seuls_op_dicts = [
        {
            "caller_number": cdr.caller_number,
            "called_number": cdr.called_number,
            "date_answer": cdr.date_answer,
            "time_answer": cdr.time_answer,
            "local_switch_name":cdr.local_switch_name,
            "calling_number_prefix":cdr.calling_number_prefix,
            "date_end":cdr.date_end,
            "time_end":cdr.time_end,
            "centrex_group_number":cdr.centrex_group_number,
            "caller_ctx_number":cdr.caller_ctx_number,
            "called_ctx_number":cdr.called_ctx_number,
            "trunk_group_in":cdr.trunk_group_in,
            "trunk_group_out":cdr.trunk_group_out,
            "pulse_count":cdr.pulse_count,
            "connected_number":cdr.connected_number
        }
        for cdr in seuls_op
    ]

    
    return {
        "nb_communs": len(communs),
        "nb_differents": len(differents),
        "nb_seuls_tt": len(seuls_tt),
        "nb_seuls_op": len(seuls_op),
        "cdrs_differents": differents[:5],
        "cdrs_seuls_tt": cdrs_seuls_tt_dicts,
        "cdrs_seuls_op": cdrs_seuls_op_dicts
    }

@app.route('/download_report')
def download_pdf():
    global pdf_buffer
    pdf_buffer.seek(0)
    return send_file(pdf_buffer, as_attachment=True, download_name='rapport_cdr.pdf', mimetype='application/pdf')

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))

if __name__ == '__main__':
    app.run(debug=False)












