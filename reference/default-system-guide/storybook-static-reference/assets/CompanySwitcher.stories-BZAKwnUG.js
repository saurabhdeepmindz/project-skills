import{n as e}from"./rolldown-runtime-2s6bX4vc.js";import{t}from"./react-C7Icd8fu.js";import{a as n}from"./iframe-cIqYvEvn.js";import{i as r,r as i}from"./hf-B26zd8SP.js";import{n as a,t as o}from"./HfIcon-CxGBlHjD.js";import{n as s,t as c}from"./useQuery-Bn9aZ5h0.js";import{D as l,E as u,n as d,t as f}from"./queryClient-CK5G7QNO.js";import{n as p,t as m}from"./session.store-BTyya1sJ.js";import{n as h,r as g,t as _}from"./useMe-BtO9SMeh.js";import{i as v,n as y,t as b}from"./rememberChoices-BKTs80G_.js";import{i as x,t as S}from"./directory-DDMWvMFg.js";function C(){let e=p(e=>e.user),[t,n]=(0,T.useState)(!1),{data:r}=h({enabled:t}),a=g(),c=s({queryKey:[`masters.companies`],queryFn:x,staleTime:3e5}),l=r?.companies.find(t=>t.code===e?.companyCode)??c.data?.items?.find(t=>t.code===e?.companyCode),u=l?`${l.name} · ${l.code}`:e?.companyCode??`-`,d=e?.financialYear??r?.financialYears.find(e=>e.current)?.label??``,f=e=>{n(!1),y()&&v({companyCode:e,financialYear:d}),a.mutate({companyCode:e,financialYear:d})};return(0,w.jsxs)(`div`,{className:i(`menu-wrap`),children:[(0,w.jsxs)(`button`,{className:i(`ctx-select`),type:`button`,"aria-haspopup":`true`,"aria-expanded":t,"data-testid":`company-switcher`,onClick:()=>n(!t),children:[(0,w.jsx)(`small`,{children:`Company`}),(0,w.jsxs)(`b`,{children:[(0,w.jsx)(o,{name:`building`,size:`sm`}),(0,w.jsx)(`span`,{className:i(`co-name`),"data-testid":`layout-company`,children:u}),(0,w.jsx)(o,{name:`chevD`,size:`sm`})]})]}),t?(0,w.jsxs)(`div`,{className:i(`menu open`),role:`menu`,"data-testid":`company-menu`,children:[(0,w.jsx)(`div`,{className:i(`mh`),children:`Companies you can work in`}),(r?.companies??[]).map(t=>{let n=t.code===e?.companyCode;return(0,w.jsxs)(`button`,{type:`button`,role:`menuitem`,className:n?i(`sel`):void 0,"aria-current":n?`true`:void 0,"data-testid":`switch-${t.code}`,onClick:()=>f(t.code),children:[n?(0,w.jsx)(o,{name:`check`,size:`sm`}):(0,w.jsx)(`span`,{style:{width:16}}),t.name,` · `,t.code]},t.code)})]}):null]})}var w,T;function E(){return(E=e((()=>{w=n(),T=t(),c(),_(),b(),S(),r(),a(),m(),C.__docgenInfo={description:`CompanySwitcher.

In plain words: the "Company" box of the top bar with its list. There is no unsaved-work warning yet: no screen keeps a draft until the proposal modules are built.

@epic      EPIC-LGN-03
@story     US-LGN03-005
@subtask   ST-LGN03-005-FE-02
@frd       FR-040.3
@workflow  UF-03
@screen    LGN-11
@contract  API-ME-01, API-ME-02
@ac        AC-US-LGN03-005-01, AC-US-LGN03-005-02
@lld       LLD-EPIC-LGN-03 v0.4 §6.1
@status    built

@dependencies useSessionStore, useMe, useSelectContext, getCompanies`,methods:[],displayName:`CompanySwitcher`}})))()}function D(){return(D=e((()=>{E()})))()}var O,k,A,j,M,N;function P(){return(P=e((()=>{O=n(),d(),l(),D(),m(),{expect:k,within:A}=__STORYBOOK_MODULE_TEST__,j={title:`Auth/CompanySwitcher`,component:C,parameters:{layout:`padded`,nextjs:{appDirectory:!0}},decorators:[e=>(p.getState().signIn({userId:`u1`,employeeCode:`10002`,companyCode:`IPL`}),(0,O.jsx)(u,{client:new f({defaultOptions:{queries:{retry:!1}}}),children:(0,O.jsx)(e,{})}))]},M={play:async({canvasElement:e})=>{let t=A(e).getByTestId(`company-switcher`);await k(t).toHaveAttribute(`aria-expanded`,`false`)}},N=[`Closed`],M.parameters={...M.parameters,docs:{...M.parameters?.docs,source:{originalSource:`{
  play: async ({
    canvasElement
  }) => {
    const button = within(canvasElement).getByTestId('company-switcher');
    await expect(button).toHaveAttribute('aria-expanded', 'false');
  }
}`,...M.parameters?.docs?.source}}}})))()}P();export{M as Closed,N as __namedExportsOrder,j as default};