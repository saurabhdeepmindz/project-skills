/* Acme sample - WF-02 Order Capture, drawn with the skill's generic parts only (no client design system). */
(function () {
function Screen() {
  const {size} = useWF();
  return <AppShell active="WF-02" title="New order" subtitle="Customer on the phone - reference read back on save"
    actions={<><Btn icon="x">Cancel</Btn><Btn variant="primary" icon="check">Save order</Btn><Mark n={3}/></>}>
    <Panel title={<span>Order details <Mark n={1}/></span>}>
      <div style={{display: 'grid', gridTemplateColumns: size === 'mobile' ? '1fr' : '1fr 1fr', gap: 12}}>
        <Select label="Customer account" value="Harbour Tools Ltd"/><Select label="Customer reference *" value="HT-PO-2291"/>
        <Select label="Delivery date *" value="12 Sep 2026"/>
        <Ask id="CQ-01"><Select label="Optional fields for this account" value="Site contact, Gate code" multi/></Ask><Mark n={2} open/>
      </div></Panel>
    <Note>Saving issues the order reference (ORD-NNNN), which the clerk reads back to the customer.</Note>
  </AppShell>;
}
WFScreen('WF-02', Screen);
})();
