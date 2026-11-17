
import React, { useEffect, useState } from 'react';
import AsyncStorage from '@react-native-async-storage/async-storage';
import { View, Text, TextInput, Pressable, ScrollView, StyleSheet, ActivityIndicator } from 'react-native';
import PatientApp from './App';
import Directory from './src/HospitalDirectoryScreen';
import StaffManagement from './src/StaffManagement';
import ScheduleManagement from './src/ScheduleManagement';
import { API_URL, Appointment, configureApiUrl } from './src/api';

type Role = 'consumer' | 'reception' | 'admin';
type Profile = { email: string; role: 'reception' | 'admin'; hospital_id: string | null };
type Overview = { appointments_by_status: Record<string, number>; hospitals: string[]; providers: number };

async function request(path: string, token = '', body?: unknown) {
  const controller = new AbortController();
  const timeout = setTimeout(() => controller.abort(), 15000);
  try {
    const response = await fetch(API_URL + path, {
      method: body === undefined ? 'GET' : 'POST', signal: controller.signal,
      headers: { 'Content-Type': 'application/json', ...(token ? { Authorization: `Bearer ${token}` } : {}) },
      ...(body === undefined ? {} : { body: JSON.stringify(body) }),
    });
    const data = await response.json();
    if (!response.ok) throw new Error(typeof data.detail === 'string' ? data.detail : 'Please check your entries.');
    return data;
  } finally { clearTimeout(timeout); }
}

function Action({ title, onPress, disabled = false }: { title: string; onPress: () => void; disabled?: boolean }) {
  return <Pressable accessibilityRole="button" disabled={disabled} onPress={onPress} style={[s.button, disabled && { opacity: .5 }]}><Text style={s.buttonText}>{title}</Text></Pressable>;
}

