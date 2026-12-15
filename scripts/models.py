from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
db = SQLAlchemy()

class CDR_TT(db.Model):
    __tablename__ = 'cdr_tt'
    id = db.Column(db.Integer, primary_key=True)
    local_switch_name = db.Column(db.String(32))
    caller_number = db.Column(db.String(20))
    called_number = db.Column(db.String(20))
    calling_number_prefix = db.Column(db.String(16))
    date_answer = db.Column(db.String(8))
    time_answer = db.Column(db.String(8))
    date_end = db.Column(db.String(8))
    time_end = db.Column(db.String(8))
    centrex_group_number = db.Column(db.String(6))
    caller_ctx_number = db.Column(db.String(10))
    called_ctx_number = db.Column(db.String(10))
    trunk_group_in = db.Column(db.String(16))
    trunk_group_out = db.Column(db.String(16))
    pulse_count = db.Column(db.Integer)
    connected_number = db.Column(db.String(16))

class CDR_Operator(db.Model):
    __tablename__ = 'cdr_operator'
    id = db.Column(db.Integer, primary_key=True)
    local_switch_name = db.Column(db.String(32))
    caller_number = db.Column(db.String(20))
    called_number = db.Column(db.String(20))
    calling_number_prefix = db.Column(db.String(16))
    date_answer = db.Column(db.String(8))
    time_answer = db.Column(db.String(8))
    date_end = db.Column(db.String(8))
    time_end = db.Column(db.String(8))
    centrex_group_number = db.Column(db.String(6))
    caller_ctx_number = db.Column(db.String(10))
    called_ctx_number = db.Column(db.String(10))
    trunk_group_in = db.Column(db.String(16))
    trunk_group_out = db.Column(db.String(16))
    pulse_count = db.Column(db.Integer)
    connected_number = db.Column(db.String(16))
class CDR_Diff(db.Model):
    __tablename__ = 'cdr_diff'
    id = db.Column(db.Integer, primary_key=True)
    caller_number = db.Column(db.String(50))
    called_number = db.Column(db.String(50))
    date_answer = db.Column(db.String(20))
    time_answer = db.Column(db.String(20))
    champ = db.Column(db.String(100))
    valeur_tt = db.Column(db.String(255))
    valeur_op = db.Column(db.String(255))
class User(db.Model):
    __tablename__ = 'users'
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password_hash = db.Column(db.String(128), nullable=False)

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        return check_password_hash(self.password_hash, password)
