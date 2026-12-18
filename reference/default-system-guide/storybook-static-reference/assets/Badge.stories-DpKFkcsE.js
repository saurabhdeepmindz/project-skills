import{n as e}from"./rolldown-runtime-2s6bX4vc.js";import{a as t}from"./iframe-cIqYvEvn.js";import{n,t as r}from"./Badge-EgQBCCnm.js";var i,a,o,s,c,l,u,d;function f(){return(f=e((()=>{i=t(),r(),{expect:a,within:o}=__STORYBOOK_MODULE_TEST__,s={title:`Components/Badge`,component:n,parameters:{layout:`padded`}},c={args:{children:`Active`},play:async({canvasElement:e})=>{await a(o(e).getByText(`Active`)).toBeInTheDocument()}},l={render:()=>(0,i.jsxs)(`div`,{style:{display:`flex`,gap:8,flexWrap:`wrap`},children:[(0,i.jsx)(n,{variant:`success`,children:`Success`}),(0,i.jsx)(n,{variant:`danger`,children:`Danger`}),(0,i.jsx)(n,{variant:`warning`,children:`Warning`}),(0,i.jsx)(n,{variant:`secondary`,children:`Secondary`}),(0,i.jsx)(n,{variant:`dark`,children:`Dark`})]})},u={args:{children:`Locked`,variant:`danger`,pill:!0,dot:!0}},d=[`Default`,`Variants`,`PillWithDot`],c.parameters={...c.parameters,docs:{...c.parameters?.docs,source:{originalSource:`{
  args: {
    children: 'Active'
  },
  play: async ({
    canvasElement
  }) => {
    await expect(within(canvasElement).getByText('Active')).toBeInTheDocument();
  }
}`,...c.parameters?.docs?.source}}},l.parameters={...l.parameters,docs:{...l.parameters?.docs,source:{originalSource:`{
  render: () => <div style={{
    display: 'flex',
    gap: 8,
    flexWrap: 'wrap'
  }}>\r
      <Badge variant="success">Success</Badge>\r
      <Badge variant="danger">Danger</Badge>\r
      <Badge variant="warning">Warning</Badge>\r
      <Badge variant="secondary">Secondary</Badge>\r
      <Badge variant="dark">Dark</Badge>\r
    </div>
}`,...l.parameters?.docs?.source}}},u.parameters={...u.parameters,docs:{...u.parameters?.docs,source:{originalSource:`{
  args: {
    children: 'Locked',
    variant: 'danger',
    pill: true,
    dot: true
  }
}`,...u.parameters?.docs?.source}}}})))()}f();export{c as Default,u as PillWithDot,l as Variants,d as __namedExportsOrder,s as default};