export default function Workspace() {
  const [role, setRole] = useState<Role | null>(null);
  const [directory, setDirectory] = useState(false);
  const [serverAddress, setServerAddress] = useState(API_URL);
  const [showConnection, setShowConnection] = useState(false);
  const [staffTab, setStaffTab] = useState<'visits' | 'schedule' | 'accounts'>('visits');
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [token, setToken] = useState('');
  const [profile, setProfile] = useState<Profile | null>(null);
  const [visits, setVisits] = useState<Appointment[]>([]);
  const [overview, setOverview] = useState<Overview | null>(null);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState('');
  const [filter, setFilter] = useState('');
  const [connectionLoaded, setConnectionLoaded] = useState(false);
  useEffect(() => { AsyncStorage.getItem('carelane-server-address').then(value => {
    if (value) { configureApiUrl(value); setServerAddress(API_URL); }
  }).catch(() => setError('Saved connection could not be loaded. Check connection settings.')).finally(() => setConnectionLoaded(true)); }, []);

  async function refresh(accessToken = token, identity = profile) {
    const result = await request('/api/staff/appointments', accessToken);
    setVisits(result.appointments);
    if (identity?.role === 'admin') setOverview(await request('/api/admin/overview', accessToken));
  }
  async function run(action: () => Promise<void>) {
    setBusy(true); setError('');
    try { await action(); } catch (e) { setError(e instanceof Error ? e.message : 'Could not connect. Please retry.'); }
    finally { setBusy(false); }
  }
  async function login() {
    const result = await request('/api/staff/login', '', { email: email.trim(), password });
    if (result.profile.role !== role) {
      await request('/api/staff/logout', result.token, {});
      throw new Error('This account belongs to a different workspace. Choose the matching role.');
    }
    setToken(result.token); setProfile(result.profile); setPassword('');
    await refresh(result.token, result.profile);
  }
  async function logout() {
    try { await request('/api/staff/logout', token, {}); }
    finally { setToken(''); setProfile(null); setVisits([]); setOverview(null); setRole(null); setStaffTab('visits'); }
  }
  if (!connectionLoaded) return <View style={[s.page, { justifyContent: 'center' }]}><ActivityIndicator accessibilityLabel="Loading Carelane" color="#247C70" /></View>;
  if (directory) return <Directory onBack={() => setDirectory(false)} />;
  if (role === 'consumer') return <View style={{ flex: 1 }}><View style={[s.consumerBar, s.row]}><Action title="Switch workspace" onPress={() => setRole(null)} /><Action title="Real hospital directory" onPress={() => setDirectory(true)} /></View><PatientApp /></View>;
  const visible = visits.filter(v => `${v.token} ${v.provider.name} ${v.status}`.toLowerCase().includes(filter.toLowerCase()));
  return <ScrollView style={s.page} contentContainerStyle={s.container} keyboardShouldPersistTaps="handled">
    <Text style={s.brand}>carelane.</Text>
    <Text style={s.eyebrow}>CONNECTED CARE WORKSPACES</Text>
    {!role ? <>
      <Text style={s.title}>One place. A clearer care journey.</Text>
      <Text style={s.subtitle}>Choose your workspace to get started.</Text>
      <Action title="Connection settings" onPress={() => setShowConnection(!showConnection)} />
      {showConnection && <View style={s.card}>
        <Text style={s.heading}>Connect this device</Text>
        <Text style={s.subtitle}>On an Android phone, enter the Carelane server address supplied by your team. For a local demo, the phone and computer must share a trusted network.</Text>
        <TextInput accessibilityLabel="Carelane server address" autoCapitalize="none" autoCorrect={false} value={serverAddress} onChangeText={setServerAddress} style={s.input} />
        <Action title="Use this server" disabled={busy} onPress={() => run(async () => { configureApiUrl(serverAddress); await AsyncStorage.setItem('carelane-server-address', API_URL); setShowConnection(false); })} />
      </View>}
      <View style={s.row}>{([
        ['consumer', 'For you', 'Explore care, plan a visit and follow your queue.'],
        ['reception', 'Hospital reception', 'Your appointments, check-ins and daily care desk.'],
        ['admin', 'Platform administration', 'A central view of hospitals and platform activity.'],
      ] as const).map(([value, title, description]) => <View key={value} style={s.card}><Text style={s.heading}>{title}</Text><Text style={s.subtitle}>{description}</Text><Action title={`Open ${title.toLowerCase()}`} onPress={() => { setRole(value); setError(''); }} /></View>)}</View>
    </> : !profile ? <View style={s.login}>
      <Text style={s.title}>{role === 'admin' ? 'Admin sign in' : 'Reception sign in'}</Text>
      <Text style={s.subtitle}>Use the staff account assigned to your workspace.</Text>
      <Text style={s.label}>Email</Text><TextInput accessibilityLabel="Staff email" autoCapitalize="none" keyboardType="email-address" value={email} onChangeText={setEmail} style={s.input} />
      <Text style={s.label}>Password</Text><TextInput accessibilityLabel="Staff password" secureTextEntry value={password} onChangeText={setPassword} style={s.input} />
      <Action title="Sign in" disabled={busy || !email || !password} onPress={() => run(login)} />
      <Action title="Back to workspaces" disabled={busy} onPress={() => { setRole(null); setPassword(''); setError(''); }} />
    </View> : <>
      <Text style={s.title}>{profile.role === 'admin' ? 'Platform overview' : 'Your reception desk'}</Text>
      <Text style={s.subtitle}>{profile.hospital_id || 'All demo hospitals'} · {profile.email}</Text>
      <View style={s.row}><Action title="Refresh" disabled={busy} onPress={() => run(() => refresh())} /><Action title="Sign out" disabled={busy} onPress={() => run(logout)} /></View>
      {overview && <View style={s.row}><View style={s.card}><Text style={s.metric}>{overview.hospitals.length}</Text><Text>Demo hospitals</Text></View><View style={s.card}><Text style={s.metric}>{overview.providers}</Text><Text>Demo providers</Text></View><View style={s.card}><Text style={s.metric}>{visits.length}</Text><Text>Appointments</Text></View></View>}
      <View style={s.row}>
        <Action title="Appointments" onPress={() => setStaffTab('visits')} />
        <Action title="Doctor schedules" onPress={() => setStaffTab('schedule')} />
        {profile.role === 'admin' && <Action title="Manage staff" onPress={() => setStaffTab('accounts')} />}
      </View>
      {staffTab === 'schedule' && <ScheduleManagement token={token} request={request} />}
      {staffTab === 'accounts' && profile.role === 'admin' && overview && <StaffManagement token={token} email={profile.email} hospitals={overview.hospitals} request={request} />}
      {staffTab === 'visits' && <>
      <Text style={s.heading}>Appointments</Text>
      <TextInput accessibilityLabel="Search appointments" placeholder="Search token, doctor or status" value={filter} onChangeText={setFilter} style={s.input} />
      {!visible.length && <View style={s.card}><Text style={s.heading}>No appointments to show</Text><Text style={s.subtitle}>Appointments for your workspace will appear here. Try clearing your search or refreshing.</Text></View>}
      {visible.map(v => <View key={v.id} style={s.visit}><View><Text style={s.heading}>{v.token} · {v.provider.name}</Text><Text style={s.subtitle}>{v.provider.hospital} · {new Date(v.slot).toLocaleString('en-IN', { timeZone: 'Asia/Kolkata' })} IST</Text></View><Text style={s.badge}>{v.status.replace('_', ' ')}</Text>
        {(['booked', 'checked_in', 'ready'].includes(v.status)) && <Action
          title={v.status === 'booked' ? 'Check in' : v.status === 'checked_in' ? 'Call patient' : 'Complete visit'}
          disabled={busy} onPress={() => run(async () => {
            await request(`/api/staff/appointments/${v.id}/action`, token, {
              action: v.status === 'booked' ? 'check_in' : v.status === 'checked_in' ? 'call' : 'complete',
            });
            await refresh();
          })} />}
      </View>)}
      </>}
    </>}
    {busy && <ActivityIndicator accessibilityLabel="Loading workspace" color="#247C70" />}
    {!!error && <Text accessibilityRole="alert" style={s.error}>{error}</Text>}
    <Text style={s.footer}>Project demonstration · Appointments and queues are simulated.</Text>
  </ScrollView>;
}

