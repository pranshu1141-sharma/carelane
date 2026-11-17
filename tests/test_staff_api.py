from fastapi.testclient import TestClient
from healthcare_ml import patient_api as service
from healthcare_ml.staff import StaffStore


def test_staff_routes_enforce_roles_and_logout(tmp_path, monkeypatch):
    monkeypatch.setattr(service, 'DB_PATH', tmp_path / 'app.db')
    service.init_db()
    store = StaffStore(tmp_path / 'staff.db')
    monkeypatch.setattr(service, 'staff_store', lambda: store)
    store.create_user('admin@test', 'a-long-demo-password', 'admin')
    store.create_user('desk@test', 'a-long-demo-password', 'reception', 'Cedar Care Clinic')
    client = TestClient(service.app)
    def login(email):
        response = client.post('/api/staff/login', json={'email': email, 'password': 'a-long-demo-password'})
        assert response.status_code == 200
        return {'Authorization': 'Bearer ' + response.json()['token']}
    admin, desk = login('admin@test'), login('desk@test')
    assert client.get('/api/admin/overview', headers=admin).status_code == 200
    assert client.get('/api/admin/overview', headers=desk).status_code == 403
    payload = {'email': 'newdesk@test', 'password': 'another-long-password', 'role': 'reception', 'hospital_id': 'Cedar Care Clinic'}
    assert client.post('/api/admin/users', headers=desk, json=payload).status_code == 403
    assert client.post('/api/admin/users', headers=admin, json=payload).status_code == 201
    assert client.post('/api/admin/users', headers=admin, json=payload).status_code == 409
    users = client.get('/api/admin/users', headers=admin).json()['users']
    assert len(users) == 3
    assert all('password_hash' not in user for user in users)
    new_token = store.login('newdesk@test', 'another-long-password')
    assert client.post('/api/admin/users/status', headers=admin, json={'email': 'newdesk@test', 'active': False}).status_code == 200
    assert client.get('/api/staff/me', headers={'Authorization': 'Bearer ' + new_token}).status_code == 401
    assert client.post('/api/admin/users/status', headers=admin, json={'email': 'admin@test', 'active': False}).status_code == 409
    assert client.get('/api/staff/appointments', headers=desk).json()['appointments'] == []
    consumer = {'Authorization': 'Bearer ' + client.post('/api/session').json()['token']}
    assert client.get('/api/staff/appointments', headers=consumer).status_code == 401
    assert client.post('/api/staff/logout', headers=desk).status_code == 200
    assert client.get('/api/staff/me', headers=desk).status_code == 401


def test_reception_cannot_access_other_hospital_visits(tmp_path, monkeypatch):
    monkeypatch.setattr(service, 'DB_PATH', tmp_path / 'app.db')
    service.init_db()
    store = StaffStore(tmp_path / 'staff.db')
    monkeypatch.setattr(service, 'staff_store', lambda: store)
    store.create_user('desk@test', 'a-long-demo-password', 'reception', 'Cedar Care Clinic')
    client = TestClient(service.app)
    desk = {'Authorization': 'Bearer ' + store.login('desk@test', 'a-long-demo-password')}
    consumer = {'Authorization': 'Bearer ' + client.post('/api/session').json()['token']}
    ids = []
    target = client.get('/api/providers/d1/slots').json()['slots'][0]['value']
    blocked = {'provider_id': 'd1', 'slot': target, 'blocked': True}
    assert client.post('/api/staff/schedule', headers=consumer, json=blocked).status_code == 401
    assert client.post('/api/staff/schedule', headers=desk, json={**blocked, 'provider_id': 'd3'}).status_code == 404
    assert client.post('/api/staff/schedule', headers=desk, json=blocked).status_code == 200
    assert not next(x for x in client.get('/api/providers/d1/slots').json()['slots'] if x['value'] == target)['available']
    assert client.post('/api/appointments', headers=consumer, json={'provider_id': 'd1', 'slot': target, 'request_id': 'blocked-slot'}).status_code == 409
    assert client.post('/api/staff/schedule', headers=desk, json={**blocked, 'blocked': False}).status_code == 200
    for provider in ['d1', 'd3']:
        slot = client.get(f'/api/providers/{provider}/slots').json()['slots'][0]['value']
        result = client.post('/api/appointments', headers=consumer, json={
            'provider_id': provider, 'slot': slot, 'request_id': 'request-' + provider})
        assert result.status_code == 201
        ids.append(result.json()['id'])
    listed = client.get('/api/staff/appointments', headers=desk).json()['appointments']
    assert [row['id'] for row in listed] == ids[:1]
    def action(uid, name, headers=desk):
        return client.post(f'/api/staff/appointments/{uid}/action', headers=headers, json={'action': name})
    assert action(ids[1], 'check_in').status_code == 404
    assert action(ids[0], 'check_in', consumer).status_code == 401
    assert action(ids[0], 'complete').status_code == 409
    assert action(ids[0], 'check_in').json()['status'] == 'checked_in'
    assert action(ids[0], 'call').json()['status'] == 'ready'
    assert action(ids[0], 'complete').json()['status'] == 'completed'
    assert action(ids[0], 'call').status_code == 409
    with service.connect() as db:
        events = db.execute('SELECT action FROM staff_audit ORDER BY id').fetchall()
        assert [row['action'] for row in events] == ['check_in', 'call', 'complete']
