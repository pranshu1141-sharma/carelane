import React, { useEffect, useState } from 'react';
import { View, Text, Pressable, StyleSheet } from 'react-native';
type Provider = { id: string; name: string };
type Slot = { value: string; available: boolean; blocked: boolean };
export default function ScheduleManagement({ token, request }: { token: string; request: (path: string, token: string, body?: unknown) => Promise<any> }) {
  const [providers, setProviders] = useState<Provider[]>([]), [selected, setSelected] = useState('');
  const [slots, setSlots] = useState<Slot[]>([]), [error, setError] = useState(''), [busy, setBusy] = useState(false);
  useEffect(() => { request('/api/staff/providers', token).then(r => setProviders(r.providers)).catch(e => setError(e.message)); }, [token]);
  async function load(id: string) { setSlots((await request(`/api/providers/${id}/slots`, token)).slots); }
  async function choose(id: string) { setBusy(true); setError(''); setSelected(id); setSlots([]); try { await load(id); } catch (e) { setError(String(e)); } finally { setBusy(false); } }
  async function toggle(slot: Slot) { setBusy(true); setError(''); try { await request('/api/staff/schedule', token, { provider_id: selected, slot: slot.value, blocked: !slot.blocked }); await load(selected); } catch (e) { setError(e instanceof Error ? e.message : 'Could not update schedule.'); } finally { setBusy(false); } }
  return <View style={s.panel}><Text style={s.heading}>Doctor availability</Text><Text>Choose a demo doctor to close or reopen appointment slots. Existing bookings remain protected.</Text>
    <View style={s.row}>{providers.map(p => <Pressable key={p.id} accessibilityRole="button" disabled={busy} onPress={() => choose(p.id)} style={s.button}><Text style={s.white}>{selected === p.id ? '✓ ' : ''}{p.name}</Text></Pressable>)}</View>
    {!!error && <Text accessibilityRole="alert">{error}</Text>}
    {slots.map(slot => <View key={slot.value} style={s.slot}><Text>{new Date(slot.value).toLocaleString('en-IN', { timeZone: 'Asia/Kolkata' })} IST</Text>
      {!slot.available && !slot.blocked ? <Text>Booked</Text> : <Pressable accessibilityRole="button" disabled={busy} onPress={() => toggle(slot)} style={s.button}><Text style={s.white}>{slot.blocked ? 'Reopen slot' : 'Close slot'}</Text></Pressable>}
    </View>)}
  </View>;
}
const s = StyleSheet.create({ panel: { padding: 24, backgroundColor: 'white', borderRadius: 20, gap: 16 }, heading: { fontSize: 24, color: '#193B3A', fontWeight: '700' }, row: { flexDirection: 'row', flexWrap: 'wrap', gap: 8 }, button: { padding: 12, borderRadius: 12, backgroundColor: '#247C70' }, white: { color: 'white', fontWeight: '600' }, slot: { flexDirection: 'row', flexWrap: 'wrap', alignItems: 'center', justifyContent: 'space-between', gap: 8, borderTopWidth: 1, borderColor: '#DFE9E3', paddingTop: 12 } });
