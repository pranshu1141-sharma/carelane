import React, { useEffect, useState } from 'react';
import { ActivityIndicator, Linking, Pressable, ScrollView, StyleSheet, Text, TextInput, View } from 'react-native';
import { API_URL } from './api';

type Listing = { id: string; name: string; city: string; address: string | null; source_url: string; checked_on: string; verification_method: string; type: string; specialties?: string[]; affiliation?: string };

export default function Directory({ onBack }: { onBack: () => void }) {
  const [items, setItems] = useState<Listing[]>([]);
  const [query, setQuery] = useState('');
  const [city, setCity] = useState('All cities');
  const [busy, setBusy] = useState(true);
  const [error, setError] = useState('');
  const [attempt, setAttempt] = useState(0);
  useEffect(() => {
    const controller = new AbortController();
    let active = true;
    const timeout = setTimeout(() => controller.abort(), 15000);
    setBusy(true); setError('');
    fetch(API_URL + '/api/directory', { signal: controller.signal })
      .then(r => { if (!r.ok) throw new Error('Directory unavailable.'); return r.json(); })
      .then(data => { if (active) setItems(data.listings); })
      .catch(() => { if (active) setError('Could not load the directory. Check your connection and retry.'); })
      .finally(() => { clearTimeout(timeout); if (active) setBusy(false); });
    return () => { active = false; controller.abort(); clearTimeout(timeout); };
  }, [attempt]);
  const cities = ['All cities', ...Array.from(new Set(items.map(i => i.city))).sort()];
  const visible = items.filter(i => (city === 'All cities' || i.city === city) && `${i.name} ${i.city} ${i.address || ''} ${i.specialties?.join(' ') || ''} ${i.affiliation || ''}`.toLowerCase().includes(query.toLowerCase()));
  return <ScrollView style={s.page} contentContainerStyle={s.content}>
    <Pressable accessibilityRole="button" onPress={onBack}><Text style={s.link}>← Back to care</Text></Pressable>
    <Text style={s.title}>Find care across India</Text>
    <Text style={s.description}>Public doctors and hospitals with official source links. Contact the provider directly for appointments, services and current availability.</Text>
    <TextInput accessibilityLabel="Search hospitals" placeholder="Hospital, city or area" style={s.input} value={query} onChangeText={setQuery} />
    <View style={s.row}>{cities.map(c => <Pressable key={c} accessibilityRole="button" accessibilityState={{ selected: city === c }} style={[s.chip, city === c && s.selected]} onPress={() => setCity(c)}><Text style={{ color: city === c ? 'white' : '#193B3A' }}>{c}</Text></Pressable>)}</View>
    {busy && <ActivityIndicator color="#247C70" />}
    {!!error && <><Text accessibilityRole="alert">{error}</Text><Pressable accessibilityRole="button" onPress={() => setAttempt(a => a + 1)}><Text style={s.link}>Retry</Text></Pressable></>}
    {!busy && !error && !visible.length && <Text>No hospitals match your search. Try another city or name.</Text>}
    {visible.map(i => <View style={s.card} key={i.id}>
      <Text style={s.city}>{i.city.toUpperCase()}</Text><Text style={s.heading}>{i.name}</Text>
      {i.affiliation && <Text style={s.description}>{i.affiliation}</Text>}
      {!!i.specialties?.length && <Text style={s.description}>{i.specialties.join(' · ')}</Text>}
      {i.address && <Text style={s.description}>{i.address}</Text>}
      <Text style={s.small}>Source checked {i.checked_on} · {i.verification_method === 'official_page' ? 'Official page reviewed' : 'Official search listing reviewed'}</Text>
      <Pressable accessibilityRole="link" onPress={() => Linking.openURL(i.source_url).catch(() => setError('Could not open the hospital website.'))}><Text style={s.link}>Visit official website ↗</Text></Pressable>
    </View>)}
    <Text style={s.small}>These listings are separate from Carelane’s fictional booking demonstration. Listing a hospital does not imply a partnership.</Text>
  </ScrollView>;
}
const s = StyleSheet.create({
  page: { flex: 1, backgroundColor: '#F4F7F5' }, content: { padding: 24, paddingTop: 48, gap: 20, maxWidth: 1000, width: '100%', alignSelf: 'center' },
  title: { fontSize: 32, fontWeight: '700', color: '#193B3A' }, description: { color: '#526A65', fontSize: 15, lineHeight: 24 },
  input: { padding: 16, borderRadius: 12, borderWidth: 1, borderColor: '#BACEC4', backgroundColor: 'white', fontSize: 16 },
  row: { flexDirection: 'row', flexWrap: 'wrap', gap: 8 }, chip: { borderRadius: 20, padding: 12, backgroundColor: '#E1EBE5' }, selected: { backgroundColor: '#247C70' },
  card: { borderRadius: 20, padding: 24, backgroundColor: 'white', gap: 12 }, city: { color: '#247C70', fontSize: 11, letterSpacing: 1.5 }, heading: { fontSize: 20, fontWeight: '700', color: '#193B3A' },
  small: { color: '#526A65', fontSize: 12, lineHeight: 18 }, link: { color: '#247C70', fontWeight: '700', paddingVertical: 8 },
});