const s = StyleSheet.create({
  page: { flex: 1, backgroundColor: '#F4F7F5' }, container: { padding: 28, paddingTop: 55, gap: 18, width: '100%', maxWidth: 1240, alignSelf: 'center' },
  brand: { fontSize: 30, fontWeight: '800', color: '#193B3A' }, eyebrow: { fontSize: 11, letterSpacing: 2, color: '#247C70', fontWeight: '700' },
  title: { fontSize: 34, fontWeight: '700', color: '#193B3A' }, subtitle: { fontSize: 15, lineHeight: 24, color: '#526A65' },
  row: { flexDirection: 'row', flexWrap: 'wrap', gap: 16 }, card: { backgroundColor: '#FFFFFF', borderRadius: 20, padding: 24, gap: 18, flexGrow: 1, flexBasis: 260, borderWidth: 1, borderColor: '#DFE9E3' },
  heading: { fontSize: 19, fontWeight: '700', color: '#193B3A' }, button: { backgroundColor: '#247C70', padding: 14, borderRadius: 12, alignItems: 'center' }, buttonText: { color: 'white', fontWeight: '600', fontSize: 14 },
  login: { maxWidth: 480, width: '100%', gap: 16, alignSelf: 'center', paddingVertical: 25 }, label: { color: '#193B3A', fontWeight: '600' },
  input: { borderWidth: 1, borderColor: '#BACEC4', borderRadius: 12, padding: 14, fontSize: 16, backgroundColor: 'white', color: '#193B3A' },
  visit: { backgroundColor: 'white', borderRadius: 16, padding: 20, gap: 12, flexDirection: 'row', flexWrap: 'wrap', justifyContent: 'space-between' }, badge: { color: '#247C70', backgroundColor: '#E5F3EC', padding: 10, borderRadius: 10 },
  metric: { fontSize: 36, color: '#193B3A', fontWeight: '700' }, error: { color: '#9B2424', backgroundColor: '#FCEBEB', padding: 16, borderRadius: 12 }, footer: { color: '#526A65', fontSize: 12, paddingVertical: 22 }, consumerBar: { backgroundColor: '#F4F7F5', padding: 6, alignItems: 'flex-start' },
});
