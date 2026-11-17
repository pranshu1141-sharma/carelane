import React, { useEffect, useState } from 'react';
import { View, Text, TextInput, Pressable, StyleSheet } from 'react-native';
type User = { email: string; role: string; hospital_id: string | null; active: number };
type Request = (path: string, token: string, body?: unknown) => Promise<any>;
export default function StaffManagement({ token, email: actor, hospitals, request }: { token: string; email: string; hospitals: string[]; request: Request }) {
  const [users, setUsers] = useState<User[]>([]);
  const [email, setEmail] = useState(''); const [password, setPassword] = useState('');
  const [role, setRole] = useState('reception'); const [hospital, setHospital] = useState(hospitals[0] || '');
  const [message, setMessage] = useState(''); const [busy, setBusy] = useState(false);
  const reload = async () => setUsers((await request('/api/admin/users', token)).users);
  useEffect(() => { reload().catch(e => setMessage(e.message)); }, [token]);
  const run = async (fn: () => Promise<void>) => { setBusy(true); setMessage(''); try { await fn(); await reload(); } catch (e) { setMessage(e instanceof Error ? e.message : 'Could not save.'); } finally { setBusy(false); } };
  const button = (label: string, action: () => void) => <Pressable accessibilityRole="button" disabled={busy} style={s.button} onPress={action}><Text style={s.buttonText}>{label}</Text></Pressable>;
  return <View style={s.panel}>
    <Text style={s.title}>Staff accounts</Text><Text>Assign reception access to a hospital, or add a platform administrator.</Text>
    <TextInput style={s.input} accessibilityLabel="New staff email" placeholder="Staff email" autoCapitalize="none" value={email} onChangeText={setEmail} />
    <TextInput style={s.input} accessibilityLabel="New staff password" placeholder="Password · at least 12 characters" secureTextEntry value={password} onChangeText={setPassword} />
    <View style={s.row}>{button(role === 'reception' ? '✓ Reception' : 'Reception', () => setRole('reception'))}{button(role === 'admin' ? '✓ Administrator' : 'Administrator', () => setRole('admin'))}</View>
    {role === 'reception' && <View style={s.row}>{hospitals.map(h => <View key={h}>{button(`${hospital === h ? '✓ ' : ''}${h}`, () => setHospital(h))}</View>)}</View>}
    {button('Create staff account', () => run(async () => { await request('/api/admin/users', token, { email, password, role, hospital_id: role === 'reception' ? hospital : null }); setEmail(''); setPassword(''); setMessage('Staff account created.'); }))}
    {!!message && <Text accessibilityRole="alert">{message}</Text>}
    {users.map(u => <View key={u.email} style={s.user}><Text style={s.name}>{u.email}</Text><Text>{u.role} · {u.hospital_id || 'All hospitals'} · {u.active ? 'Active' : 'Disabled'}</Text>{u.email !== actor && button(u.active ? 'Disable account' : 'Enable account', () => run(async () => { await request('/api/admin/users/status', token, { email: u.email, active: !u.active }); }))}</View>)}
  </View>;
}
const s = StyleSheet.create({ panel: { padding: 24, borderRadius: 20, backgroundColor: 'white', gap: 16 }, title: { fontSize: 24, fontWeight: '700', color: '#193B3A' }, input: { borderWidth: 1, borderColor: '#BACEC4', padding: 14, borderRadius: 12, fontSize: 16 }, row: { flexDirection: 'row', flexWrap: 'wrap', gap: 8 }, button: { padding: 12, borderRadius: 12, backgroundColor: '#247C70' }, buttonText: { color: 'white', fontWeight: '600' }, user: { paddingVertical: 14, borderTopWidth: 1, borderColor: '#DFE9E3', gap: 10 }, name: { fontWeight: '700', fontSize: 16 } });
