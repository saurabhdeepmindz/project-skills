import{n as e}from"./rolldown-runtime-2s6bX4vc.js";import{a as t}from"./iframe-cIqYvEvn.js";import{i as n,r}from"./hf-B26zd8SP.js";function i({permission:e,role:t,value:n,locked:i,changed:s,onChange:c}){let l=n.allowed?n.scope??`COMPANY`:`NONE`;return(0,a.jsxs)(a.Fragment,{children:[(0,a.jsx)(`select`,{className:r(`select`),"aria-label":`${e} for ${t}`,value:l,disabled:i,title:i?`Protected right: it cannot be changed`:void 0,onChange:e=>{let t=e.target.value;c(t===`NONE`?{allowed:!1,scope:null}:{allowed:!0,scope:t})},children:o.map(e=>(0,a.jsx)(`option`,{value:e.value,"aria-label":e.value===`NONE`?`No access`:void 0,children:e.label},e.value))}),i&&(0,a.jsx)(`span`,{className:r(`sr-only`),children:`Protected right: it cannot be changed`}),s&&(0,a.jsx)(a.Fragment,{children:(0,a.jsx)(`span`,{"data-testid":`changed-dot`,className:r(`sr-only`),children:`changed`})})]})}var a,o;function s(){return(s=e((()=>{a=t(),n(),o=[{value:`NONE`,label:`—`},{value:`OWN`,label:`Own`},{value:`DEPARTMENT`,label:`Department`},{value:`COMPANY`,label:`Company`}],i.__docgenInfo={description:`ScopeSelect.

In plain words: the data-scope list of one permission for one role (No access, Own, Department, Company) in the design's list style; a protected right is disabled; a changed cell carries a dot.`,methods:[],displayName:`ScopeSelect`,props:{permission:{required:!0,tsType:{name:`string`},description:``},role:{required:!0,tsType:{name:`string`},description:``},value:{required:!0,tsType:{name:`CellValue`},description:``},locked:{required:!0,tsType:{name:`boolean`},description:``},changed:{required:!0,tsType:{name:`boolean`},description:``},onChange:{required:!0,tsType:{name:`signature`,type:`function`,raw:`(value: CellValue) => void`,signature:{arguments:[{type:{name:`CellValue`},name:`value`}],return:{name:`void`}}},description:``}}}})))()}function c(){return(c=e((()=>{s()})))()}var l,u,d,f,p,m,h,g;function _(){return(_=e((()=>{c(),{expect:l,within:u}=__STORYBOOK_MODULE_TEST__,d={title:`Permissions/ScopeSelect`,component:i,parameters:{layout:`padded`},args:{permission:`View proposals`,role:`Initiator`,value:{allowed:!0,scope:`OWN`},locked:!1,changed:!1,onChange:()=>void 0}},f={play:async({canvasElement:e})=>{let t=u(e).getByRole(`combobox`,{name:`View proposals for Initiator`});await l(t).toHaveValue(`OWN`),await l(u(t).getAllByRole(`option`)).toHaveLength(4)}},p={args:{value:{allowed:!1,scope:null}}},m={args:{value:{allowed:!0,scope:`COMPANY`},locked:!0}},h={args:{value:{allowed:!0,scope:`DEPARTMENT`},changed:!0}},g=[`Own`,`NoAccess`,`Locked`,`Changed`],f.parameters={...f.parameters,docs:{...f.parameters?.docs,source:{originalSource:`{
  play: async ({
    canvasElement
  }) => {
    const list = within(canvasElement).getByRole('combobox', {
      name: 'View proposals for Initiator'
    });
    await expect(list).toHaveValue('OWN');
    await expect(within(list).getAllByRole('option')).toHaveLength(4);
  }
}`,...f.parameters?.docs?.source}}},p.parameters={...p.parameters,docs:{...p.parameters?.docs,source:{originalSource:`{
  args: {
    value: {
      allowed: false,
      scope: null
    }
  }
}`,...p.parameters?.docs?.source}}},m.parameters={...m.parameters,docs:{...m.parameters?.docs,source:{originalSource:`{
  args: {
    value: {
      allowed: true,
      scope: 'COMPANY'
    },
    locked: true
  }
}`,...m.parameters?.docs?.source}}},h.parameters={...h.parameters,docs:{...h.parameters?.docs,source:{originalSource:`{
  args: {
    value: {
      allowed: true,
      scope: 'DEPARTMENT'
    },
    changed: true
  }
}`,...h.parameters?.docs?.source}}}})))()}_();export{h as Changed,m as Locked,p as NoAccess,f as Own,g as __namedExportsOrder,d as default};