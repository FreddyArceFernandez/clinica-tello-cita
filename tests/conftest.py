from datetime import time

import pytest

from app import create_app
from app.extensions import db
from app.models import Doctor, Paciente
from config import TestingConfig


@pytest.fixture()
def app():
    app = create_app(TestingConfig)
    with app.app_context():
        db.create_all()
        yield app
        db.session.remove()
        db.drop_all()


@pytest.fixture()
def client(app):
    return app.test_client()


@pytest.fixture()
def doctor(app):
    d = Doctor(nombre="Dra. Pérez", hora_inicio=time(8, 0), hora_fin=time(17, 0))
    db.session.add(d)
    db.session.commit()
    return d


@pytest.fixture()
def paciente(app):
    p = Paciente(nombre="Juan Gómez", documento="1234567")
    db.session.add(p)
    db.session.commit()
    return p
