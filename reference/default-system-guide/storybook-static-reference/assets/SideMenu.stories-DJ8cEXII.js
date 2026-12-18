import{n as e}from"./rolldown-runtime-2s6bX4vc.js";import{a as t}from"./iframe-cIqYvEvn.js";import{n,t as r}from"./utils-D4uDhMVn.js";import{n as i,t as a}from"./addressMap-BvZhsCUu.js";import{n as o,t as s}from"./link-DokTIgdx.js";function c({activeKey:e}){return(0,l.jsxs)(`nav`,{"aria-label":`Administration`,className:`border-end bg-white p-3`,"data-testid":`layout-menu`,children:[(0,l.jsx)(`p`,{className:`text-uppercase small text-body-secondary mb-2`,children:`Administration`}),(0,l.jsx)(`ul`,{className:`nav flex-column`,children:u.map(t=>(0,l.jsx)(`li`,{className:r(`nav-item`,t.sub&&`ps-3`),children:t.href?(0,l.jsx)(o,{href:t.href,className:r(`nav-link`,t.key===e&&`active fw-bold`),"aria-current":t.key===e?`page`:void 0,children:t.label}):(0,l.jsxs)(`span`,{className:`nav-link disabled`,"aria-disabled":`true`,children:[(0,l.jsx)(`span`,{children:t.label}),(0,l.jsx)(`span`,{className:`visually-hidden`,children:` (coming later)`})]})},t.key))})]})}var l,u;function d(){return(d=e((()=>{l=t(),s(),n(),i(),u=[{key:`dashboard`,label:`Admin Dashboard`},{key:`access`,label:`User & Access Management`},{key:`users`,label:`User Management`,href:a.userList,sub:!0},{key:`roles`,label:`Role Management`,href:a.roleList,sub:!0},{key:`permissions`,label:`Permission Management`,href:a.permissions,sub:!0},{key:`masters`,label:`Master Data Management`},{key:`workflow`,label:`Workflow Management`},{key:`sla`,label:`SLA & Escalation Management`},{key:`notifications`,label:`Notification Management`},{key:`delegation`,label:`Delegation Management`},{key:`audit`,label:`Audit & Compliance`},{key:`reports`,label:`Reports & Analytics`}],c.__docgenInfo={description:`Side menu. In plain words: the administration menu of the wireframe; Users, Roles and Permissions are links, the other modules are shown disabled and say they come later.

@epic      EPIC-ADM-01
@story     US-ADM01-012
@subtask   ST-ADM01-012-FE-04
@frd       FR-043.1, FR-043.2, FR-043.3, FR-043.5, FR-042.5, FR-043.4
@workflow  AD-03
@screen    ADM-02
@ac        AC-US012-01
@lld       LLD-EPIC-ADM-01 v0.24 §6.5
@status    built

@returns The rendered menu`,methods:[],displayName:`SideMenu`,props:{activeKey:{required:!0,tsType:{name:`string`},description:"Key of the current item, for example `roles`"}}}})))()}function f(){return(f=e((()=>{d()})))()}var p,m,h,g,_,v;function y(){return(y=e((()=>{f(),{expect:p,within:m}=__STORYBOOK_MODULE_TEST__,h={title:`Layout/SideMenu`,component:c,parameters:{layout:`padded`,nextjs:{appDirectory:!0}}},g={args:{activeKey:`roles`},play:async({canvasElement:e})=>{let t=m(e).getAllByRole(`link`).find(e=>e.getAttribute(`aria-current`)===`page`);await p(t).toHaveTextContent(`Role Management`)}},_={args:{activeKey:`users`}},v=[`RolesActive`,`UsersActive`],g.parameters={...g.parameters,docs:{...g.parameters?.docs,source:{originalSource:`{
  args: {
    activeKey: 'roles'
  },
  play: async ({
    canvasElement
  }) => {
    const current = within(canvasElement).getAllByRole('link').find(l => l.getAttribute('aria-current') === 'page');
    await expect(current).toHaveTextContent('Role Management');
  }
}`,...g.parameters?.docs?.source}}},_.parameters={..._.parameters,docs:{..._.parameters?.docs,source:{originalSource:`{
  args: {
    activeKey: 'users'
  }
}`,..._.parameters?.docs?.source}}}})))()}y();export{g as RolesActive,_ as UsersActive,v as __namedExportsOrder,h as default};