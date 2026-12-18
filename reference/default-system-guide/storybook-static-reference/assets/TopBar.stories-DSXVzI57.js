import{n as e}from"./rolldown-runtime-2s6bX4vc.js";import{a as t}from"./iframe-cIqYvEvn.js";import{n,t as r}from"./session.store-BTyya1sJ.js";function i(){let e=n(e=>e.user);return(0,a.jsxs)(`header`,{className:`d-flex justify-content-end align-items-center gap-3 border-bottom bg-white px-3 py-2`,"data-testid":`layout-topbar`,children:[(0,a.jsx)(`button`,{type:`button`,className:`btn btn-link`,disabled:!0,"aria-label":`Notifications (coming later)`,children:`Notifications`}),(0,a.jsxs)(`div`,{children:[(0,a.jsx)(`span`,{className:`small text-body-secondary d-block`,children:`Company`}),(0,a.jsx)(`strong`,{"data-testid":`layout-company`,children:e?.companyCode??`-`})]}),(0,a.jsxs)(`div`,{children:[(0,a.jsx)(`span`,{className:`small text-body-secondary d-block`,children:`Financial year`}),(0,a.jsx)(`span`,{children:`FY 2026-27`})]}),(0,a.jsxs)(`div`,{children:[(0,a.jsx)(`span`,{className:`small text-body-secondary d-block`,children:`Signed in as`}),(0,a.jsx)(`strong`,{"data-testid":`layout-user`,children:e?.employeeCode??`-`})]})]})}var a;function o(){return(o=e((()=>{a=t(),r(),i.__docgenInfo={description:`Top bar. In plain words: the company and the signed-in user from the session; the financial year, the notification bell and the workspace are inert placeholders (decision L-63).

@epic      EPIC-ADM-01
@story     US-ADM01-012
@subtask   ST-ADM01-012-FE-04
@frd       FR-043.1, FR-043.2, FR-043.3, FR-043.5, FR-042.5, FR-043.4
@workflow  AD-03
@screen    ADM-02
@ac        AC-US012-01
@lld       LLD-EPIC-ADM-01 v0.30 §6.5
@status    built

@dependencies useSessionStore

@returns The rendered top bar`,methods:[],displayName:`TopBar`}})))()}function s(){return(s=e((()=>{o()})))()}var c,l,u,d,f,p;function m(){return(m=e((()=>{c=t(),s(),r(),{expect:l,within:u}=__STORYBOOK_MODULE_TEST__,d={title:`Layout/TopBar`,component:i,parameters:{layout:`fullscreen`}},f={decorators:[e=>(n.getState().signIn({userId:`u1`,employeeCode:`10002`,companyCode:`IPL`}),(0,c.jsx)(e,{}))],play:async({canvasElement:e})=>{await l(u(e).getByTestId(`layout-company`)).toHaveTextContent(`IPL`),await l(u(e).getByTestId(`layout-user`)).toHaveTextContent(`10002`)}},p=[`SignedIn`],f.parameters={...f.parameters,docs:{...f.parameters?.docs,source:{originalSource:`{
  decorators: [Story => {
    useSessionStore.getState().signIn({
      userId: 'u1',
      employeeCode: '10002',
      companyCode: 'IPL'
    });
    return <Story />;
  }],
  play: async ({
    canvasElement
  }) => {
    await expect(within(canvasElement).getByTestId('layout-company')).toHaveTextContent('IPL');
    await expect(within(canvasElement).getByTestId('layout-user')).toHaveTextContent('10002');
  }
}`,...f.parameters?.docs?.source}}}})))()}m();export{f as SignedIn,p as __namedExportsOrder,d as default};