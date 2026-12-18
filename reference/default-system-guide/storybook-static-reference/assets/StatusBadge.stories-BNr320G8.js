import{n as e}from"./rolldown-runtime-2s6bX4vc.js";import{a as t}from"./iframe-cIqYvEvn.js";import{t as n}from"./NoAccess-Cdi6BEsl.js";import{t as r}from"./ReasonDialog-BSJikHSr.js";import{i,s as a,t as o}from"./Modal-DdNDr7nk.js";import{n as s,t as c}from"./Badge-EgQBCCnm.js";import{t as l}from"./Tabs-DSjRKbSL.js";import{t as u}from"./Switch-C-H10VrD.js";import{t as d}from"./Select-DsI90LrI.js";function f(){return(f=e((()=>{a(),i(),c(),o(),l(),u(),d()})))()}function p({status:e}){let{label:t,variant:n}=h[e];return(0,m.jsx)(s,{variant:n,pill:!0,dot:!0,"data-testid":`status-badge`,children:t})}var m,h;function g(){return(g=e((()=>{m=t(),f(),h={ACTIVE:{label:`Active`,variant:`success`},DRAFT:{label:`Draft`,variant:`warning`},INACTIVE:{label:`Inactive`,variant:`secondary`},LOCKED:{label:`Locked`,variant:`danger`}},p.__docgenInfo={description:`Status badge. In plain words: a Badge with a dot and the word, so the status is never shown by colour alone.

@epic      EPIC-ADM-01
@story     US-ADM01-012
@subtask   ST-ADM01-012-FE-04
@frd       FR-043.1, FR-043.2, FR-043.3, FR-043.5, FR-042.5, FR-043.4
@workflow  AD-03
@screen    ADM-02
@ac        AC-US012-01
@lld       LLD-EPIC-ADM-01 v0.30 §6.5
@status    built

@dependencies Badge

@returns The rendered badge`,methods:[],displayName:`StatusBadge`,props:{status:{required:!0,tsType:{name:`union`,raw:`'ACTIVE' | 'DRAFT' | 'INACTIVE' | 'LOCKED'`,elements:[{name:`literal`,value:`'ACTIVE'`},{name:`literal`,value:`'DRAFT'`},{name:`literal`,value:`'INACTIVE'`},{name:`literal`,value:`'LOCKED'`}]},description:`The status to show`}}}})))()}function _(){return(_=e((()=>{g()})))()}function v(){return(v=e((()=>{n(),r(),_()})))()}var y,b,x,S,C,w,T;function E(){return(E=e((()=>{y=t(),v(),{expect:b,within:x}=__STORYBOOK_MODULE_TEST__,S={title:`Ams/StatusBadge`,component:p,parameters:{layout:`padded`}},C={args:{status:`ACTIVE`},play:async({canvasElement:e})=>{await b(x(e).getByText(`Active`)).toBeInTheDocument()}},w={args:{status:`ACTIVE`},render:()=>(0,y.jsxs)(`div`,{style:{display:`flex`,gap:8},children:[(0,y.jsx)(p,{status:`ACTIVE`}),(0,y.jsx)(p,{status:`DRAFT`}),(0,y.jsx)(p,{status:`INACTIVE`}),(0,y.jsx)(p,{status:`LOCKED`})]})},T=[`Active`,`AllStatuses`],C.parameters={...C.parameters,docs:{...C.parameters?.docs,source:{originalSource:`{
  args: {
    status: 'ACTIVE'
  },
  play: async ({
    canvasElement
  }) => {
    await expect(within(canvasElement).getByText('Active')).toBeInTheDocument();
  }
}`,...C.parameters?.docs?.source}}},w.parameters={...w.parameters,docs:{...w.parameters?.docs,source:{originalSource:`{
  args: {
    status: 'ACTIVE'
  },
  render: () => <div style={{
    display: 'flex',
    gap: 8
  }}>\r
      <StatusBadge status="ACTIVE" />\r
      <StatusBadge status="DRAFT" />\r
      <StatusBadge status="INACTIVE" />\r
      <StatusBadge status="LOCKED" />\r
    </div>
}`,...w.parameters?.docs?.source}}}})))()}E();export{C as Active,w as AllStatuses,T as __namedExportsOrder,S as default};