from flask import Flask, jsonify, request
from extensions import db, migrate
from models import Autor, Knjiga, Clan, Posudba
from flask_cors import CORS
from sqlalchemy import or_

app = Flask(__name__)
CORS(app)

app.config["SQLALCHEMY_DATABASE_URI"] = "mysql+pymysql://root:@localhost/aup"
db.init_app(app)
migrate.init_app(app, db)

# root ruta
@app.route('/')
def index():
    return "početna"



@app.route('/novi_autor/<ime>/<prezime>/<email>')
def novi_autor(ime, prezime, email):
    autor = Autor(ime=ime, prezime=prezime, email=email)
    db.session.add(autor)
    db.session.commit()
    return "dodano"

@app.route('/autori_svi')
def autori_svi():
    autori = Autor.query.all()
    return jsonify([a.to_dict() for a in autori])

@app.route('/nova_knjiga/<naslov>/<autor_id>')
def nova_knjiga(naslov, autor_id):
    knjiga = Knjiga(naslov=naslov, autor_id=autor_id)
    db.session.add(knjiga)
    db.session.commit()
    return "dodano"

@app.route('/knjige_sve')
def knjige_sve():
    knjige = Knjiga.query.all()
    return jsonify([k.to_dict() for k in knjige])

@app.route('/novi_clan/<ime>/<prezime>/<email>/<broj_clana>')
def novi_clan(ime, prezime, email, broj_clana):
    clan = Clan(ime=ime, prezime=prezime, email=email, broj_clana=broj_clana)
    db.session.add(clan)
    db.session.commit()
    return "Dodan član."

@app.route('/clanovi_svi')
def clanovi_svi():
    clanovi = Clan.query.all()
    return jsonify([c.to_dict() for c in clanovi])

@app.route('/nova_posudba/<clan_id>/<knjiga_id>')
def nova_posudba(clan_id, knjiga_id):
    from datetime import datetime
    posudba = Posudba(
        datum_posudbe=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        clan_id=clan_id,
        knjiga_id=knjiga_id
    )
    db.session.add(posudba)
    db.session.commit()
    return "Dodana posudba."

@app.route('/posudbe_sve')
def posudbe_sve():
    posudbe = Posudba.query.all()
    return jsonify([p.to_dict() for p in posudbe])


@app.route('/autori', methods=['GET'])
def autori():
    q = request.args.get('q', '', type=str)
    upit = Autor.query

    if q:
        pojam = f"%{q}%"
        upit = upit.filter(or_(
            Autor.ime.ilike(pojam),
            Autor.prezime.ilike(pojam),
            Autor.email.ilike(pojam)
        ))

    autori = upit.all()
    return [autor.to_dict() for autor in autori]

@app.route('/autori-dropdown', methods=['GET'])
def autori_dropdown():
    autori = Autor.query.all()
    return [{
        "title": autor.ime + " " + autor.prezime,
        "value": autor.id
    } for autor in autori]

@app.route('/autori/<id>', methods=['GET'])
def autor(id):
    autor = Autor.query.filter_by(id=id).first()
    return autor.to_dict()

@app.route('/autori', methods=['POST'])
def novi_autor_crud():
    data = request.get_json()
    autor = Autor(
        ime=data.get('ime'),
        prezime=data.get('prezime'),
        email=data.get('email')
    )
    db.session.add(autor)
    db.session.commit()
    return "Uspješno dodano."

@app.route('/autori/<id>', methods=['DELETE'])
def izbrisi_autora(id):
    autor = Autor.query.filter_by(id=id).first()
    db.session.delete(autor)
    db.session.commit()
    return "Izbrisano"

@app.route('/autori/<id>', methods=['PUT'])
def uredi_autora(id):
    autor = Autor.query.filter_by(id=id).first()
    data = request.get_json()
    autor.ime = data.get('ime')
    autor.prezime = data.get('prezime')
    autor.email = data.get('email')
    db.session.commit()
    return "Napravljene promjene"

# ==================== CRUD RUTE ZA KNJIGE (kao za kolegije) ====================

@app.route('/knjige', methods=['GET'])
def knjige():
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 5, type=int)
    q = request.args.get('q', '', type=str)

    upit = Knjiga.query.outerjoin(Autor, Knjiga.autor_id == Autor.id)

    if q:
        pojam = f"%{q}%"
        upit = upit.filter(or_(
            Knjiga.naslov.ilike(pojam),
            Autor.ime.ilike(pojam),
            Autor.prezime.ilike(pojam)
        ))

    upit = upit.order_by(Knjiga.id)
    paginacija = upit.paginate(page=page, per_page=per_page, error_out=False)

    if page > paginacija.pages and paginacija.pages > 0:
        paginacija = upit.paginate(page=paginacija.pages, per_page=per_page, error_out=False)

    return jsonify({
        "items": [knjiga.to_dict() for knjiga in paginacija.items],
        "page": paginacija.page,
        "per_page": paginacija.per_page,
        "total": paginacija.total,
        "pages": paginacija.pages
    })

@app.route('/knjige/<id>', methods=['GET'])
def knjiga(id):
    knjiga = Knjiga.query.filter_by(id=id).first()
    return knjiga.to_dict()

