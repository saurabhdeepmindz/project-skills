import{n as e}from"./rolldown-runtime-2s6bX4vc.js";import{t}from"./react-C7Icd8fu.js";import{a as n}from"./iframe-cIqYvEvn.js";import{n as r,t as i}from"./Switch-C-H10VrD.js";function a(e){let[t,n]=(0,s.useState)(e.initial);return(0,o.jsx)(r,{label:e.label,checked:t,onChange:n,lockedReason:e.lockedReason,disabled:e.disabled,hint:e.hint})}var o,s,c,l,u,d,f,p,m,h,g;function _(){return(_=e((()=>{o=n(),s=t(),i(),{expect:c,userEvent:l,within:u}=__STORYBOOK_MODULE_TEST__,d={title:`Components/Switch`,component:r,parameters:{layout:`padded`}},f={args:{label:`Allow export`,checked:!1,onChange:()=>void 0},render:()=>(0,o.jsx)(a,{label:`Allow export`,initial:!1,hint:`Lets the role download reports`}),play:async({canvasElement:e})=>{let t=u(e).getByRole(`switch`);await l.tab(),await c(t).toHaveFocus(),await l.keyboard(` `),await c(t).toBeChecked()}},p={args:{label:`On`,checked:!0,onChange:()=>void 0},render:()=>(0,o.jsx)(a,{label:`Manage users`,initial:!0})},m={args:{label:`Disabled`,checked:!1,onChange:()=>void 0},render:()=>(0,o.jsx)(a,{label:`Disabled`,initial:!1,disabled:!0})},h={args:{label:`Locked`,checked:!0,onChange:()=>void 0},render:()=>(0,o.jsx)(a,{label:`Manage roles`,initial:!0,lockedReason:`Protected right of the Administrator`})},g=[`Default`,`On`,`Disabled`,`Locked`],f.parameters={...f.parameters,docs:{...f.parameters?.docs,source:{originalSource:`{
  args: {
    label: 'Allow export',
    checked: false,
    onChange: () => undefined
  },
  render: () => <Demo label="Allow export" initial={false} hint="Lets the role download reports" />,
  play: async ({
    canvasElement
  }) => {
    const sw = within(canvasElement).getByRole('switch');
    await userEvent.tab();
    await expect(sw).toHaveFocus();
    await userEvent.keyboard(' ');
    await expect(sw).toBeChecked();
  }
}`,...f.parameters?.docs?.source}}},p.parameters={...p.parameters,docs:{...p.parameters?.docs,source:{originalSource:`{
  args: {
    label: 'On',
    checked: true,
    onChange: () => undefined
  },
  render: () => <Demo label="Manage users" initial />
}`,...p.parameters?.docs?.source}}},m.parameters={...m.parameters,docs:{...m.parameters?.docs,source:{originalSource:`{
  args: {
    label: 'Disabled',
    checked: false,
    onChange: () => undefined
  },
  render: () => <Demo label="Disabled" initial={false} disabled />
}`,...m.parameters?.docs?.source}}},h.parameters={...h.parameters,docs:{...h.parameters?.docs,source:{originalSource:`{
  args: {
    label: 'Locked',
    checked: true,
    onChange: () => undefined
  },
  render: () => <Demo label="Manage roles" initial lockedReason="Protected right of the Administrator" />
}`,...h.parameters?.docs?.source}}}})))()}_();export{f as Default,m as Disabled,h as Locked,p as On,g as __namedExportsOrder,d as default};