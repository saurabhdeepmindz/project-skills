import{n as e}from"./rolldown-runtime-2s6bX4vc.js";import{a as t}from"./iframe-cIqYvEvn.js";import{i as n,r}from"./hf-B26zd8SP.js";import{n as i,t as a}from"./HfIcon-CxGBlHjD.js";function o(e,t){return t?e.allowed?l[e.scope??`COMPANY`]:`No access`:e.allowed?`On`:`Off`}function s({row:e}){let t=e.before.scope!==null||e.after.scope!==null;return(0,c.jsxs)(`tr`,{children:[(0,c.jsx)(`td`,{children:e.roleName}),(0,c.jsx)(`td`,{children:e.permissionLabel}),(0,c.jsx)(`td`,{children:o(e.before,t)}),(0,c.jsx)(`td`,{children:o(e.after,t)}),(0,c.jsx)(`td`,{className:`hf-num`,children:e.usersAffected})]})}var c,l;function u(){return(u=e((()=>{c=t(),l={OWN:`Own`,DEPARTMENT:`Department`,COMPANY:`Company`},s.__docgenInfo={description:`ChangeRow.

In plain words: one line of the review table: role, permission, the value before and after in words, and how many users it touches.`,methods:[],displayName:`ChangeRow`,props:{row:{required:!0,tsType:{name:`ReviewRow`},description:``}}}})))()}function d(){return(d=e((()=>{u()})))()}function f({warnings:e,confirmed:t,missing:n,onChange:i}){return e.length===0?null:(0,p.jsxs)(`div`,{role:`alert`,className:r(`alert warning`),"data-testid":`sensitive-warning`,style:{marginBottom:`var(--spacing-lg)`},children:[(0,p.jsx)(`span`,{children:(0,p.jsx)(a,{name:`alert`})}),(0,p.jsxs)(`div`,{children:[(0,p.jsx)(`ul`,{style:{margin:`0 0 var(--spacing-sm)`,paddingLeft:`var(--spacing-lg)`},children:e.map(e=>(0,p.jsx)(`li`,{children:e},e))}),(0,p.jsxs)(`label`,{className:r(`check`),children:[(0,p.jsx)(`input`,{id:`confirm-sensitive`,type:`checkbox`,checked:t,"aria-invalid":n||void 0,onChange:e=>i(e.target.checked)}),` I understand and confirm`]}),n&&!t&&(0,p.jsx)(`div`,{style:{color:`var(--text-error)`,fontSize:`var(--fs-1)`},children:`Confirm to continue`})]})]})}var p;function m(){return(m=e((()=>{p=t(),n(),i(),f.__docgenInfo={description:`SensitiveWarning.

In plain words: the warning alert of the review dialog (design HF-ADM-03): what is sensitive about the change, and a tick "I understand and confirm" that must be set to save.`,methods:[],displayName:`SensitiveWarning`,props:{warnings:{required:!0,tsType:{name:`Array`,elements:[{name:`string`}],raw:`string[]`},description:``},confirmed:{required:!0,tsType:{name:`boolean`},description:``},missing:{required:!0,tsType:{name:`boolean`},description:``},onChange:{required:!0,tsType:{name:`signature`,type:`function`,raw:`(confirmed: boolean) => void`,signature:{arguments:[{type:{name:`boolean`},name:`confirmed`}],return:{name:`void`}}},description:``}}}})))()}function h(){return(h=e((()=>{m()})))()}var g,_,v,y,b,x,S,C,w,T,E;function D(){return(D=e((()=>{g=t(),d(),h(),{expect:_,userEvent:v,within:y}=__STORYBOOK_MODULE_TEST__,b={roleId:`r1`,roleName:`Initiator`,permissionKey:`users.view`,permissionLabel:`View users`,before:{allowed:!1,scope:null},after:{allowed:!0,scope:null},usersAffected:12,sensitive:!1,changed:!0},x={...b,permissionKey:`proposals.view`,permissionLabel:`View proposals`,before:{allowed:!0,scope:`OWN`},after:{allowed:!0,scope:`COMPANY`}},S={title:`Permissions/ReviewChangesPanel`,component:f,parameters:{layout:`padded`},args:{warnings:[],confirmed:!1,missing:!1,onChange:()=>void 0}},C={render:()=>(0,g.jsxs)(`table`,{className:`table`,children:[(0,g.jsx)(`thead`,{children:(0,g.jsxs)(`tr`,{children:[(0,g.jsx)(`th`,{scope:`col`,children:`Role`}),(0,g.jsx)(`th`,{scope:`col`,children:`Permission`}),(0,g.jsx)(`th`,{scope:`col`,children:`Before`}),(0,g.jsx)(`th`,{scope:`col`,children:`After`}),(0,g.jsx)(`th`,{scope:`col`,children:`Users affected`})]})}),(0,g.jsxs)(`tbody`,{children:[(0,g.jsx)(s,{row:b}),(0,g.jsx)(s,{row:x})]})]}),play:async({canvasElement:e})=>{await _(y(e).getByRole(`row`,{name:/View proposals/})).toHaveTextContent(`OwnCompany`)}},w={args:{warnings:[`Manage users is a sensitive right and is being given to Initiator`]},play:async({canvasElement:e})=>{let t=y(e).getByLabelText(`I understand and confirm`);await v.click(t)}},T={args:{warnings:[`Manage users is a sensitive right and is being given to Initiator`],missing:!0}},E=[`Rows`,`WithWarning`,`ConfirmMissing`],C.parameters={...C.parameters,docs:{...C.parameters?.docs,source:{originalSource:`{
  render: () => <table className="table">\r
      <thead>\r
        <tr>\r
          <th scope="col">Role</th>\r
          <th scope="col">Permission</th>\r
          <th scope="col">Before</th>\r
          <th scope="col">After</th>\r
          <th scope="col">Users affected</th>\r
        </tr>\r
      </thead>\r
      <tbody>\r
        <ChangeRow row={row} />\r
        <ChangeRow row={scoped} />\r
      </tbody>\r
    </table>,
  play: async ({
    canvasElement
  }) => {
    await expect(within(canvasElement).getByRole('row', {
      name: /View proposals/
    })).toHaveTextContent('OwnCompany');
  }
}`,...C.parameters?.docs?.source}}},w.parameters={...w.parameters,docs:{...w.parameters?.docs,source:{originalSource:`{
  args: {
    warnings: ['Manage users is a sensitive right and is being given to Initiator']
  },
  play: async ({
    canvasElement
  }) => {
    const tick = within(canvasElement).getByLabelText('I understand and confirm');
    await userEvent.click(tick);
  }
}`,...w.parameters?.docs?.source}}},T.parameters={...T.parameters,docs:{...T.parameters?.docs,source:{originalSource:`{
  args: {
    warnings: ['Manage users is a sensitive right and is being given to Initiator'],
    missing: true
  }
}`,...T.parameters?.docs?.source}}}})))()}D();export{T as ConfirmMissing,C as Rows,w as WithWarning,E as __namedExportsOrder,S as default};