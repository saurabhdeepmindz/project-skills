import{n as e}from"./rolldown-runtime-2s6bX4vc.js";import{t}from"./react-C7Icd8fu.js";import{a as n}from"./iframe-cIqYvEvn.js";import{i as r,r as i}from"./hf-B26zd8SP.js";import{n as a,t as o}from"./HfIcon-CxGBlHjD.js";import{n as s,t as c}from"./useFocusTrap-CIbOGFlH.js";import{n as l,t as u}from"./AuthShell-voP_RnPI.js";import"./hf-overrides-CwV3mHdM.js";function d(){try{let e=Number(sessionStorage.getItem(`ams-idle-minutes`));return e>0?e:30}catch{return 30}}function f(){let e=d();return(0,p.jsx)(l,{helpEmail:`it.helpdesk@ipl.example`,children:(0,p.jsxs)(`div`,{"data-testid":`session-ended`,children:[(0,p.jsx)(`span`,{className:i(`big-ic warn`),children:(0,p.jsx)(o,{name:`clock`})}),(0,p.jsx)(`h1`,{children:`Your session has ended`}),(0,p.jsxs)(`p`,{className:i(`sub`),children:[`To protect IPL data, AMS signs you out after `,(0,p.jsxs)(`b`,{children:[e,` minutes`]}),` without activity. Changes you had not saved were not kept.`]}),(0,p.jsx)(`a`,{className:i(`btn btn-primary`),href:`/login?reason=expired`,"data-testid":`session-ended-sign-in`,children:`Sign in again`}),(0,p.jsx)(`p`,{className:i(`muted`),style:{fontSize:`var(--fs-1)`,margin:`var(--spacing-lg) 0 0`},children:`After you sign in, AMS opens your dashboard. Five minutes before the time-out, AMS warns you and lets you stay signed in.`})]})})}var p;function m(){return(m=e((()=>{p=n(),r(),a(),u(),f.__docgenInfo={description:`SessionEndedPage.

In plain words: The "session ended" page (LGN-12). Says the session has ended, why, and offers Sign in again.

@epic      EPIC-LGN-04
@story     US-LGN04-005
@subtask   ST-LGN04-005-FE-02
@workflow  UF-04
@screen    LGN-12
@ac        AC-US-LGN04-005-01, AC-US-LGN04-005-02
@lld       LLD-EPIC-LGN-04 v0.2 §6.1
@status    built`,methods:[],displayName:`SessionEndedPage`}})))()}function h(){return(h=e((()=>{m()})))()}function g(e){let{secondsLeft:t,totalSeconds:n,quietMinutes:r=25,onStay:a,onSignOut:o}=e,c=(0,v.useRef)(null);s(c);let l=Math.max(0,Math.min(100,Math.round(t/Math.max(n,1)*100)));return(0,_.jsx)(`div`,{className:`hf-scope`,children:(0,_.jsx)(`div`,{ref:c,tabIndex:-1,className:i(`scrim open`),role:`alertdialog`,"aria-modal":`true`,"aria-labelledby":`session-warning-title`,"data-testid":`session-warning`,children:(0,_.jsxs)(`div`,{className:i(`modal`),children:[(0,_.jsx)(`div`,{className:i(`modal-head`),children:(0,_.jsx)(`h2`,{id:`session-warning-title`,children:`Are you still there?`})}),(0,_.jsxs)(`div`,{className:i(`modal-body`),children:[(0,_.jsxs)(`p`,{style:{margin:`0 0 var(--spacing-md)`},children:[`You will be signed out in `,(0,_.jsx)(`b`,{className:i(`mono`),children:y(t)}),` because there has been no activity for `,r,` minutes.`]}),(0,_.jsx)(`div`,{className:i(`bar warn`),style:{height:8},children:(0,_.jsx)(`i`,{style:{width:`${l}%`}})})]}),(0,_.jsxs)(`div`,{className:i(`modal-foot`),children:[(0,_.jsx)(`button`,{className:i(`btn btn-outline`),type:`button`,onClick:o,"data-testid":`session-sign-out-now`,children:`Sign out now`}),(0,_.jsx)(`button`,{className:i(`btn btn-primary`),type:`button`,onClick:a,autoFocus:!0,"data-testid":`session-stay`,children:`Stay signed in`})]})]})})})}var _,v,y;function b(){return(b=e((()=>{_=n(),v=t(),r(),c(),y=e=>`${String(Math.floor(e/60)).padStart(2,`0`)}:${String(e%60).padStart(2,`0`)}`,g.__docgenInfo={description:`SessionWarningDialog.

In plain words: the dialog that shows five minutes before the session ends. Focus is on Stay signed in; the dialog is announced to screen readers.

@epic      EPIC-LGN-04
@story     US-LGN04-004
@subtask   ST-LGN04-004-FE-02
@workflow  UF-04
@screen    LGN-12
@ac        AC-US-LGN04-004-01, AC-US-LGN04-004-03
@lld       LLD-EPIC-LGN-04 v0.2 §6.1
@status    built

@param props.secondsLeft Seconds until the session ends
@param props.totalSeconds The warning time, for the bar
@param props.quietMinutes Minutes without activity so far (default 25)
@param props.onStay Stay signed in
@param props.onSignOut Sign out now`,methods:[],displayName:`SessionWarningDialog`,props:{secondsLeft:{required:!0,tsType:{name:`number`},description:``},totalSeconds:{required:!0,tsType:{name:`number`},description:``},quietMinutes:{required:!1,tsType:{name:`number`},description:``},onStay:{required:!0,tsType:{name:`signature`,type:`function`,raw:`() => void`,signature:{arguments:[],return:{name:`void`}}},description:``},onSignOut:{required:!0,tsType:{name:`signature`,type:`function`,raw:`() => void`,signature:{arguments:[],return:{name:`void`}}},description:``}}}})))()}function x(){return(x=e((()=>{b()})))()}function S(){return(0,C.jsx)(l,{helpEmail:`it.helpdesk@ipl.example`,children:(0,C.jsxs)(`div`,{"data-testid":`signed-out`,children:[(0,C.jsx)(`span`,{className:i(`big-ic ok`),children:(0,C.jsx)(o,{name:`logout`})}),(0,C.jsx)(`h1`,{children:`You have signed out`}),(0,C.jsx)(`p`,{className:i(`sub`),children:`Your AMS session has ended on this device.`}),(0,C.jsxs)(`div`,{className:i(`alert info`),style:{marginBottom:`var(--spacing-xl)`},children:[(0,C.jsx)(`span`,{className:i(`ic`),children:(0,C.jsx)(o,{name:`info`})}),(0,C.jsxs)(`div`,{children:[(0,C.jsx)(`b`,{children:`On a shared computer?`}),`Close the browser too. If you used IPL single sign-on, you may still be signed in to other IPL applications.`]})]}),(0,C.jsx)(`a`,{className:i(`btn btn-primary`),href:`/login?reason=signedout`,"data-testid":`signed-out-sign-in`,children:`Sign in again`})]})})}var C;function w(){return(w=e((()=>{C=n(),r(),a(),u(),S.__docgenInfo={description:`SignedOutPage.

In plain words: The "signed out" page (LGN-13). Says the session has ended on this device and gives the shared-computer tip.

@epic      EPIC-LGN-04
@story     US-LGN04-006
@subtask   ST-LGN04-006-FE-02
@workflow  UF-04
@screen    LGN-13
@ac        AC-US-LGN04-006-01
@lld       LLD-EPIC-LGN-04 v0.2 §6.1
@status    built`,methods:[],displayName:`SignedOutPage`}})))()}function T(){return(T=e((()=>{w()})))()}var E,D,O,k,A,j,M,N;function P(){return(P=e((()=>{E=n(),h(),x(),T(),{expect:D,within:O}=__STORYBOOK_MODULE_TEST__,k={title:`Auth/Session`,parameters:{layout:`fullscreen`,nextjs:{appDirectory:!0}}},A={render:()=>(0,E.jsx)(f,{}),play:async({canvasElement:e})=>{await D(O(e).getByTestId(`session-ended`)).toHaveTextContent(`Your session has ended`)}},j={render:()=>(0,E.jsx)(S,{}),play:async({canvasElement:e})=>{await D(O(e).getByTestId(`signed-out`)).toHaveTextContent(`You have signed out`)}},M={render:()=>(0,E.jsx)(g,{secondsLeft:299,totalSeconds:300,onStay:()=>void 0,onSignOut:()=>void 0}),play:async({canvasElement:e})=>{await D(O(e).getByRole(`alertdialog`)).toHaveTextContent(`04:59`)}},N=[`SessionEnded`,`SignedOut`,`Warning`],A.parameters={...A.parameters,docs:{...A.parameters?.docs,source:{originalSource:`{
  render: () => <SessionEndedPage />,
  play: async ({
    canvasElement
  }) => {
    await expect(within(canvasElement).getByTestId('session-ended')).toHaveTextContent('Your session has ended');
  }
}`,...A.parameters?.docs?.source},description:{story:`LGN-12: the session has ended after the idle time.`,...A.parameters?.docs?.description}}},j.parameters={...j.parameters,docs:{...j.parameters?.docs,source:{originalSource:`{
  render: () => <SignedOutPage />,
  play: async ({
    canvasElement
  }) => {
    await expect(within(canvasElement).getByTestId('signed-out')).toHaveTextContent('You have signed out');
  }
}`,...j.parameters?.docs?.source},description:{story:`LGN-13: the user signed out.`,...j.parameters?.docs?.description}}},M.parameters={...M.parameters,docs:{...M.parameters?.docs,source:{originalSource:`{
  render: () => <SessionWarningDialog secondsLeft={299} totalSeconds={300} onStay={() => undefined} onSignOut={() => undefined} />,
  play: async ({
    canvasElement
  }) => {
    await expect(within(canvasElement).getByRole('alertdialog')).toHaveTextContent('04:59');
  }
}`,...M.parameters?.docs?.source},description:{story:`LGN-12, state "Warning": five minutes left.`,...M.parameters?.docs?.description}}}})))()}P();export{A as SessionEnded,j as SignedOut,M as Warning,N as __namedExportsOrder,k as default};