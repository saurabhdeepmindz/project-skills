import{n as e}from"./rolldown-runtime-2s6bX4vc.js";import{t}from"./react-C7Icd8fu.js";import{a as n}from"./iframe-cIqYvEvn.js";import{_ as r,f as i,g as a,m as o,p as s}from"./api-client-T7-tp4V6.js";import{i as c,r as l,t as u}from"./hf-B26zd8SP.js";import{n as d,t as f}from"./HfIcon-CxGBlHjD.js";import{n as p,t as ee}from"./useQuery-Bn9aZ5h0.js";import{D as te,E as ne,n as re,t as ie}from"./queryClient-CK5G7QNO.js";import{n as ae,t as oe}from"./useMutation-DTJEwjqy.js";import{i as se,n as ce,r as m,t as le}from"./usePublicConfig-LFDsVPvc.js";import{n as ue,t as de}from"./AuthShell-voP_RnPI.js";import"./hf-overrides-CwV3mHdM.js";import{a as fe,i as pe,n as me,r as he,t as ge}from"./zod-DcNV4Bpv.js";async function _e(e){try{return(await m.post(`/auth/password/forgot`,e)).data.data}catch(e){throw r(e)}}async function ve(e){try{return(await m.get(`/auth/password/reset/${encodeURIComponent(e)}`)).data.data}catch(e){throw r(e)}}async function ye(e){try{await m.post(`/auth/password/reset`,e)}catch(e){throw r(e)}}function be(){return(be=e((()=>{a(),se()})))()}function xe(){return ae({mutationFn:e=>_e(e)})}function Se(e){return p({queryKey:[`reset-link`,e],queryFn:()=>ve(e),retry:(e,t)=>t.status!==410&&e<2,staleTime:1/0})}function Ce(){return ae({mutationFn:e=>ye(e)})}function h(){return(h=e((()=>{oe(),ee(),be()})))()}function we(e){let[t=``,n=``]=e.trim().split(`@`);return`${t.slice(0,2)}***@${n}`}function Te(e){if(e<60)return`${e} second${e===1?``:`s`}`;let t=Math.ceil(e/60);return`${t} minute${t===1?``:`s`}`}function g(e){return e.text?(0,_.jsxs)(`span`,{className:l(`err`),"data-testid":e.id,children:[(0,_.jsx)(`span`,{children:(0,_.jsx)(f,{name:`alertC`})}),(0,_.jsx)(`span`,{children:e.text})]}):null}function Ee(e){let t=e.error.status===429,n=Number(e.error.details.retryAfterSeconds??60);return(0,_.jsxs)(`div`,{className:l(`alert warning`),role:`alert`,style:{marginBottom:`var(--spacing-lg)`},"data-testid":t?`forgot-wait`:`forgot-failed`,children:[(0,_.jsx)(`span`,{children:(0,_.jsx)(f,{name:`alert`})}),(0,_.jsx)(`div`,{children:t?`Too many requests. Try again in ${Te(n)}.`:`We could not send the request. Check your connection and try again.`})]})}function De(e){let t=xe(),{register:n,handleSubmit:r,formState:{errors:i}}=pe({resolver:me(Ae),defaultValues:{employeeCode:``,email:``}}),a=r(n=>t.mutate(n,{onSuccess:t=>e.onSent(n,t.retryAfterSeconds)}));return(0,_.jsxs)(`div`,{"data-testid":`forgot-request`,children:[(0,_.jsxs)(`a`,{className:l(`btn btn-text sm inline`),href:`/login`,style:{paddingLeft:0,marginBottom:`var(--spacing-md)`},children:[(0,_.jsx)(f,{name:`chevL`}),`Back to sign in`]}),(0,_.jsx)(`h1`,{children:`Reset your password`}),(0,_.jsx)(`p`,{className:l(`sub`),children:`For AMS password accounts. Enter your employee code and official e-mail; we will send a link to set a new password.`}),(0,_.jsxs)(`div`,{className:l(`alert info`),style:{marginBottom:`var(--spacing-lg)`},"data-testid":`forgot-sso-note`,children:[(0,_.jsx)(`span`,{children:(0,_.jsx)(f,{name:`info`})}),(0,_.jsxs)(`div`,{children:[`If you sign in with `,(0,_.jsx)(`b`,{children:`IPL single sign-on`}),`, your password is your IPL network password — reset it through the IT team.`]})]}),t.error&&(0,_.jsx)(Ee,{error:t.error}),(0,_.jsxs)(`form`,{method:`post`,onSubmit:a,noValidate:!0,"aria-label":`Ask for a reset link`,children:[(0,_.jsxs)(`div`,{className:l(`field`,i.employeeCode&&`invalid`),children:[(0,_.jsxs)(`label`,{htmlFor:`code`,children:[`Employee code`,(0,_.jsx)(`span`,{className:l(`req`),children:`*`})]}),(0,_.jsx)(`input`,{id:`code`,className:l(`input mono`),inputMode:`numeric`,maxLength:5,placeholder:`e.g. 10002`,"data-testid":`forgot-code`,...n(`employeeCode`)}),(0,_.jsx)(g,{id:`forgot-error-code`,text:i.employeeCode?.message})]}),(0,_.jsxs)(`div`,{className:l(`field`,i.email&&`invalid`),children:[(0,_.jsxs)(`label`,{htmlFor:`mail`,children:[`Official e-mail`,(0,_.jsx)(`span`,{className:l(`req`),children:`*`})]}),(0,_.jsx)(`input`,{id:`mail`,className:l(`input`),type:`email`,placeholder:`name@ipl.example`,"data-testid":`forgot-email`,...n(`email`)}),(0,_.jsx)(g,{id:`forgot-error-email`,text:i.email?.message})]}),(0,_.jsx)(`button`,{className:l(`btn btn-primary`),type:`submit`,disabled:t.isPending,"data-testid":`forgot-submit`,children:t.isPending?`Sending…`:`Send reset link`})]})]})}function Oe(e){let[t,n]=(0,v.useState)(e.wait),[r,i]=(0,v.useState)(!1);return(0,v.useEffect)(()=>{if(t<=0)return;let e=setTimeout(()=>n(t-1),1e3);return()=>clearTimeout(e)},[t]),(0,_.jsxs)(`div`,{"data-testid":`forgot-sent`,children:[(0,_.jsx)(`span`,{className:l(`big-ic`),children:(0,_.jsx)(f,{name:`mail`})}),(0,_.jsx)(`h1`,{children:`Check your e-mail`}),(0,_.jsxs)(`p`,{className:l(`sub`),children:[`If the employee code and e-mail match an AMS password account, we have sent a link to`,` `,(0,_.jsx)(`b`,{id:`mk`,"data-testid":`forgot-masked`,children:we(e.values.email)}),`. The link works once and expires in `,(0,_.jsx)(`b`,{children:`30 minutes`}),`.`]}),(0,_.jsxs)(`div`,{className:l(`alert info`),style:{marginBottom:`var(--spacing-lg)`},role:`status`,children:[(0,_.jsx)(`span`,{children:(0,_.jsx)(f,{name:`info`})}),(0,_.jsxs)(`div`,{children:[r?`Link sent again. The earlier link no longer works. `:``,`Not in your inbox? Check junk mail. You can ask for a new link after `,(0,_.jsx)(`b`,{"data-testid":`forgot-countdown`,children:t}),` seconds.`]})]}),(0,_.jsxs)(`div`,{style:{display:`grid`,gap:`var(--spacing-md)`},children:[(0,_.jsx)(`button`,{className:l(`btn btn-outline`),type:`button`,disabled:t>0,onClick:async()=>{n(await e.onResend()),i(!0)},"data-testid":`forgot-resend`,children:`Send the link again`}),(0,_.jsx)(`a`,{className:l(`btn btn-text`),href:`/login`,children:`Back to sign in`})]})]})}function ke(){let{data:e}=ce(),t=xe(),[n,r]=(0,v.useState)();return(0,_.jsx)(ue,{helpEmail:e?.helpdesk.email??`it.helpdesk@ipl.example`,children:n?(0,_.jsx)(Oe,{values:n.values,wait:n.wait,onResend:async()=>(await t.mutateAsync(n.values)).retryAfterSeconds}):(0,_.jsx)(De,{onSent:(e,t)=>r({values:e,wait:t})})})}var _,v,Ae;function je(){return(je=e((()=>{_=n(),v=t(),ge(),he(),i(),c(),d(),le(),h(),de(),Ae=s({employeeCode:o().regex(/^\d{5}$/,`Enter your 5-digit employee code`),email:o().min(1,`Enter your official e-mail`).email(`Enter a valid e-mail address`)}),ke.__docgenInfo={description:`ForgotPasswordPage.

In plain words: LGN-04 (employee code and official e-mail, note for single sign-on users) and LGN-05 (Check your e-mail with the masked address, the 30-minute note and a resend button that waits for the time the server gives).

@epic      EPIC-LGN-02
@story     US-LGN02-006
@subtask   ST-LGN02-006-FE-02
@workflow  UF-02
@screen    LGN-04, LGN-05
@contract  API-PWD-01
@ac        AC-US-LGN02-006-01, AC-US-LGN02-006-02, AC-US-LGN02-006-03, AC-US-LGN02-006-04, AC-US-LGN02-006-05
@lld       LLD-EPIC-LGN-02 v0.6 §6.2`,methods:[],displayName:`ForgotPasswordPage`}})))()}function y(){return(y=e((()=>{je()})))()}function b(){return(0,x.jsxs)(`div`,{"data-testid":`link-expired`,children:[(0,x.jsx)(`span`,{className:l(`big-ic warn`),children:(0,x.jsx)(f,{name:`clock`})}),(0,x.jsx)(`h1`,{children:`This link has expired`}),(0,x.jsx)(`p`,{className:l(`sub`),children:`Reset links work once and only for 30 minutes. Ask for a new link — it only takes a moment.`}),(0,x.jsxs)(`div`,{style:{display:`grid`,gap:`var(--spacing-md)`},children:[(0,x.jsx)(`a`,{className:l(`btn btn-primary`),href:`/forgot-password`,"data-testid":`ask-new-link`,children:`Ask for a new link`}),(0,x.jsx)(`a`,{className:l(`btn btn-text`),href:`/login`,children:`Back to sign in`})]})]})}var x;function S(){return(S=e((()=>{x=n(),c(),d(),b.__docgenInfo={description:`LinkExpiredPage.

In plain words: LGN-06 expired

@epic      EPIC-LGN-02
@story     US-LGN02-007
@subtask   ST-LGN02-007-FE-02
@workflow  UF-02
@screen    LGN-06
@ac        AC-US-LGN02-007-03
@lld       LLD-EPIC-LGN-02 v0.5 §6.2
@status    built

@returns nothing`,methods:[],displayName:`LinkExpiredPage`}})))()}function C(){return(C=e((()=>{S()})))()}function w(){return(0,T.jsxs)(`div`,{"data-testid":`password-changed`,children:[(0,T.jsx)(`span`,{className:l(`big-ic ok`),children:(0,T.jsx)(f,{name:`checkC`})}),(0,T.jsx)(`h1`,{children:`Password changed`}),(0,T.jsx)(`p`,{className:l(`sub`),children:`Your new password works from now on. For safety, you have been signed out of AMS on other devices.`}),(0,T.jsx)(`a`,{className:l(`btn btn-primary`),href:`/login?reason=reset`,"data-testid":`password-changed-sign-in`,children:`Sign in`})]})}var T;function E(){return(E=e((()=>{T=n(),c(),d(),w.__docgenInfo={description:`PasswordChangedPage.

In plain words: LGN-07

@epic      EPIC-LGN-02
@story     US-LGN02-007
@subtask   ST-LGN02-007-FE-02
@workflow  UF-02
@screen    LGN-07
@ac        AC-US-LGN02-007-04
@lld       LLD-EPIC-LGN-02 v0.5 §6.2
@status    built

@returns nothing`,methods:[],displayName:`PasswordChangedPage`}})))()}function D(){return(D=e((()=>{E()})))()}function O(e){return[{id:`length`,label:`At least 8 characters`,met:e.length>=8},{id:`upper`,label:`An upper-case letter (A–Z)`,met:/[A-Z]/.test(e)},{id:`lower`,label:`A lower-case letter (a–z)`,met:/[a-z]/.test(e)},{id:`number`,label:`A number (0–9)`,met:/\d/.test(e)},{id:`symbol`,label:`A symbol, for example @ # $ %`,met:/[^A-Za-z0-9]/.test(e)}]}var Me;function k(){return(k=e((()=>{i(),Me=s({newPassword:o().max(128),confirm:o().max(128)}).superRefine((e,t)=>{let n=O(e.newPassword).filter(e=>!e.met);n.length&&t.addIssue({code:`custom`,path:[`newPassword`],message:`The password does not meet: ${n.map(e=>e.label.toLowerCase()).join(`; `)}.`}),e.confirm!==e.newPassword&&t.addIssue({code:`custom`,path:[`confirm`],message:`The two passwords do not match.`})}),s({temporaryPassword:o().min(1,`Enter the temporary password from the e-mail`).max(128),newPassword:o().max(128),confirm:o().max(128)}).superRefine((e,t)=>{let n=O(e.newPassword).filter(e=>!e.met);n.length?t.addIssue({code:`custom`,path:[`newPassword`],message:`The password does not meet: ${n.map(e=>e.label.toLowerCase()).join(`; `)}.`}):e.newPassword===e.temporaryPassword&&t.addIssue({code:`custom`,path:[`newPassword`],message:`Choose a password different from the temporary one.`}),e.confirm!==e.newPassword&&t.addIssue({code:`custom`,path:[`confirm`],message:`The two passwords do not match.`})})})))()}function A(e){let t=e.password.length>0;return(0,j.jsxs)(`ul`,{className:l(`rules`),id:`rl`,"aria-live":`polite`,"data-testid":`password-rules`,children:[O(e.password).map(e=>(0,j.jsx)(`li`,{className:l(e.met?`ok`:t&&`bad`),"data-testid":`rule-${e.id}`,"data-met":e.met,children:e.label},e.id)),(0,j.jsx)(`li`,{className:l(e.reused&&`bad`),"data-testid":`rule-history`,"data-met":!e.reused,children:`Not one of your last 3 passwords`})]})}var j;function Ne(){return(Ne=e((()=>{j=n(),c(),k(),A.__docgenInfo={description:`PasswordRules.

In plain words: rules list

@epic      EPIC-LGN-02
@story     US-LGN02-007
@subtask   ST-LGN02-007-FE-02
@workflow  UF-02
@screen    LGN-06
@ac        AC-US-LGN02-007-01
@lld       LLD-EPIC-LGN-02 v0.5 §6.2
@status    built

@returns nothing`,methods:[],displayName:`PasswordRules`,props:{password:{required:!0,tsType:{name:`string`},description:``},reused:{required:!1,tsType:{name:`boolean`},description:``}}}})))()}function M(){return(M=e((()=>{Ne()})))()}function N(e){return(0,F.jsxs)(`div`,{className:l(`pw`),children:[(0,F.jsx)(`input`,{id:e.id,className:l(`input`),type:e.show?`text`:`password`,autoComplete:e.autoComplete??`new-password`,"data-testid":e.testId,...e.field}),(0,F.jsx)(`button`,{className:l(`eye`),type:`button`,"aria-label":e.show?`Hide password`:`Show password`,"aria-pressed":e.show,onClick:e.onToggle,children:e.show?`Hide`:`Show`})]})}function P(e){return e.text?(0,F.jsxs)(`span`,{className:l(`err`),"data-testid":e.id,children:[(0,F.jsx)(`span`,{children:(0,F.jsx)(f,{name:`alertC`})}),(0,F.jsx)(`span`,{children:e.text})]}):null}var F;function Pe(){return(Pe=e((()=>{F=n(),c(),d(),N.__docgenInfo={description:`One password field of the design: the box with Show inside it.`,methods:[],displayName:`PasswordBox`,props:{id:{required:!0,tsType:{name:`string`},description:``},testId:{required:!0,tsType:{name:`string`},description:``},show:{required:!0,tsType:{name:`boolean`},description:``},onToggle:{required:!0,tsType:{name:`signature`,type:`function`,raw:`() => void`,signature:{arguments:[],return:{name:`void`}}},description:``},field:{required:!0,tsType:{name:`object`},description:``},autoComplete:{required:!1,tsType:{name:`string`},description:``}}},P.__docgenInfo={description:`The message line under a field; nothing when there is no text.`,methods:[],displayName:`FieldError`,props:{id:{required:!0,tsType:{name:`string`},description:``},text:{required:!1,tsType:{name:`string`},description:``}}}})))()}function Fe(){return(Fe=e((()=>{Pe()})))()}function I(e){let t=O(e.password),n=t.filter(e=>e.met).length,r=n<4?`var(--danger-default)`:n<t.length?`var(--secondary-400)`:`var(--success-default)`;return(0,L.jsxs)(`div`,{className:l(`meter`),"data-testid":`strength-bar`,"data-met":n,children:[(0,L.jsx)(`i`,{style:{width:`${n/t.length*100}%`,background:r}}),(0,L.jsxs)(`span`,{className:l(`sr-only`),"data-testid":`strength-label`,children:[`Password strength: `,Ie[n]]})]})}var L,Ie;function R(){return(R=e((()=>{L=n(),c(),k(),Ie=[`Too short`,`Very weak`,`Weak`,`Fair`,`Good`,`Strong`],I.__docgenInfo={description:`StrengthBar.

In plain words: strength bar

@epic      EPIC-LGN-02
@story     US-LGN02-007
@subtask   ST-LGN02-007-FE-02
@workflow  UF-02
@screen    LGN-06
@ac        AC-US-LGN02-007-01
@lld       LLD-EPIC-LGN-02 v0.5 §6.2
@status    built

@returns nothing`,methods:[],displayName:`StrengthBar`,props:{password:{required:!0,tsType:{name:`string`},description:``}}}})))()}function z(){return(z=e((()=>{R()})))()}function Le(e){if(e&&e.status!==410)return e.code===`PASSWORD_REUSED`||e.code===`PASSWORD_POLICY`?Object.values(e.fields)[0]??e.message:`We could not save the password. Check your connection and try again.`}function Re(e){let t=Ce(),[n,r]=(0,H.useState)({np:!1,cp:!1}),{register:i,handleSubmit:a,control:o,formState:{errors:s,isValid:c,dirtyFields:u}}=pe({resolver:me(Me),mode:`onChange`,defaultValues:{newPassword:``,confirm:``}}),d=fe({control:o,name:`newPassword`}),f=a(n=>t.mutate({token:e.token,newPassword:n.newPassword},{onSuccess:e.onDone,onError:t=>t.status===410&&e.onExpired()})),p=t.error?.code===`PASSWORD_REUSED`;return(0,V.jsxs)(`form`,{method:`post`,onSubmit:f,noValidate:!0,"aria-label":`Set a new password`,children:[(0,V.jsxs)(`div`,{className:l(`field`,(p||t.error)&&`invalid`),children:[(0,V.jsxs)(`label`,{htmlFor:`np`,children:[`New password`,(0,V.jsx)(`span`,{className:l(`req`),children:`*`})]}),(0,V.jsx)(N,{id:`np`,testId:`set-new`,show:n.np,onToggle:()=>r({...n,np:!n.np}),field:i(`newPassword`)}),(0,V.jsx)(I,{password:d}),(0,V.jsx)(A,{password:d,reused:p}),(0,V.jsx)(P,{id:`set-error`,text:Le(t.error)})]}),(0,V.jsxs)(`div`,{className:l(`field`,s.confirm&&u.confirm&&`invalid`),children:[(0,V.jsxs)(`label`,{htmlFor:`cp`,children:[`Confirm new password`,(0,V.jsx)(`span`,{className:l(`req`),children:`*`})]}),(0,V.jsx)(N,{id:`cp`,testId:`set-confirm`,show:n.cp,onToggle:()=>r({...n,cp:!n.cp}),field:i(`confirm`)}),(0,V.jsx)(P,{id:`set-error-confirm`,text:u.confirm?s.confirm?.message:void 0})]}),(0,V.jsx)(`button`,{id:`go`,className:l(`btn btn-primary`),type:`submit`,disabled:!c||t.isPending,"data-testid":`set-submit`,children:t.isPending?`Saving…`:`Change password`})]})}function B(e){let{data:t}=ce(),n=Se(e.token),[r,i]=(0,H.useState)(`form`),a=!e.token||r===`expired`||n.error?.status===410,o=(0,V.jsx)(`div`,{"aria-busy":`true`,"data-testid":`set-checking`});return a?o=(0,V.jsx)(b,{}):r===`done`?o=(0,V.jsx)(w,{}):n.isError?o=(0,V.jsx)(`p`,{"data-testid":`set-link-failed`,children:`We could not check the link. Check your connection and try again.`}):n.isSuccess&&(o=(0,V.jsxs)(`div`,{"data-testid":`set-password-page`,children:[(0,V.jsx)(`h1`,{children:`Set a new password`}),(0,V.jsx)(`p`,{className:l(`sub`),children:`Choose a password you have not used before.`}),(0,V.jsx)(Re,{token:e.token,onDone:()=>i(`done`),onExpired:()=>i(`expired`)})]})),(0,V.jsx)(ue,{helpEmail:t?.helpdesk.email??`it.helpdesk@ipl.example`,children:o})}var V,H;function ze(){return(ze=e((()=>{V=n(),H=t(),ge(),he(),c(),le(),h(),k(),de(),C(),D(),Fe(),M(),z(),B.__docgenInfo={description:`SetPasswordPage.

In plain words: LGN-06 and LGN-07

@epic      EPIC-LGN-02
@story     US-LGN02-007
@subtask   ST-LGN02-007-FE-02
@workflow  UF-02
@screen    LGN-06, LGN-07
@contract  API-PWD-02, API-PWD-03
@ac        AC-US-LGN02-007-01, AC-US-LGN02-007-02, AC-US-LGN02-007-03, AC-US-LGN02-007-04
@lld       LLD-EPIC-LGN-02 v0.6 §6.2
@status    built

@returns nothing`,methods:[],displayName:`SetPasswordPage`,props:{token:{required:!0,tsType:{name:`string`},description:``}}}})))()}function Be(){return(Be=e((()=>{ze()})))()}function Ve(e){let t=new ie({defaultOptions:{queries:{retry:!1}}});return t.setQueryData([`auth.publicConfig`],He),t.setQueryData([`reset-link`,`tok-1`],{valid:!0,maskedEmail:`k.***@ipl.example`}),(0,U.jsx)(ne,{client:t,children:(0,U.jsx)(e,{})})}var U,He,W,Ue,G,K,q,J,Y,X,Z,Q,$,We;function Ge(){return(Ge=e((()=>{U=n(),re(),te(),y(),C(),D(),M(),Be(),z(),c(),He={ssoAvailable:!0,idpMode:`saml`,helpdesk:{phone:`+91 11 2345 6789`,email:`it@ipl.example`,hours:`Mon-Sat 9-18`,placeholder:!1}},W=e=>(0,U.jsx)(`div`,{className:u,style:{maxWidth:420,padding:24},children:e}),Ue={title:`Auth/Passwords`,decorators:[Ve],parameters:{layout:`fullscreen`,nextjs:{appDirectory:!0}}},G={render:()=>(0,U.jsx)(ke,{})},K={render:()=>(0,U.jsx)(B,{token:`tok-1`})},q={render:()=>(0,U.jsx)(B,{token:``})},J={render:()=>W((0,U.jsx)(b,{}))},Y={render:()=>W((0,U.jsx)(w,{}))},X={render:()=>W((0,U.jsxs)(U.Fragment,{children:[(0,U.jsx)(I,{password:``}),(0,U.jsx)(A,{password:``})]}))},Z={render:()=>W((0,U.jsxs)(U.Fragment,{children:[(0,U.jsx)(I,{password:`abc12`}),(0,U.jsx)(A,{password:`abc12`})]}))},Q={render:()=>W((0,U.jsxs)(U.Fragment,{children:[(0,U.jsx)(I,{password:`Abcdefg1@`}),(0,U.jsx)(A,{password:`Abcdefg1@`})]}))},$={render:()=>W((0,U.jsxs)(U.Fragment,{children:[(0,U.jsx)(I,{password:`Abcdefg1@`}),(0,U.jsx)(A,{password:`Abcdefg1@`,reused:!0})]}))},We=[`RequestLink`,`SetPasswordEmpty`,`LinkExpired`,`LinkExpiredCard`,`PasswordChangedCard`,`RulesNothingTyped`,`RulesPartlyMet`,`RulesAllMet`,`RulesReusedPassword`],G.parameters={...G.parameters,docs:{...G.parameters?.docs,source:{originalSource:`{
  render: () => <ForgotPasswordPage />
}`,...G.parameters?.docs?.source}}},K.parameters={...K.parameters,docs:{...K.parameters?.docs,source:{originalSource:`{
  render: () => <SetPasswordPage token="tok-1" />
}`,...K.parameters?.docs?.source}}},q.parameters={...q.parameters,docs:{...q.parameters?.docs,source:{originalSource:`{
  render: () => <SetPasswordPage token="" />
}`,...q.parameters?.docs?.source}}},J.parameters={...J.parameters,docs:{...J.parameters?.docs,source:{originalSource:`{
  render: () => card(<LinkExpiredPage />)
}`,...J.parameters?.docs?.source}}},Y.parameters={...Y.parameters,docs:{...Y.parameters?.docs,source:{originalSource:`{
  render: () => card(<PasswordChangedPage />)
}`,...Y.parameters?.docs?.source}}},X.parameters={...X.parameters,docs:{...X.parameters?.docs,source:{originalSource:`{
  render: () => card(<>\r
        <StrengthBar password="" />\r
        <PasswordRules password="" />\r
      </>)
}`,...X.parameters?.docs?.source}}},Z.parameters={...Z.parameters,docs:{...Z.parameters?.docs,source:{originalSource:`{
  render: () => card(<>\r
        <StrengthBar password="abc12" />\r
        <PasswordRules password="abc12" />\r
      </>)
}`,...Z.parameters?.docs?.source}}},Q.parameters={...Q.parameters,docs:{...Q.parameters?.docs,source:{originalSource:`{
  render: () => card(<>\r
        <StrengthBar password="Abcdefg1@" />\r
        <PasswordRules password="Abcdefg1@" />\r
      </>)
}`,...Q.parameters?.docs?.source}}},$.parameters={...$.parameters,docs:{...$.parameters?.docs,source:{originalSource:`{
  render: () => card(<>\r
        <StrengthBar password="Abcdefg1@" />\r
        <PasswordRules password="Abcdefg1@" reused />\r
      </>)
}`,...$.parameters?.docs?.source}}}})))()}Ge();export{q as LinkExpired,J as LinkExpiredCard,Y as PasswordChangedCard,G as RequestLink,Q as RulesAllMet,X as RulesNothingTyped,Z as RulesPartlyMet,$ as RulesReusedPassword,K as SetPasswordEmpty,We as __namedExportsOrder,Ue as default};