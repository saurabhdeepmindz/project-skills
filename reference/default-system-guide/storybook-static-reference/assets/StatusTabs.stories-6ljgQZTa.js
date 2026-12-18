import{n as e}from"./rolldown-runtime-2s6bX4vc.js";import{a as t}from"./iframe-cIqYvEvn.js";import{i as n,r}from"./hf-B26zd8SP.js";function i({counts:e,value:t,onChange:n}){let i=(e,i,o)=>(0,a.jsxs)(`button`,{type:`button`,role:`tab`,"aria-selected":t===e,onClick:()=>n(e),children:[i,` `,(0,a.jsx)(`span`,{className:r(`badge b-neutral plain`),children:o})]},e);return(0,a.jsxs)(`div`,{className:r(`tabs`),role:`tablist`,"aria-label":`Users by status`,style:{paddingTop:`var(--spacing-xs)`},children:[i(`all`,`All users`,e.all),i(`active`,`Active`,e.active),i(`inactive`,`Inactive`,e.inactive),i(`locked`,`Locked`,e.locked)]})}var a;function o(){return(o=e((()=>{a=t(),n(),i.__docgenInfo={description:`StatusTabs.

In plain words: the tabs "All users, Active, Inactive, Locked" of the high-fidelity design, each with its count in a grey pill.`,methods:[],displayName:`StatusTabs`,props:{counts:{required:!0,tsType:{name:`signature`,type:`object`,raw:`{ all: number; active: number; inactive: number; locked: number }`,signature:{properties:[{key:`all`,value:{name:`number`,required:!0}},{key:`active`,value:{name:`number`,required:!0}},{key:`inactive`,value:{name:`number`,required:!0}},{key:`locked`,value:{name:`number`,required:!0}}]}},description:``},value:{required:!0,tsType:{name:`union`,raw:`'all' | 'active' | 'inactive' | 'locked'`,elements:[{name:`literal`,value:`'all'`},{name:`literal`,value:`'active'`},{name:`literal`,value:`'inactive'`},{name:`literal`,value:`'locked'`}]},description:``},onChange:{required:!0,tsType:{name:`signature`,type:`function`,raw:`(value: StatusTabsProps['value']) => void`,signature:{arguments:[{type:{name:`StatusTabsProps['value']`,raw:`StatusTabsProps['value']`},name:`value`}],return:{name:`void`}}},description:``}}}})))()}function s(){return(s=e((()=>{o()})))()}var c,l,u,d;function f(){return(f=e((()=>{s(),c={title:`Users/StatusTabs`,component:i,parameters:{layout:`padded`}},l={args:{counts:{all:142,active:130,inactive:9,locked:3},value:`all`,onChange:()=>void 0}},u={args:{counts:{all:142,active:130,inactive:9,locked:3},value:`locked`,onChange:()=>void 0}},d=[`AllUsers`,`LockedChosen`],l.parameters={...l.parameters,docs:{...l.parameters?.docs,source:{originalSource:`{
  args: {
    counts: {
      all: 142,
      active: 130,
      inactive: 9,
      locked: 3
    },
    value: 'all',
    onChange: () => undefined
  }
}`,...l.parameters?.docs?.source}}},u.parameters={...u.parameters,docs:{...u.parameters?.docs,source:{originalSource:`{
  args: {
    counts: {
      all: 142,
      active: 130,
      inactive: 9,
      locked: 3
    },
    value: 'locked',
    onChange: () => undefined
  }
}`,...u.parameters?.docs?.source}}}})))()}f();export{l as AllUsers,u as LockedChosen,d as __namedExportsOrder,c as default};