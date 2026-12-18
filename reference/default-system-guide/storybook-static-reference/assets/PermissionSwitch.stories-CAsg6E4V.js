import{n as e}from"./rolldown-runtime-2s6bX4vc.js";import{a as t}from"./iframe-cIqYvEvn.js";import{i as n,r}from"./hf-B26zd8SP.js";function i({permission:e,role:t,checked:n,locked:i,changed:o,onChange:s}){return(0,a.jsxs)(`label`,{className:r(`toggle`),title:i?`Protected right: it cannot be changed`:void 0,children:[(0,a.jsx)(`input`,{type:`checkbox`,role:`switch`,"aria-label":`${e} for ${t}`,checked:n,disabled:i,onChange:e=>s(e.target.checked)}),(0,a.jsx)(`span`,{className:r(`track`)}),(0,a.jsx)(`span`,{className:r(`sr-only`),children:n?`On`:`Off`}),i&&(0,a.jsx)(`span`,{className:r(`sr-only`),children:`Protected right: it cannot be changed`}),o&&(0,a.jsx)(a.Fragment,{children:(0,a.jsx)(`span`,{"data-testid":`changed-dot`,className:r(`sr-only`),children:`changed`})})]})}var a;function o(){return(o=e((()=>{a=t(),n(),i.__docgenInfo={description:`PermissionSwitch.

In plain words: the toggle of one permission for one role in the matrix of the design; a protected right is disabled with its reason as the tooltip; a changed cell carries a dot.`,methods:[],displayName:`PermissionSwitch`,props:{permission:{required:!0,tsType:{name:`string`},description:``},role:{required:!0,tsType:{name:`string`},description:``},checked:{required:!0,tsType:{name:`boolean`},description:``},locked:{required:!0,tsType:{name:`boolean`},description:``},changed:{required:!0,tsType:{name:`boolean`},description:``},onChange:{required:!0,tsType:{name:`signature`,type:`function`,raw:`(checked: boolean) => void`,signature:{arguments:[{type:{name:`boolean`},name:`checked`}],return:{name:`void`}}},description:``}}}})))()}function s(){return(s=e((()=>{o()})))()}var c,l,u,d,f,p,m,h,g;function _(){return(_=e((()=>{s(),{expect:c,userEvent:l,within:u}=__STORYBOOK_MODULE_TEST__,d={title:`Permissions/PermissionSwitch`,component:i,parameters:{layout:`padded`},args:{permission:`Create General proposal`,role:`Initiator`,checked:!1,locked:!1,changed:!1,onChange:()=>void 0}},f={play:async({canvasElement:e})=>{await c(u(e).getByRole(`switch`,{name:`Create General proposal for Initiator`})).not.toBeChecked(),await l.tab()}},p={args:{checked:!0}},m={args:{checked:!0,locked:!0},play:async({canvasElement:e})=>{await c(u(e).getByRole(`switch`)).toBeDisabled()}},h={args:{checked:!0,changed:!0}},g=[`Off`,`On`,`Locked`,`Changed`],f.parameters={...f.parameters,docs:{...f.parameters?.docs,source:{originalSource:`{
  play: async ({
    canvasElement
  }) => {
    await expect(within(canvasElement).getByRole('switch', {
      name: 'Create General proposal for Initiator'
    })).not.toBeChecked();
    await userEvent.tab();
  }
}`,...f.parameters?.docs?.source}}},p.parameters={...p.parameters,docs:{...p.parameters?.docs,source:{originalSource:`{
  args: {
    checked: true
  }
}`,...p.parameters?.docs?.source}}},m.parameters={...m.parameters,docs:{...m.parameters?.docs,source:{originalSource:`{
  args: {
    checked: true,
    locked: true
  },
  play: async ({
    canvasElement
  }) => {
    await expect(within(canvasElement).getByRole('switch')).toBeDisabled();
  }
}`,...m.parameters?.docs?.source}}},h.parameters={...h.parameters,docs:{...h.parameters?.docs,source:{originalSource:`{
  args: {
    checked: true,
    changed: true
  }
}`,...h.parameters?.docs?.source}}}})))()}_();export{h as Changed,m as Locked,f as Off,p as On,g as __namedExportsOrder,d as default};