from extensions import db

class Autor(db.Model):
    __tablename__ = "autori"
    id = db.Column(db.Integer, primary_key=True)
    ime = db.Column(db.String(30), nullable=False)
    prezime = db.Column(db.String(30), nullable=False)
    email = db.Column(db.String(100), nullable=False)


    knjige = db.relationship("Knjiga", backref="autor", lazy=True)

    def to_dict(self):
        return {
            "id": self.id,
            "ime": self.ime,
            "prezime": self.prezime,
            "email": self.email
        }

class Knjiga(db.Model):
    __tablename__ = "knjige"
    id = db.Column(db.Integer, primary_key=True)
    naslov = db.Column(db.String(200), nullable=False)
    godina_izdanja = db.Column(db.Integer, nullable=True)
    broj_stranica = db.Column(db.Integer, nullable=True)


    autor_id = db.Column(db.Integer, db.ForeignKey("autori.id"), nullable=True)

    def to_dict(self):
        return {
            "id": self.id,
            "naslov": self.naslov,
            "godina_izdanja": self.godina_izdanja,
            "broj_stranica": self.broj_stranica,
            "autor_id": self.autor_id,
            "autor_ime_prezime": f"{self.autor.ime} {self.autor.prezime}" if self.autor else ""
        }

class Clan(db.Model):
    __tablename__ = "clanovi"
    id = db.Column(db.Integer, primary_key=True)
    ime = db.Column(db.String(30), nullable=False)
    prezime = db.Column(db.String(30), nullable=False)
    email = db.Column(db.String(100), nullable=False)
    broj_clana = db.Column(db.String(20), nullable=False)

    # relacija: clan ima vise posudbi
    posudbe = db.relationship("Posudba", backref="clan", lazy=True)

    def to_dict(self):
        return {
            "id": self.id,
            "ime": self.ime,
            "prezime": self.prezime,
            "email": self.email,
            "broj_clana": self.broj_clana
        }

class Posudba(db.Model):
    __tablename__ = "posudbe"
    id = db.Column(db.Integer, primary_key=True)
    datum_posudbe = db.Column(db.String(20), nullable=False)
    datum_povrata = db.Column(db.String(20), nullable=True)


    clan_id = db.Column(db.Integer, db.ForeignKey("clanovi.id"), nullable=True)
    knjiga_id = db.Column(db.Integer, db.ForeignKey("knjige.id"), nullable=True)


    knjiga = db.relationship("Knjiga", backref="posudbe", lazy=True)
    def to_dict(self):
        return {
            "id": self.id,
            "datum_posudbe": self.datum_posudbe,
            "datum_povrata": self.datum_povrata,
            "clan_id": self.clan_id,
            "clan_ime_prezime": f"{self.clan.ime} {self.clan.prezime}" if self.clan else "",
            "knjiga_id": self.knjiga_id,
            "knjiga_naslov": self.knjiga.naslov if self.knjiga else ""
        }