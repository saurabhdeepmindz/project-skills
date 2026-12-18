const __vite__mapDeps=(i,m=__vite__mapDeps,d=(m.f||(m.f=["./api-client-T7-tp4V6.js","./rolldown-runtime-2s6bX4vc.js","./session.store-BTyya1sJ.js","./react-C7Icd8fu.js"])))=>i.map(i=>d[i]);
import{n as e}from"./rolldown-runtime-2s6bX4vc.js";import{n as t,t as n}from"./preload-helper-Lv_I9hyX.js";import{t as r}from"./react-C7Icd8fu.js";import{a as i,c as a,o}from"./iframe-cIqYvEvn.js";import{a as s,i as c,l,n as u,o as d,r as f,s as p,u as m}from"./api-client-T7-tp4V6.js";import{i as h,r as g}from"./hf-B26zd8SP.js";import{n as _,t as v}from"./HfIcon-CxGBlHjD.js";import{D as y,E as ee,O as te,n as ne,t as re}from"./queryClient-CK5G7QNO.js";import{n as b,t as x}from"./session.store-BTyya1sJ.js";import{n as ie,r as ae,t as oe}from"./useMe-BtO9SMeh.js";import{n as S,t as se}from"./usePublicConfig-LFDsVPvc.js";import{i as C,n as ce,t as le}from"./rememberChoices-BKTs80G_.js";import{n as w,t as T}from"./AuthShell-voP_RnPI.js";import"./hf-overrides-CwV3mHdM.js";async function ue(){let e=s(),{default:t}=await n(async()=>{let{default:e}=await import(`./api-client-T7-tp4V6.js`).then(e=>(e.y(),e.v));return{default:e}},__vite__mapDeps([0,1,2,3]),import.meta.url);await t.post(de(`/auth/sign-out`),void 0,{withCredentials:!0,...e?{headers:{Authorization:`Bearer ${e}`}}:{}})}var de;function fe(){return(fe=e((()=>{u(),m(),d(),t(),de=e=>`${l.NEXT_PUBLIC_AUTH_API_BASE_URL}${e}`})))()}function pe(e){if(typeof BroadcastChannel>`u`)return;let t=new BroadcastChannel(me);t.postMessage(e),t.close()}var me;function he(){return(he=e((()=>{me=`ams-session`})))()}function ge(){let e=a(),t=te();return()=>{p(),ue().catch(()=>void 0),f(),c(),b.getState().signOut(),t.clear(),pe(`signed-out`),e.push(`/signed-out`)}}function _e(){return(_e=e((()=>{y(),o(),d(),x(),fe(),he()})))()}function E(e){return k[e]??`Your workspace`}function D(e){return A[e]??null}var O,k,A;function j(){return(j=e((()=>{O=`/landing/home`,k={"/dashboard":`Admin Dashboard`,"/landing/finance":`Finance Dashboard`,"/landing/initiator":`Initiator Dashboard`,"/landing/inbox":`Processor Dashboard`,"/landing/reports":`Proposal dashboard`,[O]:`Your workspace`},A={"/dashboard":`ADM-00`,"/landing/finance":`FIN-55`,"/landing/initiator":`S51`,"/landing/inbox":`PRC-20`,"/landing/reports":`RPT-40`}})))()}function M({company:e}){return(0,N.jsxs)(`div`,{className:g(`alert info`),style:{margin:0},"data-testid":`choose-roles`,children:[(0,N.jsx)(v,{name:`key`,size:`sm`}),(0,N.jsxs)(`div`,{children:[(0,N.jsxs)(`b`,{children:[`Your roles in `,e.name]}),e.roles.join(`, `),e.roles.length>1?(0,N.jsxs)(N.Fragment,{children:[(0,N.jsx)(`br`,{}),`Start in: `,(0,N.jsx)(`b`,{children:E(e.landing.route)}),`.`]}):(0,N.jsxs)(N.Fragment,{children:[` `,`· opens `,(0,N.jsx)(`b`,{children:E(e.landing.route)})]})]})]})}var N;function P(){return(P=e((()=>{N=i(),h(),_(),j(),M.__docgenInfo={description:`CompanyCard.

In plain words: shows the roles the user holds in the chosen company. The page keeps the empty holder \`#roles\` around it, as the design does, so the space is the same with and without the box.

@epic      EPIC-LGN-03
@story     US-LGN03-003
@subtask   ST-LGN03-003-FE-02
@workflow  UF-03
@screen    LGN-09
@ac        AC-US-LGN03-003-01
@lld       LLD-EPIC-LGN-03 v0.4 §6.1
@status    built

@param company The chosen company with the names of the user's roles in it`,methods:[],displayName:`CompanyCard`,props:{company:{required:!0,tsType:{name:`MeCompany`},description:``}}}})))()}function F(){return(F=e((()=>{P()})))()}function I({years:e,value:t,onChange:n}){return(0,L.jsxs)(`div`,{className:g(`field`),children:[(0,L.jsxs)(`label`,{htmlFor:`fy`,children:[`Financial year`,(0,L.jsx)(`span`,{className:g(`req`),children:`*`})]}),(0,L.jsx)(`select`,{className:g(`select`),id:`fy`,"data-testid":`choose-fy`,value:t,onChange:e=>n(e.target.value),children:e.map(e=>(0,L.jsxs)(`option`,{value:e.label,children:[e.label,e.current?` (current)`:``]},e.label))}),(0,L.jsxs)(`span`,{className:g(`help`),children:[(0,L.jsx)(`span`,{children:(0,L.jsx)(v,{name:`info`})}),`Lists show proposals of this year. You can find any year's proposal by its number.`]})]})}var L;function ve(){return(ve=e((()=>{L=i(),h(),_(),I.__docgenInfo={description:`FinancialYearSelect.

In plain words: the "Financial year" field of the company page.

@epic      EPIC-LGN-03
@story     US-LGN03-003
@subtask   ST-LGN03-003-FE-02
@workflow  UF-03
@screen    LGN-09
@ac        AC-US-LGN03-003-02
@lld       LLD-EPIC-LGN-03 v0.4 §6.1
@status    built

@param years The years of the profile
@param value The label of the selected year
@param onChange Called with the label the user picks`,methods:[],displayName:`FinancialYearSelect`,props:{years:{required:!0,tsType:{name:`Array`,elements:[{name:`FinancialYear`}],raw:`FinancialYear[]`},description:``},value:{required:!0,tsType:{name:`string`},description:``},onChange:{required:!0,tsType:{name:`signature`,type:`function`,raw:`(label: string) => void`,signature:{arguments:[{type:{name:`string`},name:`label`}],return:{name:`void`}}},description:``}}}})))()}function ye(){return(ye=e((()=>{ve()})))()}function be(e){return e.replace(/[^A-Z]/g,``).slice(0,2)}function xe({profile:e}){let t=ge();return(0,z.jsxs)(`div`,{className:g(`who`),"data-testid":`choose-chip`,children:[(0,z.jsx)(`span`,{className:g(`avatar`),id:`av`,children:be(e.name)}),(0,z.jsxs)(`div`,{children:[(0,z.jsx)(`b`,{id:`wn`,children:e.name}),(0,z.jsx)(`small`,{id:`wd`,children:[`Employee code `+e.employeeCode,e.department,e.designation].filter(Boolean).join(` · `)})]}),(0,z.jsx)(`a`,{href:`/login?reason=signedout`,onClick:e=>{e.preventDefault(),t()},"data-testid":`choose-sign-out`,children:`Not you? Sign out`})]})}function Se(e){return e===`COMPANY_NOT_ALLOWED`?`You do not have access to this company. Choose one from the list.`:e===`INVALID_YEAR`?`Choose one of the financial years in the list.`:`We could not save your choice. Check your connection and try again.`}function Ce({profile:e}){let t=te(),n=ae(),r=e.companies.length===1,[i,a]=(0,B.useState)(null),[o,s]=(0,B.useState)(null),[c,l]=(0,B.useState)(!0),[u,d]=(0,B.useState)(!1),f=i??(r?e.companies[0].code:``),p=o??e.financialYears.find(e=>e.current)?.label??e.financialYears[0]?.label??``,m=e.companies.find(e=>e.code===f),h=n.error?.code;(0,B.useEffect)(()=>{h===`COMPANY_NOT_ALLOWED`&&t.invalidateQueries({queryKey:[`me`]})},[h,t]);let _=e=>{e.preventDefault(),f?(d(!1),n.mutate({companyCode:f,financialYear:p},{onSuccess:()=>C(c?{companyCode:f,financialYear:p}:null)})):d(!0)},y=u?`Choose a company`:n.error?Se(h):void 0;return(0,z.jsxs)(`form`,{method:`post`,onSubmit:_,noValidate:!0,"aria-label":`Choose where to work`,children:[(0,z.jsxs)(`div`,{className:g(`field`,y&&`invalid`),children:[(0,z.jsxs)(`label`,{htmlFor:`co`,children:[`Company`,(0,z.jsx)(`span`,{className:g(`req`),children:`*`})]}),(0,z.jsxs)(`select`,{className:g(`select`),id:`co`,"data-testid":`choose-co`,value:f,onChange:e=>{a(e.target.value),d(!1)},children:[r?null:(0,z.jsx)(`option`,{value:``,children:`Select a company`}),e.companies.map(e=>(0,z.jsxs)(`option`,{value:e.code,children:[e.name,` · `,e.code]},e.code))]}),(0,z.jsxs)(`span`,{className:g(`help`),id:`coH`,children:[(0,z.jsx)(`span`,{children:(0,z.jsx)(v,{name:`info`})}),(0,z.jsx)(`span`,{id:`coHt`,children:r?`You have access to one company.`:`You have access to ${e.companies.length} companies. You work in one company at a time.`})]}),(0,z.jsx)(`span`,{className:g(`err`),"data-testid":`choose-error`,role:`alert`,children:y?(0,z.jsxs)(z.Fragment,{children:[(0,z.jsx)(`span`,{children:(0,z.jsx)(v,{name:`alertC`})}),(0,z.jsx)(`span`,{children:y})]}):null})]}),(0,z.jsx)(`div`,{id:`roles`,children:m?(0,z.jsx)(M,{company:m}):null}),(0,z.jsx)(I,{years:e.financialYears,value:p,onChange:s}),(0,z.jsxs)(`label`,{className:g(`check`),children:[(0,z.jsx)(`input`,{type:`checkbox`,id:`rem`,"data-testid":`choose-rem`,checked:c,onChange:e=>l(e.target.checked)}),` Start with this company and year next time`]}),(0,z.jsx)(`button`,{id:`go`,className:g(`btn btn-primary`),type:`submit`,disabled:n.isPending,"data-testid":`choose-go`,children:n.isPending?`Opening…`:`Continue`})]})}function R(){let e=a(),{data:t}=S(),{data:n}=ie(),r=ae(),[i]=(0,B.useState)(ce),o=(0,B.useRef)(!1),s=n!==void 0&&n.companies.length===0,c=n!==void 0&&i!==null&&n.companies.some(e=>e.code===i.companyCode)&&n.financialYears.some(e=>e.label===i.financialYear);(0,B.useEffect)(()=>{s&&e.replace(`/no-company-access`)},[s,e]),(0,B.useEffect)(()=>{n&&i&&!c&&C(null)},[n,i,c]),(0,B.useEffect)(()=>{c&&i&&!o.current&&(o.current=!0,r.mutate(i,{onError:()=>C(null)}))},[c,i,r]);let l=c&&!r.isError;return(0,z.jsx)(w,{helpEmail:t?.helpdesk.email??`it.helpdesk@ipl.example`,children:n&&!s&&!l?(0,z.jsxs)(`div`,{"data-testid":`choose-company`,children:[(0,z.jsx)(xe,{profile:n}),(0,z.jsx)(`h1`,{children:`Choose where to work`}),(0,z.jsx)(`p`,{className:g(`sub`),children:`Pick the company and financial year for this session. You can switch company later from the header.`}),(0,z.jsx)(Ce,{profile:n})]}):null})}var z,B;function we(){return(we=e((()=>{z=i(),B=r(),y(),o(),h(),_(),oe(),se(),_e(),le(),T(),F(),ye(),R.__docgenInfo={description:`ChooseCompanyPage.

In plain words: LGN-09. Reads the profile; a user with no company goes to \`/no-company-access\`; when the user asked to start with the last company and year and they are still allowed, the page is skipped and the choice is saved at once.

@epic      EPIC-LGN-03
@story     US-LGN03-003
@subtask   ST-LGN03-003-FE-02
@frd       FR-040.1, FR-040.2
@workflow  UF-03
@screen    LGN-09
@contract  API-ME-01, API-ME-02
@ac        AC-US-LGN03-003-01, AC-US-LGN03-003-02, AC-US-LGN03-003-03
@lld       LLD-EPIC-LGN-03 v0.4 §6.1
@status    built

@dependencies useMe, useSelectContext, AuthShell, CompanyCard, FinancialYearSelect`,methods:[],displayName:`ChooseCompanyPage`}})))()}function Te(){return(Te=e((()=>{we()})))()}function V(){let e=a(),{data:t}=S(),{data:n,isError:r}=ie(),i=b(e=>e.user),o=b(e=>e.landing),[s,c]=(0,U.useState)(!1),l=(0,U.useSyncExternalStore)(()=>()=>void 0,()=>!0,()=>!1),u=o?.route;(0,U.useEffect)(()=>{l&&!u&&e.replace(`/choose-work`)},[l,u,e]),(0,U.useEffect)(()=>{if(!u||s)return;let t=setTimeout(()=>e.replace(u),Ee);return()=>clearTimeout(t)},[u,s,e]);let d=u&&(n||r),f=n?.companies.find(e=>e.code===i?.companyCode),p=f?.workspaces??[],m=p.filter(e=>e.route!==u),h=p.length>1,_=!!f?.lastWorkspace&&f.lastWorkspace===o?.role;return(0,H.jsx)(w,{helpEmail:t?.helpdesk.email??`it.helpdesk@ipl.example`,wide:!0,children:d?(0,H.jsxs)(`div`,{"data-testid":`opening`,children:[(0,H.jsx)(`div`,{className:g(`spinner`),"aria-hidden":`true`,hidden:s}),(0,H.jsx)(`h1`,{id:`t`,children:s?`Where AMS opens for you`:`Opening your dashboard…`}),(0,H.jsxs)(`p`,{className:g(`sub`),id:`s`,children:[`Signed in as `,(0,H.jsx)(`b`,{children:n?.name??i?.name??i?.employeeCode}),`. Your roles decide where AMS opens.`]}),(0,H.jsxs)(`dl`,{className:g(`dl`),id:`dl`,style:{gridTemplateColumns:`140px 1fr`,marginBottom:`var(--spacing-xl)`},children:[(0,H.jsx)(`dt`,{children:`Company`}),(0,H.jsx)(`dd`,{children:f?`${f.name} · ${f.code}`:i?.companyCode}),(0,H.jsx)(`dt`,{children:`Financial year`}),(0,H.jsx)(`dd`,{children:i?.financialYear?`FY ${i.financialYear}`:``}),(0,H.jsx)(`dt`,{children:`Roles`}),(0,H.jsx)(`dd`,{children:f?.roles.join(`, `)}),(0,H.jsx)(`dt`,{children:`Opens`}),(0,H.jsxs)(`dd`,{children:[(0,H.jsx)(`b`,{children:E(u)}),D(u)?(0,H.jsxs)(H.Fragment,{children:[` `,(0,H.jsx)(`span`,{className:g(`badge b-neutral plain`),"data-testid":`opening-code`,children:D(u)})]}):null,h?(0,H.jsxs)(H.Fragment,{children:[(0,H.jsx)(`br`,{}),(0,H.jsx)(`small`,{className:g(`muted`),style:{fontSize:`smaller`},"data-testid":`opening-note`,children:_?`Last workspace you used.`:`First sign-in: first of your workspaces. Next time AMS opens the last one you used.`})]}):null]}),h?(0,H.jsxs)(H.Fragment,{children:[(0,H.jsx)(`dt`,{children:`Other workspaces`}),(0,H.jsxs)(`dd`,{"data-testid":`opening-other`,children:[m.map(e=>(0,H.jsxs)(`div`,{children:[e.name,` → `,E(e.route)]},e.code)),(0,H.jsx)(`small`,{className:g(`muted`),style:{fontSize:`smaller`},children:`Switch from the header (workspace switcher), no need to sign out.`})]})]}):null]}),(0,H.jsxs)(`div`,{style:{display:`grid`,gap:`var(--spacing-md)`},children:[(0,H.jsx)(`button`,{className:g(`btn btn-primary`),id:`goNow`,type:`button`,"data-testid":`opening-go`,onClick:()=>e.replace(u),children:`Go now`}),(0,H.jsx)(`button`,{className:g(`btn btn-text`),id:`stay`,type:`button`,"data-testid":`opening-stay`,onClick:()=>c(!0),children:`Stay on this page (review)`})]})]}):null})}var H,U,Ee;function De(){return(De=e((()=>{H=i(),U=r(),o(),x(),h(),oe(),se(),j(),T(),Ee=2500,V.__docgenInfo={description:`LandingGate.

In plain words: LGN-11. Reads the landing page from the session store and the company, roles and year for the list.

@epic      EPIC-LGN-03
@story     US-LGN03-005
@subtask   ST-LGN03-005-FE-02
@frd       FR-040.2, FR-040.4, FR-040.5
@workflow  UF-03
@screen    LGN-11
@ac        AC-US-LGN03-005-03, AC-US-LGN03-005-04, AC-US-LGN03-005-05, AC-US-LGN03-005-06
@lld       LLD-EPIC-LGN-03 v0.4 §6.1
@status    built

@dependencies useSessionStore, useMe, dashboardName`,methods:[],displayName:`LandingGate`}})))()}function Oe(){return(Oe=e((()=>{De()})))()}function ke(e){let t=E(e.route);return(0,W.jsxs)(`section`,{"data-testid":`landing-placeholder`,children:[(0,W.jsx)(`div`,{className:g(`page-head`),children:(0,W.jsxs)(`div`,{children:[(0,W.jsx)(`h1`,{children:t}),(0,W.jsx)(`p`,{children:`This dashboard is part of a later release.`})]})}),(0,W.jsx)(`div`,{className:g(`card`),children:(0,W.jsxs)(`div`,{className:g(`empty`),children:[(0,W.jsx)(`span`,{className:g(`art`),children:(0,W.jsx)(v,{name:`clock`,size:`lg`})}),(0,W.jsx)(`b`,{children:`Coming soon`}),(0,W.jsxs)(`p`,{children:[`The `,t,` is not built yet. It will open here when its module is released. Until then, use the main menu.`]})]})})]})}var W;function Ae(){return(Ae=e((()=>{W=i(),h(),_(),j(),ke.__docgenInfo={description:`RoleDashboardPlaceholder.

In plain words: names the dashboard of the landing route and says it is not built yet; the frame around it brings the main menu.

@epic      EPIC-LGN-03
@story     US-LGN03-005
@subtask   ST-LGN03-005-FE-02
@workflow  UF-03
@ac        AC-US-LGN03-005-06
@lld       LLD-EPIC-LGN-03 v0.4 §6.1
@status    built

@param props.route The landing route, for example /landing/finance`,methods:[],displayName:`RoleDashboardPlaceholder`,props:{route:{required:!0,tsType:{name:`string`},description:``}}}})))()}function je(){return(je=e((()=>{Ae()})))()}function G(e){return function(t){let n=new re({defaultOptions:{queries:{retry:!1}}});return n.setQueryData([`auth.publicConfig`],q),n.setQueryData([`me`],e),(0,K.jsx)(ee,{client:n,children:(0,K.jsx)(t,{})})}}var K,q,J,Me,Ne,Y,X,Z,Q,$,Pe;function Fe(){return(Fe=e((()=>{K=i(),ne(),y(),Te(),Oe(),je(),x(),q={ssoAvailable:!0,idpMode:`saml`,helpdesk:{phone:`+91 11 2345 6789`,email:`it@ipl.example`,hours:`Mon-Sat 9-18`,placeholder:!1}},J={employeeCode:`10234`,name:`R. Sharma`,department:`Purchase`,designation:`Manager`,companies:[{code:`1000`,name:`Indian Potash Limited`,roles:[`Initiator`,`Processor`],landing:{role:`INITIATOR`,route:`/landing/initiator`},workspaces:[{code:`INITIATOR`,name:`Initiator`,route:`/landing/initiator`},{code:`PROCESSOR`,name:`Processor`,route:`/landing/inbox`}],lastWorkspace:null},{code:`2000`,name:`IPL Subsidiary (illustrative)`,roles:[`Report Viewer`],landing:{role:`REPORT_VIEWER`,route:`/landing/reports`},workspaces:[{code:`REPORT_VIEWER`,name:`Report Viewer`,route:`/landing/reports`}],lastWorkspace:null}],financialYears:[{label:`2026-27`,current:!0},{label:`2025-26`,current:!1},{label:`2024-25`,current:!1}],context:null,helpdesk:q.helpdesk},Me={...J,employeeCode:`10345`,name:`S. Iyer`,department:null,designation:null,companies:[{code:`1000`,name:`Indian Potash Limited`,roles:[`Initiator`],landing:{role:`INITIATOR`,route:`/landing/initiator`},workspaces:[{code:`INITIATOR`,name:`Initiator`,route:`/landing/initiator`}],lastWorkspace:null}]},Ne={title:`Auth/Company`,parameters:{layout:`fullscreen`,nextjs:{appDirectory:!0}}},Y={decorators:[G(J)],render:()=>(0,K.jsx)(R,{})},X={decorators:[G(Me)],render:()=>(0,K.jsx)(R,{})},Z={decorators:[e=>(b.setState({status:`signedIn`,user:{userId:``,employeeCode:`10234`,name:`R. Sharma`,companyCode:`1000`,financialYear:`2026-27`},landing:{role:`FINANCE`,route:`/landing/finance`}}),(0,K.jsx)(e,{})),G(J)],render:()=>(0,K.jsx)(V,{})},Q={decorators:[e=>(b.setState({status:`signedIn`,user:{userId:``,employeeCode:`10234`,name:`R. Sharma`,companyCode:`1000`,financialYear:`2026-27`,workspace:`INITIATOR`},landing:{role:`INITIATOR`,route:`/landing/initiator`}}),(0,K.jsx)(e,{})),G(J)],render:()=>(0,K.jsx)(V,{})},$={render:()=>(0,K.jsx)(ke,{route:`/landing/finance`})},Pe=[`SeveralCompanies`,`OneCompany`,`Opening`,`OpeningTwoWorkspaces`,`Placeholder`],Y.parameters={...Y.parameters,docs:{...Y.parameters?.docs,source:{originalSource:`{
  decorators: [withProfile(several)],
  render: () => <ChooseCompanyPage />
}`,...Y.parameters?.docs?.source},description:{story:`A user with two companies: the list starts on "Select a company" and the roles box appears after a choice.`,...Y.parameters?.docs?.description}}},X.parameters={...X.parameters,docs:{...X.parameters?.docs,source:{originalSource:`{
  decorators: [withProfile(one)],
  render: () => <ChooseCompanyPage />
}`,...X.parameters?.docs?.source},description:{story:`A user with one company: it is preselected and its roles are shown.`,...X.parameters?.docs?.description}}},Z.parameters={...Z.parameters,docs:{...Z.parameters?.docs,source:{originalSource:`{
  decorators: [Story => {
    useSessionStore.setState({
      status: 'signedIn',
      user: {
        userId: '',
        employeeCode: '10234',
        name: 'R. Sharma',
        companyCode: '1000',
        financialYear: '2026-27'
      },
      landing: {
        role: 'FINANCE',
        route: '/landing/finance'
      }
    });
    return <Story />;
  }, withProfile(several)],
  render: () => <LandingGate />
}`,...Z.parameters?.docs?.source},description:{story:`The Opening page of a user whose landing is the Finance Dashboard.`,...Z.parameters?.docs?.description}}},Q.parameters={...Q.parameters,docs:{...Q.parameters?.docs,source:{originalSource:`{
  decorators: [Story => {
    useSessionStore.setState({
      status: 'signedIn',
      user: {
        userId: '',
        employeeCode: '10234',
        name: 'R. Sharma',
        companyCode: '1000',
        financialYear: '2026-27',
        workspace: 'INITIATOR'
      },
      landing: {
        role: 'INITIATOR',
        route: '/landing/initiator'
      }
    });
    return <Story />;
  }, withProfile(several)],
  render: () => <LandingGate />
}`,...Q.parameters?.docs?.source},description:{story:`The Opening page of a two-role user (R. Sharma) on the first sign-in: it lists the other workspace and the first-sign-in note (EPIC-LGN-05).`,...Q.parameters?.docs?.description}}},$.parameters={...$.parameters,docs:{...$.parameters?.docs,source:{originalSource:`{
  render: () => <RoleDashboardPlaceholder route="/landing/finance" />
}`,...$.parameters?.docs?.source},description:{story:`The placeholder of a dashboard that is not built yet.`,...$.parameters?.docs?.description}}}})))()}Fe();export{X as OneCompany,Z as Opening,Q as OpeningTwoWorkspaces,$ as Placeholder,Y as SeveralCompanies,Pe as __namedExportsOrder,Ne as default};