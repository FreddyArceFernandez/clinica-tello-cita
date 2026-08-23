def test_agendar_cita_endpoint(client, doctor, paciente):
    resp = client.post("/api/citas", json={
        "doctor_id": doctor.id,
        "paciente_id": paciente.id,
        "fecha": "2026-09-01",
        "hora_inicio": "09:00",
        "hora_fin": "09:30",
        "creado_por": "recepcion1",
    })
    assert resp.status_code == 201
    body = resp.get_json()
    assert body["estado"] == "confirmada"


def test_agendar_cita_endpoint_rechaza_cruce(client, doctor, paciente):
    client.post("/api/citas", json={
        "doctor_id": doctor.id, "paciente_id": paciente.id, "fecha": "2026-09-01",
        "hora_inicio": "09:00", "hora_fin": "09:30", "creado_por": "recepcion1",
    })
    resp = client.post("/api/citas", json={
        "doctor_id": doctor.id, "paciente_id": paciente.id, "fecha": "2026-09-01",
        "hora_inicio": "09:15", "hora_fin": "09:45", "creado_por": "recepcion2",
    })
    assert resp.status_code == 409
    assert "error" in resp.get_json()


def test_disponibilidad_endpoint(client, doctor, paciente):
    client.post("/api/citas", json={
        "doctor_id": doctor.id, "paciente_id": paciente.id, "fecha": "2026-09-01",
        "hora_inicio": "09:00", "hora_fin": "09:30", "creado_por": "recepcion1",
    })
    resp = client.get(f"/api/citas/disponibilidad/{doctor.id}?fecha=2026-09-01")
    assert resp.status_code == 200
    data = resp.get_json()
    assert len(data["ocupados"]) == 1


def test_disponibilidad_endpoint_doctor_inexistente(client):
    resp = client.get("/api/citas/disponibilidad/999?fecha=2026-09-01")
    assert resp.status_code == 404


def test_cancelar_cita_endpoint(client, doctor, paciente):
    creada = client.post("/api/citas", json={
        "doctor_id": doctor.id, "paciente_id": paciente.id, "fecha": "2026-09-01",
        "hora_inicio": "09:00", "hora_fin": "09:30", "creado_por": "recepcion1",
    }).get_json()

    resp = client.post(f"/api/citas/{creada['id']}/cancelar")
    assert resp.status_code == 200
    assert resp.get_json()["estado"] == "cancelada"


def test_reprogramar_cita_endpoint(client, doctor, paciente):
    creada = client.post("/api/citas", json={
        "doctor_id": doctor.id, "paciente_id": paciente.id, "fecha": "2026-09-01",
        "hora_inicio": "09:00", "hora_fin": "09:30", "creado_por": "recepcion1",
    }).get_json()

    resp = client.post(f"/api/citas/{creada['id']}/reprogramar", json={
        "fecha": "2026-09-02", "hora_inicio": "10:00", "hora_fin": "10:30",
    })
    assert resp.status_code == 200
    body = resp.get_json()
    assert body["estado"] == "reprogramada"
    assert body["fecha"] == "2026-09-02"


def test_reprogramar_cita_cancelada_falla(client, doctor, paciente):
    creada = client.post("/api/citas", json={
        "doctor_id": doctor.id, "paciente_id": paciente.id, "fecha": "2026-09-01",
        "hora_inicio": "09:00", "hora_fin": "09:30", "creado_por": "recepcion1",
    }).get_json()
    client.post(f"/api/citas/{creada['id']}/cancelar")

    resp = client.post(f"/api/citas/{creada['id']}/reprogramar", json={
        "fecha": "2026-09-02", "hora_inicio": "10:00", "hora_fin": "10:30",
    })
    assert resp.status_code == 409
