import{n as e}from"./rolldown-runtime-2s6bX4vc.js";import{t}from"./react-C7Icd8fu.js";import{a as n,c as r,o as i}from"./iframe-cIqYvEvn.js";import{_ as a,c as o,g as s,n as c,o as l,t as u}from"./api-client-T7-tp4V6.js";import{i as d,r as f}from"./hf-B26zd8SP.js";import{n as p,t as m}from"./HfIcon-CxGBlHjD.js";import{n as h,r as g}from"./utils-D4uDhMVn.js";import{D as _,E as v,O as y,n as b,t as x}from"./queryClient-CK5G7QNO.js";import{n as S,t as C}from"./useMutation-DTJEwjqy.js";import{n as w,t as T}from"./session.store-BTyya1sJ.js";import{n as E,t as D}from"./useMe-BtO9SMeh.js";import{n as O,t as k}from"./addressMap-BvZhsCUu.js";async function A(e){try{let t=(await u.put(`/me/workspace`,{roleCode:e})).data.data;return o(t.accessToken),t}catch(e){throw a(e)}}function j(){return(j=e((()=>{c(),s(),l()})))()}function M(){let e=r(),t=y(),n=w(e=>e.setWorkspace);return S({mutationFn:A,onSuccess:async r=>{n(r.workspace),await t.invalidateQueries(),e.push(k.opening)}})}function N(){return(N=e((()=>{C(),_(),i(),T(),j(),O()})))()}function P(){let e=w(e=>e.user),[t,n]=(0,I.useState)(!1),{data:r}=E(),i=M(),a=r?.companies.find(t=>t.code===e?.companyCode)?.workspaces??[],o=e?.workspace??``,s=a.find(e=>e.code===o)?.name??(o?g(o):`-`),c=e=>{n(!1),e!==o&&i.mutate(e)};return a.length<2?(0,F.jsxs)(`div`,{className:f(`ctx-select ws-fixed`),"data-testid":`workspace-fixed`,children:[(0,F.jsx)(`small`,{children:`Workspace`}),(0,F.jsxs)(`b`,{children:[(0,F.jsx)(m,{name:`key`,size:`sm`}),(0,F.jsx)(`span`,{children:s})]})]}):(0,F.jsxs)(`div`,{className:f(`menu-wrap`),children:[(0,F.jsxs)(`button`,{className:f(`ctx-select`),type:`button`,"aria-haspopup":`true`,"aria-expanded":t,"data-testid":`workspace-switcher`,onClick:()=>n(!t),children:[(0,F.jsx)(`small`,{children:`Workspace`}),(0,F.jsxs)(`b`,{children:[(0,F.jsx)(m,{name:`key`,size:`sm`}),(0,F.jsx)(`span`,{children:s}),(0,F.jsx)(m,{name:`chevD`,size:`sm`})]})]}),t?(0,F.jsxs)(`div`,{className:f(`menu open`),role:`menu`,"data-testid":`workspace-menu`,children:[(0,F.jsx)(`div`,{className:f(`mh`),children:`Your workspaces`}),a.map(e=>{let t=e.code===o;return(0,F.jsxs)(`button`,{type:`button`,role:`menuitem`,className:t?f(`sel`):void 0,"aria-current":t?`true`:void 0,"data-testid":`workspace-${e.code}`,onClick:()=>c(e.code),children:[t?(0,F.jsx)(m,{name:`check`,size:`sm`}):(0,F.jsx)(`span`,{style:{width:16}}),e.name]},e.code)})]}):null,i.isError?(0,F.jsx)(`span`,{role:`alert`,className:f(`help`),children:`Could not switch workspace. Your current workspace is unchanged. Try again.`}):null]})}var F,I;function L(){return(L=e((()=>{F=n(),I=t(),D(),N(),d(),p(),h(),T(),P.__docgenInfo={description:`WorkspaceSwitcher.

In plain words: the "Workspace" box of the top bar. The list holds the Active roles of the user in the company, in landing order. Choosing one saves it and opens the Opening page, which opens the page of that workspace. A refused switch changes nothing and says so.

@epic      EPIC-LGN-05
@story     US-LGN05-002
@subtask   ST-LGN05-002-FE-01
@workflow  UF-03
@screen    LGN-11
@contract  API-ME-01, API-ME-03
@ac        AC-US-LGN05-002-01, AC-US-LGN05-002-02, AC-US-LGN05-002-03
@lld       LLD-EPIC-LGN-05 v0.1 §6a
@status    built

@dependencies useSessionStore, useMe, useSelectWorkspace`,methods:[],displayName:`WorkspaceSwitcher`}})))()}function R(){return(R=e((()=>{L()})))()}function z(e){return function(t){w.setState({status:`signedIn`,user:{userId:``,employeeCode:`10234`,companyCode:`IPL`,financialYear:`2026-27`,workspace:`INITIATOR`},landing:{role:`INITIATOR`,route:`/landing/initiator`}});let n=new x({defaultOptions:{queries:{retry:!1}}});return n.setQueryData([`me`],e),(0,B.jsx)(v,{client:n,children:(0,B.jsx)(t,{})})}}var B,V,H,U,W,G,K,q,J,Y,X;function Z(){return(Z=e((()=>{B=n(),b(),_(),R(),T(),{expect:V,userEvent:H,within:U}=__STORYBOOK_MODULE_TEST__,W={phone:`1`,email:`it@ipl.example`,hours:`x`,placeholder:!1},G=[{code:`INITIATOR`,name:`Initiator`,route:`/landing/initiator`},{code:`PROCESSOR`,name:`Processor`,route:`/landing/inbox`}],K=e=>({employeeCode:`10234`,name:`R. Sharma`,department:null,designation:null,companies:[{code:`IPL`,name:`Indian Potash Limited`,roles:e.map(e=>e.name),landing:{role:e[0].code,route:e[0].route},workspaces:e,lastWorkspace:null}],financialYears:[{label:`2026-27`,current:!0}],context:{companyCode:`IPL`,financialYear:`2026-27`,workspace:e[0].code},helpdesk:W}),q={title:`Auth/WorkspaceSwitcher`,component:P,parameters:{layout:`padded`,nextjs:{appDirectory:!0}}},J={decorators:[z(K(G))],play:async({canvasElement:e})=>{let t=U(e);await H.click(t.getByTestId(`workspace-switcher`)),await V(t.getByTestId(`workspace-INITIATOR`)).toHaveAttribute(`aria-current`,`true`),await V(t.getByTestId(`workspace-PROCESSOR`)).toBeInTheDocument()}},Y={decorators:[z(K([G[0]]))],play:async({canvasElement:e})=>{await V(U(e).getByTestId(`workspace-fixed`)).toHaveTextContent(`Initiator`)}},X=[`TwoRoles`,`OneRole`],J.parameters={...J.parameters,docs:{...J.parameters?.docs,source:{originalSource:`{
  decorators: [withProfile(profileOf(two))],
  play: async ({
    canvasElement
  }) => {
    const canvas = within(canvasElement);
    await userEvent.click(canvas.getByTestId('workspace-switcher'));
    await expect(canvas.getByTestId('workspace-INITIATOR')).toHaveAttribute('aria-current', 'true');
    await expect(canvas.getByTestId('workspace-PROCESSOR')).toBeInTheDocument();
  }
}`,...J.parameters?.docs?.source},description:{story:`Two roles: the box is a button; opening it lists both workspaces and marks the current one.`,...J.parameters?.docs?.description}}},Y.parameters={...Y.parameters,docs:{...Y.parameters?.docs,source:{originalSource:`{
  decorators: [withProfile(profileOf([two[0]]))],
  play: async ({
    canvasElement
  }) => {
    await expect(within(canvasElement).getByTestId('workspace-fixed')).toHaveTextContent('Initiator');
  }
}`,...Y.parameters?.docs?.source},description:{story:`One role: a fixed label, no list.`,...Y.parameters?.docs?.description}}}})))()}Z();export{Y as OneRole,J as TwoRoles,X as __namedExportsOrder,q as default};