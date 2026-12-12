import {useState} from 'react'
import {Plus, Pencil, Trash2, Armchair} from 'lucide-react'

const empty={event_code:'',name:'',venue:'',category:'concert',starts_at:'',ticket_price:'',seats_available:''}
export default function AdminPanel({call,events,onChanged,onMessage}){
 const [form,setForm]=useState(empty)
 const [seatValues,setSeatValues]=useState({})
 const [editing,setEditing]=useState(null)
 const [busy,setBusy]=useState(false)
 const submit=async e=>{e.preventDefault();setBusy(true);try{
  const payload={...form,starts_at:new Date(form.starts_at).toISOString(),ticket_price:Number(form.ticket_price),seats_available:Number(form.seats_available)}
  await call(editing?'/events/'+editing:'/events',{method:editing?'PUT':'POST',body:JSON.stringify(payload)})
  setForm(empty);setEditing(null);onMessage(editing?'Event updated':'Event created');onChanged()
 }catch(err){onMessage(err.message)}finally{setBusy(false)}}
 const edit=e=>{setEditing(e.id);setForm({event_code:e.event_code,name:e.name,venue:e.venue,category:e.category,starts_at:new Date(e.starts_at).toISOString().slice(0,16),ticket_price:e.ticket_price,seats_available:e.seats_available})}
 const remove=async id=>{if(!confirm('Delete this event?'))return;try{await call('/events/'+id,{method:'DELETE'});onMessage('Event deleted');onChanged()}catch(e){onMessage(e.message)}}
 const addSeats=async id=>{const seats=Number(seatValues[id]);if(!Number.isInteger(seats)||seats<1)return;try{await call('/events/'+id+'/add-seats',{method:'POST',body:JSON.stringify({seats})});setSeatValues({...seatValues,[id]:''});onMessage('Seats added');onChanged()}catch(e){onMessage(e.message)}}
 return <section className="glass rounded-2xl p-5 mb-8"><h2 className="font-bold text-xl mb-4 flex items-center gap-2"><Plus size={18}/> Admin event management</h2><form onSubmit={submit} className="grid md:grid-cols-3 gap-3 mb-6">
  <input required placeholder="Event code" value={form.event_code} onChange={e=>setForm({...form,event_code:e.target.value})} className="bg-zinc-900 border border-zinc-700 rounded-lg p-3"/>
  <input required placeholder="Event name" value={form.name} onChange={e=>setForm({...form,name:e.target.value})} className="bg-zinc-900 border border-zinc-700 rounded-lg p-3"/>
  <input required placeholder="Venue" value={form.venue} onChange={e=>setForm({...form,venue:e.target.value})} className="bg-zinc-900 border border-zinc-700 rounded-lg p-3"/>
  <select value={form.category} onChange={e=>setForm({...form,category:e.target.value})} className="bg-zinc-900 border border-zinc-700 rounded-lg p-3"><option>concert</option><option>conference</option><option>sports</option><option>theatre</option><option>other</option></select>
  <input required type="datetime-local" value={form.starts_at} onChange={e=>setForm({...form,starts_at:e.target.value})} className="bg-zinc-900 border border-zinc-700 rounded-lg p-3"/>
  <input required min="0" type="number" step="0.01" placeholder="Ticket price (INR)" value={form.ticket_price} onChange={e=>setForm({...form,ticket_price:e.target.value})} className="bg-zinc-900 border border-zinc-700 rounded-lg p-3"/>
  <input required min="0" type="number" placeholder="Available seats" value={form.seats_available} onChange={e=>setForm({...form,seats_available:e.target.value})} className="bg-zinc-900 border border-zinc-700 rounded-lg p-3"/>
  <button disabled={busy} className="rounded-lg bg-violet-500 px-4 py-3 font-semibold md:col-span-2">{editing?'Save event changes':'Create event'}</button>
  {editing&&<button type="button" onClick={()=>{setEditing(null);setForm(empty)}} className="rounded-lg border border-white/15 px-4 py-3">Stop editing</button>}
 </form><div className="space-y-2">{events.map(e=><div key={e.id} className="flex flex-col md:flex-row md:items-center justify-between gap-3 border-t border-white/10 pt-3"><div><div className="font-semibold">{e.name} <span className="text-xs text-zinc-500">({e.event_code})</span></div><div className="text-xs text-zinc-400">{e.seats_available} seats · {e.venue}</div></div><div className="flex flex-wrap gap-2"><input type="number" min="1" placeholder="+ seats" value={seatValues[e.id]||''} onChange={x=>setSeatValues({...seatValues,[e.id]:x.target.value})} className="w-24 bg-zinc-900 border border-zinc-700 rounded-lg px-2"/><button onClick={()=>addSeats(e.id)} title="Add seats" className="p-2 border border-white/10 rounded-lg"><Armchair size={16}/></button><button onClick={()=>edit(e)} title="Edit event" className="p-2 border border-white/10 rounded-lg"><Pencil size={16}/></button><button onClick={()=>remove(e.id)} title="Delete event" className="p-2 border border-rose-400/20 text-rose-300 rounded-lg"><Trash2 size={16}/></button></div></div>)}</div></section>
}
