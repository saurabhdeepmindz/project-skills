/* Acme sample - WF-02 Orders: list, new-order form and an order, with the kit's parts only (no client design system). */
(function () {
const {useState} = React;
const SEED = [{ref: 'ORD-1041', cust: 'Harbour Tools Ltd', date: '2026-09-12', status: 'Open'}, {ref: 'ORD-1040', cust: 'Northline Fixings', date: '2026-09-11', status: 'Open'},
  {ref: 'ORD-1039', cust: 'Harbour Tools Ltd', date: '2026-09-10', status: 'Cancelled'}];
function Screen() {
  const [rows, setRows] = useStore('orders', SEED);
  const [route, go] = useRoute(); const R = parseRoute(route);
  if (R.view === 'new') return <New rows={rows} setRows={setRows} go={go}/>;
  if (R.view === 'view') { const o = rows.find(x => x.ref === R.code) || {};
    return <AppShell active="WF-02" title={o.ref || 'Order'} crumbs={<a href="#" data-wf-nav="1" onClick={e => { e.preventDefault(); go(''); }}>Orders</a>}>
      <Panel title="Order"><KV pairs={[['Customer', o.cust], ['Delivery date', o.date], ['Status', o.status]]}/></Panel></AppShell>; }
  return <List rows={rows} setRows={setRows} go={go}/>;
}
function List({rows, setRows, go}) {
  const [q, setQ] = useState(''); const [st, setSt] = useState('All'); const [fl] = useState(takeFlash);
  const shown = rows.filter(r => (st === 'All' || r.status === st) && (!q || (r.ref + r.cust).toLowerCase().includes(q.toLowerCase())));
  return <AppShell active="WF-02" title="Orders" subtitle={`${rows.length} orders (sample)`} actions={<Btn variant="primary" icon="plus" onClick={() => go('new')}>New order</Btn>}>
    <FilterBar search="Reference or customer" query={q} onSearch={setQ} filters={[{label: <span>Status<Mark n={1}/></span>, value: st, options: ['All', 'Open', 'Cancelled'], onChange: setSt}]}/>
    <Panel pad={false}><DataTable cardTitle="r" flash={fl} onRow={r => go('view/' + r.key)} columns={[{key: 'r', label: 'Reference', mono: true, sortable: true}, {key: 'c', label: 'Customer', sortable: true}, {key: 'd', label: 'Delivery'}, {key: 's', label: 'Status'}, {key: 'm', label: ''}]}
      rows={shown.map(o => ({key: o.ref, sort: {r: o.ref, c: o.cust}, r: o.ref, c: o.cust, d: o.date, s: <Pill tone={o.status === 'Open' ? 'ok' : 'neutral'}>{o.status}</Pill>,
        m: <RowMenu items={[{label: 'View', icon: 'eye', onClick: () => go('view/' + o.ref)}, o.status === 'Open' && {label: 'Cancel order', icon: 'x', danger: true, onClick: async () => {
          if (await wfConfirm({title: `Cancel ${o.ref}?`, body: 'The customer is told by e-mail.', ok: 'Cancel order', danger: true})) { setRows(rows.map(x => x.ref === o.ref ? {...x, status: 'Cancelled'} : x)); wfToast('warn', o.ref + ' cancelled'); } }}]}/>}))}/></Panel>
  </AppShell>;
}
function New({rows, setRows, go}) {
  const [f, setF] = useState({cust: 'Harbour Tools Ltd', date: ''}); const [err, setErr] = useState('');
  const save = () => {
    if (!f.date) return setErr('Choose the delivery date.');
    const ref = 'ORD-' + (Math.max(...rows.map(r => +r.ref.slice(4))) + 1);
    setRows([{ref, cust: f.cust, date: f.date, status: 'Open'}].concat(rows)); flash(ref); wfToast('ok', ref + ' saved - read it back to the customer'); go('');
  };
  return <AppShell active="WF-02" title="New order" actions={<><Btn onClick={() => go('')}>Cancel</Btn><Btn variant="primary" icon="check" onClick={save}>Save order</Btn></>}>
    <Panel><div style={{display: 'grid', gap: 12, maxWidth: 480}}>
      <Select label="Customer" value={f.cust} options={['Harbour Tools Ltd', 'Northline Fixings']} onChange={v => setF({...f, cust: v})}/>
      <Ask id="CQ-01"><Input label={<span>Delivery date<Mark n={2} open/></span>} type="date" required value={f.date} onChange={v => { setF({...f, date: v}); setErr(''); }} error={err}/></Ask></div></Panel>
  </AppShell>;
}
WFScreen('WF-02', Screen);
})();