@app.route('/knjige', methods=['POST'])
def nova_knjiga_crud():
    data = request.get_json()
    knjiga = Knjiga(
        naslov=data.get('naslov'),
        godina_izdanja=data.get('godina_izdanja'),
        broj_stranica=data.get('broj_stranica'),
        autor_id=data.get('autor_id')
    )
    db.session.add(knjiga)
    db.session.commit()
    return "Uspješno dodano."

@app.route('/knjige/<id>', methods=['DELETE'])
def izbrisi_knjigu(id):
    knjiga = Knjiga.query.filter_by(id=id).first()
    db.session.delete(knjiga)
    db.session.commit()
    return "Izbrisano"

@app.route('/knjige/<id>', methods=['PUT'])
def uredi_knjigu(id):
    knjiga = Knjiga.query.filter_by(id=id).first()
    data = request.get_json()
    knjiga.naslov = data.get('naslov')
    knjiga.godina_izdanja = data.get('godina_izdanja')
    knjiga.broj_stranica = data.get('broj_stranica')
    knjiga.autor_id = data.get('autor_id')
    db.session.commit()
    return "Napravljene promjene"

# ==================== CRUD RUTE ZA ČLANOVE ====================

@app.route('/clanovi', methods=['GET'])
def clanovi():
    q = request.args.get('q', '', type=str)
    upit = Clan.query

    if q:
        pojam = f"%{q}%"
        upit = upit.filter(or_(
            Clan.ime.ilike(pojam),
            Clan.prezime.ilike(pojam),
            Clan.email.ilike(pojam),
            Clan.broj_clana.ilike(pojam)
        ))

    clanovi = upit.all()
    return [clan.to_dict() for clan in clanovi]

@app.route('/clanovi/<id>', methods=['GET'])
def clan(id):
    clan = Clan.query.filter_by(id=id).first()
    return clan.to_dict()

@app.route('/clanovi', methods=['POST'])
def novi_clan_crud():
    data = request.get_json()
    clan = Clan(
        ime=data.get('ime'),
        prezime=data.get('prezime'),
        email=data.get('email'),
        broj_clana=data.get('broj_clana'),
        telefon=data.get('telefon')
    )
    db.session.add(clan)
    db.session.commit()
    return "Uspješno dodano."

@app.route('/clanovi/<id>', methods=['DELETE'])
def izbrisi_clana(id):
    clan = Clan.query.filter_by(id=id).first()
    db.session.delete(clan)
    db.session.commit()
    return "Izbrisano"

@app.route('/clanovi/<id>', methods=['PUT'])
def uredi_clana(id):
    clan = Clan.query.filter_by(id=id).first()
    data = request.get_json()
    clan.ime = data.get('ime')
    clan.prezime = data.get('prezime')
    clan.email = data.get('email')
    clan.broj_clana = data.get('broj_clana')
    clan.telefon = data.get('telefon')
    db.session.commit()
    return "Napravljene promjene"

# ==================== CRUD RUTE ZA POSUDBE ====================

@app.route('/posudbe', methods=['GET'])
def posudbe():
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 5, type=int)
    q = request.args.get('q', '', type=str)

    upit = Posudba.query.outerjoin(Clan, Posudba.clan_id == Clan.id).outerjoin(Knjiga, Posudba.knjiga_id == Knjiga.id)

    if q:
        pojam = f"%{q}%"
        upit = upit.filter(or_(
            Clan.ime.ilike(pojam),
            Clan.prezime.ilike(pojam),
            Knjiga.naslov.ilike(pojam)
        ))

    upit = upit.order_by(Posudba.id)
    paginacija = upit.paginate(page=page, per_page=per_page, error_out=False)

    if page > paginacija.pages and paginacija.pages > 0:
        paginacija = upit.paginate(page=paginacija.pages, per_page=per_page, error_out=False)

    return jsonify({
        "items": [posudba.to_dict() for posudba in paginacija.items],
        "page": paginacija.page,
        "per_page": paginacija.per_page,
        "total": paginacija.total,
        "pages": paginacija.pages
    })

@app.route('/posudbe/<id>', methods=['GET'])
def posudba(id):
    posudba = Posudba.query.filter_by(id=id).first()
    return posudba.to_dict()

@app.route('/posudbe', methods=['POST'])
def nova_posudba_crud():
    data = request.get_json()
    from datetime import datetime
    posudba = Posudba(
        datum_posudbe=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        clan_id=data.get('clan_id'),
        knjiga_id=data.get('knjiga_id'),
        status=data.get('status', 'aktivno')
    )
    db.session.add(posudba)
    db.session.commit()
    return "Uspješno dodano."

@app.route('/posudbe/<id>', methods=['DELETE'])
def izbrisi_posudbu(id):
    posudba = Posudba.query.filter_by(id=id).first()
    db.session.delete(posudba)
    db.session.commit()
    return "Izbrisano"

@app.route('/posudbe/<id>', methods=['PUT'])
def uredi_posudbu(id):
    posudba = Posudba.query.filter_by(id=id).first()
    data = request.get_json()
    from datetime import datetime
    posudba.datum_povrata = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    posudba.status = data.get('status', 'vraceno')
    db.session.commit()
    return "Napravljene promjene"

app.run(debug=True, port=5005)